"""Persistent raw, wide-table, and long-cell corpus storage."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import zlib
from dataclasses import dataclass
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]

from finpandas import __version__
from finpandas.document_parsing import MAX_HTML_SPAN, parse_inline_tables
from finpandas.domain.enums import ReportType
from finpandas.domain.reports import ExtractedTable, ReportDescriptor
from finpandas.domain.source import SourceSpan
from finpandas.ingestion import ViFinQADataset
from finpandas.normalization import (
    detect_unit,
    infer_row_label_column,
    normalize_table_cells,
)
from finpandas.validation import assess_table_quality, cell_quality_flags

CORPUS_SCHEMA_VERSION = "1.3"
PARSER_VERSION = "vifinqa-html-2"
QUALITY_VERSION = 1
NORMALIZATION_VERSION = 2
YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")
SPACE_PATTERN = re.compile(r"\s+")
SPAN_ATTRIBUTE_PATTERN = re.compile(r"\b(?:rowspan|colspan)\s*=\s*[\"']?(\d+)", re.IGNORECASE)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS corpus_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reports (
    report_id TEXT PRIMARY KEY,
    ticker TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    scope TEXT NOT NULL,
    file_name TEXT NOT NULL,
    source_path TEXT NOT NULL,
    checksum TEXT NOT NULL,
    raw_text_zlib BLOB NOT NULL,
    table_count INTEGER NOT NULL,
    cell_count INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('complete', 'failed')),
    parser_version TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tables (
    table_id TEXT PRIMARY KEY,
    report_id TEXT NOT NULL REFERENCES reports(report_id) ON DELETE CASCADE,
    ordinal INTEGER NOT NULL,
    internal_fingerprint TEXT NOT NULL,
    dashboard_reference TEXT NOT NULL,
    page INTEGER,
    start_line INTEGER,
    end_line INTEGER,
    start_char INTEGER,
    end_char INTEGER,
    title TEXT,
    unit TEXT,
    raw_html TEXT NOT NULL,
    context_json TEXT NOT NULL,
    wide_json TEXT NOT NULL,
    row_count INTEGER NOT NULL,
    column_count INTEGER NOT NULL,
    quality_flags_json TEXT NOT NULL DEFAULT '[]',
    retrieval_eligible INTEGER NOT NULL DEFAULT 0,
    quality_version INTEGER NOT NULL DEFAULT 0,
    row_label_column INTEGER NOT NULL DEFAULT 0,
    normalization_version INTEGER NOT NULL DEFAULT 0,
    UNIQUE(report_id, ordinal)
);
CREATE TABLE IF NOT EXISTS cells (
    cell_id TEXT PRIMARY KEY,
    table_id TEXT NOT NULL REFERENCES tables(table_id) ON DELETE CASCADE,
    row_index INTEGER NOT NULL,
    column_index INTEGER NOT NULL,
    row_label TEXT NOT NULL,
    column_label TEXT NOT NULL,
    raw_value TEXT,
    numeric_value REAL,
    numeric_text TEXT,
    unit TEXT,
    period TEXT,
    quality_flags_json TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS build_failures (
    report_id TEXT PRIMARY KEY,
    source_path TEXT NOT NULL,
    error_type TEXT NOT NULL,
    message TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reports_metadata
    ON reports(ticker, fiscal_year, scope);
CREATE INDEX IF NOT EXISTS idx_tables_report
    ON tables(report_id, ordinal);
CREATE INDEX IF NOT EXISTS idx_cells_table
    ON cells(table_id, row_index, column_index);
CREATE INDEX IF NOT EXISTS idx_cells_period
    ON cells(period);
"""


@dataclass(frozen=True, slots=True)
class CorpusBuildResult:
    database_path: Path
    manifest_path: Path
    discovered_reports: int
    built_reports: int
    skipped_reports: int
    failed_reports: int
    report_count: int
    table_count: int
    cell_count: int


def _config_hash() -> str:
    payload = json.dumps(
        {
            "corpus_schema_version": CORPUS_SCHEMA_VERSION,
            "parser_version": PARSER_VERSION,
            "quality_version": QUALITY_VERSION,
            "normalization_version": NORMALIZATION_VERSION,
            "package_version": __version__,
            "representations": ["raw", "wide", "long"],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def _wide_json(table: ExtractedTable) -> str:
    return str(table.dataframe.to_json(orient="split", force_ascii=False))


def _fingerprint(table: ExtractedTable, wide_json: str) -> str:
    source = table.source
    payload = {
        "report_id": table.report_id,
        "page": source.page_hint if source else None,
        "start_char": source.start_char if source else None,
        "title": SPACE_PATTERN.sub(" ", table.title or "").strip().casefold(),
        "wide": json.loads(wide_json),
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _column_context(table: ExtractedTable, row_index: int, column_index: int) -> str:
    frame = table.dataframe
    values = [str(frame.columns[column_index])]
    for header_row in range(min(row_index, 6)):
        value = str(frame.iat[header_row, column_index]).strip()
        if value and value not in values:
            values.append(value)
    return " | ".join(values)


def _period(column_context: str) -> str | None:
    match = YEAR_PATTERN.search(column_context)
    return match.group() if match else None


def _storage_numeric(value: int | float | str | None) -> tuple[float | None, str | None]:
    """Keep ordinary values queryable while preserving oversized OCR integers."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None, None
    try:
        numeric = float(value)
    except OverflowError:
        return None, str(value)
    return (numeric, None) if math.isfinite(numeric) else (None, str(value))


class CorpusStore:
    """Read the three persisted representations from a corpus database."""

    def __init__(self, database_path: Path | str) -> None:
        self.database_path = Path(database_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def load_raw_report(self, report_id: str) -> str:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT raw_text_zlib FROM reports WHERE report_id = ? AND status = 'complete'",
                (report_id,),
            ).fetchone()
        if row is None:
            raise KeyError(report_id)
        return zlib.decompress(row["raw_text_zlib"]).decode("utf-8")

    def load_wide_table(self, table_id: str) -> pd.DataFrame:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT wide_json FROM tables WHERE table_id = ?", (table_id,)
            ).fetchone()
        if row is None:
            raise KeyError(table_id)
        return pd.read_json(StringIO(row["wide_json"]), orient="split", dtype=False)

    def load_long_cells(self, table_id: str) -> pd.DataFrame:
        with self._connect() as connection:
            return pd.read_sql_query(
                """
                SELECT cell_id, table_id, row_index, column_index, row_label,
                       column_label, raw_value, numeric_value, numeric_text, unit, period,
                       quality_flags_json
                FROM cells WHERE table_id = ? ORDER BY row_index, column_index
                """,
                connection,
                params=(table_id,),
            )

    def load_extracted_table(self, table_id: str) -> ExtractedTable:
        """Rehydrate one wide table with source and quality metadata."""
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT t.*, r.ticker, r.fiscal_year, r.scope, r.file_name
                FROM tables t JOIN reports r ON r.report_id = t.report_id
                WHERE t.table_id = ?
                """,
                (table_id,),
            ).fetchone()
        if row is None:
            raise KeyError(table_id)
        frame = pd.read_json(StringIO(row["wide_json"]), orient="split", dtype=False)
        source = SourceSpan(
            report_id=str(row["report_id"]),
            file_name=str(row["file_name"]),
            start_line=int(row["start_line"]),
            end_line=int(row["end_line"]),
            page_hint=int(row["page"]) if row["page"] is not None else None,
            section_title=row["title"],
            start_char=int(row["start_char"]) if row["start_char"] is not None else None,
            end_char=int(row["end_char"]) if row["end_char"] is not None else None,
        )
        return ExtractedTable(
            table_id=str(row["table_id"]),
            report_id=str(row["report_id"]),
            dataframe=frame,
            table_ordinal=int(row["ordinal"]),
            title=row["title"],
            table_type=ReportType.UNKNOWN,
            unit=row["unit"],
            row_names=[str(value) for value in frame.iloc[:, 0].tolist()],
            column_names=[str(value) for value in frame.columns],
            source=source,
            raw_lines=str(row["raw_html"]).splitlines(),
            metadata={
                "ticker": row["ticker"],
                "fiscal_year": row["fiscal_year"],
                "scope": row["scope"],
                "context_lines": json.loads(row["context_json"]),
                "quality_flags": tuple(json.loads(row["quality_flags_json"])),
                "retrieval_eligible": bool(row["retrieval_eligible"]),
                "row_label_column": int(row["row_label_column"]),
                "normalization_version": int(row["normalization_version"]),
            },
        )

    def adjacent_table_ids(self, table_id: str, *, radius: int = 1) -> tuple[str, ...]:
        """Return retrieval-eligible neighbours from the same source report."""
        if radius < 0:
            raise ValueError("radius must be non-negative.")
        with self._connect() as connection:
            source = connection.execute(
                "SELECT report_id, ordinal FROM tables WHERE table_id = ?", (table_id,)
            ).fetchone()
            if source is None:
                raise KeyError(table_id)
            rows = connection.execute(
                """
                SELECT table_id FROM tables
                WHERE report_id = ? AND retrieval_eligible = 1
                  AND ordinal BETWEEN ? AND ? AND table_id != ?
                ORDER BY ABS(ordinal - ?), ordinal
                """,
                (
                    source["report_id"],
                    int(source["ordinal"]) - radius,
                    int(source["ordinal"]) + radius,
                    table_id,
                    int(source["ordinal"]),
                ),
            ).fetchall()
        return tuple(str(row["table_id"]) for row in rows)


class CorpusBuilder:
    """Incrementally materialize ViFinQA reports into three linked layers."""

    def __init__(self, dataset: ViFinQADataset, output_root: Path | str) -> None:
        self.dataset = dataset
        self.output_root = Path(output_root)
        self.database_path = self.output_root / "corpus.sqlite"
        self.manifest_path = self.output_root / "manifest.json"

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = NORMAL")
        connection.executescript(SCHEMA_SQL)
        self._migrate_schema(connection)
        return connection

    @staticmethod
    def _add_column(
        connection: sqlite3.Connection, table: str, column: str, declaration: str
    ) -> bool:
        columns = {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
        if column in columns:
            return False
        connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")
        return True

    def _migrate_schema(self, connection: sqlite3.Connection) -> None:
        """Upgrade compatible corpus versions without rebuilding unaffected reports."""
        cell_columns = {row[1] for row in connection.execute("PRAGMA table_info(cells)").fetchall()}
        if "numeric_text" not in cell_columns:
            connection.execute("ALTER TABLE cells ADD COLUMN numeric_text TEXT")
        parser_column_added = self._add_column(
            connection,
            "reports",
            "parser_version",
            "TEXT NOT NULL DEFAULT 'vifinqa-html-1'",
        )
        self._add_column(
            connection,
            "tables",
            "quality_flags_json",
            "TEXT NOT NULL DEFAULT '[]'",
        )
        self._add_column(connection, "tables", "retrieval_eligible", "INTEGER NOT NULL DEFAULT 0")
        self._add_column(connection, "tables", "quality_version", "INTEGER NOT NULL DEFAULT 0")
        self._add_column(connection, "tables", "row_label_column", "INTEGER NOT NULL DEFAULT 0")
        self._add_column(
            connection, "tables", "normalization_version", "INTEGER NOT NULL DEFAULT 0"
        )
        self._add_column(
            connection,
            "cells",
            "quality_flags_json",
            "TEXT NOT NULL DEFAULT '[]'",
        )

        existing_parser = connection.execute(
            "SELECT value FROM corpus_meta WHERE key = 'parser_version'"
        ).fetchone()
        if existing_parser and existing_parser[0] != PARSER_VERSION:
            affected_reports: set[str] = set()
            for report_id, raw_html in connection.execute("SELECT report_id, raw_html FROM tables"):
                spans = (int(value) for value in SPAN_ATTRIBUTE_PATTERN.findall(raw_html))
                if any(value > MAX_HTML_SPAN for value in spans):
                    affected_reports.add(str(report_id))
            connection.execute("UPDATE reports SET parser_version = ?", (PARSER_VERSION,))
            connection.executemany(
                "UPDATE reports SET parser_version = ? WHERE report_id = ?",
                ((existing_parser[0], report_id) for report_id in sorted(affected_reports)),
            )
        elif parser_column_added:
            connection.execute("UPDATE reports SET parser_version = ?", (PARSER_VERSION,))

        for key, value in {
            "corpus_schema_version": CORPUS_SCHEMA_VERSION,
            "parser_version": PARSER_VERSION,
            "quality_version": str(QUALITY_VERSION),
            "normalization_version": str(NORMALIZATION_VERSION),
            "config_hash": _config_hash(),
        }.items():
            connection.execute(
                "INSERT OR REPLACE INTO corpus_meta(key, value) VALUES (?, ?)", (key, value)
            )
        connection.commit()

    def _validate_or_initialize(self, connection: sqlite3.Connection) -> None:
        existing = dict(connection.execute("SELECT key, value FROM corpus_meta"))
        expected = {
            "corpus_schema_version": CORPUS_SCHEMA_VERSION,
            "parser_version": PARSER_VERSION,
            "quality_version": str(QUALITY_VERSION),
            "normalization_version": str(NORMALIZATION_VERSION),
            "config_hash": _config_hash(),
        }
        mismatches = {
            key: (existing.get(key), value)
            for key, value in expected.items()
            if key in existing and existing[key] != value
        }
        if mismatches:
            raise ValueError(
                f"Corpus configuration changed; build into a new output directory: {mismatches}"
            )
        connection.executemany(
            "INSERT OR IGNORE INTO corpus_meta(key, value) VALUES (?, ?)",
            expected.items(),
        )
        connection.commit()

    def _is_current(
        self, connection: sqlite3.Connection, descriptor: ReportDescriptor, checksum: str
    ) -> bool:
        row = connection.execute(
            "SELECT checksum, status, parser_version FROM reports WHERE report_id = ?",
            (descriptor.report_id,),
        ).fetchone()
        return bool(
            row and row[0] == checksum and row[1] == "complete" and row[2] == PARSER_VERSION
        )

    def _insert_table(self, connection: sqlite3.Connection, table: ExtractedTable) -> int:
        if table.table_ordinal is None:
            raise ValueError(f"Table has no source ordinal: {table.table_id}")
        source = table.source
        wide_json = _wide_json(table)
        cells = normalize_table_cells(table)
        quality = assess_table_quality(table, cells)
        row_label_column = infer_row_label_column(table)
        connection.execute(
            """
            INSERT INTO tables(
                table_id, report_id, ordinal, internal_fingerprint, dashboard_reference,
                page, start_line, end_line, start_char, end_char, title, unit, raw_html,
                context_json, wide_json, row_count, column_count, quality_flags_json,
                retrieval_eligible, quality_version, row_label_column,
                normalization_version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                table.table_id,
                table.report_id,
                table.table_ordinal,
                _fingerprint(table, wide_json),
                table.identity.benchmark_reference,
                source.page_hint if source else None,
                source.start_line if source else None,
                source.end_line if source else None,
                source.start_char if source else None,
                source.end_char if source else None,
                table.title,
                table.unit,
                "\n".join(table.raw_lines),
                json.dumps(table.metadata.get("context_lines", []), ensure_ascii=False),
                wide_json,
                int(table.dataframe.shape[0]),
                int(table.dataframe.shape[1]),
                json.dumps(quality.flags),
                int(quality.retrieval_eligible),
                QUALITY_VERSION,
                row_label_column,
                NORMALIZATION_VERSION,
            ),
        )
        rows = []
        for cell in cells:
            context = _column_context(table, cell.row_index, cell.column_index)
            numeric_value, numeric_text = _storage_numeric(cell.normalized_value)
            rows.append(
                (
                    cell.cell_id,
                    cell.table_id,
                    cell.row_index,
                    cell.column_index,
                    cell.row_label,
                    context,
                    None if cell.raw_value is None else str(cell.raw_value),
                    numeric_value,
                    numeric_text,
                    cell.unit,
                    _period(context),
                    json.dumps(quality.cell_flags.get((cell.row_index, cell.column_index), ())),
                )
            )
        connection.executemany(
            """
            INSERT INTO cells(
                cell_id, table_id, row_index, column_index, row_label, column_label,
                raw_value, numeric_value, numeric_text, unit, period, quality_flags_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        return len(rows)

    def _build_report(
        self, connection: sqlite3.Connection, descriptor: ReportDescriptor
    ) -> tuple[str, int, int]:
        report, _ = self.dataset.load_report(descriptor)
        checksum = report.checksum or hashlib.sha256(report.raw_text.encode()).hexdigest()
        if self._is_current(connection, descriptor, checksum):
            return "skipped", 0, 0
        tables = parse_inline_tables(report)
        with connection:
            connection.execute("DELETE FROM reports WHERE report_id = ?", (descriptor.report_id,))
            connection.execute(
                """
                INSERT INTO reports(
                    report_id, ticker, fiscal_year, scope, file_name, source_path, checksum,
                    raw_text_zlib, table_count, cell_count, status, parser_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 'complete', ?)
                """,
                (
                    descriptor.report_id,
                    descriptor.ticker,
                    descriptor.fiscal_year,
                    descriptor.scope.value,
                    descriptor.file_path.name,
                    str(descriptor.file_path.resolve()),
                    checksum,
                    zlib.compress(report.raw_text.encode("utf-8")),
                    PARSER_VERSION,
                ),
            )
            cell_count = sum(self._insert_table(connection, table) for table in tables)
            connection.execute(
                "UPDATE reports SET table_count = ?, cell_count = ? WHERE report_id = ?",
                (len(tables), cell_count, descriptor.report_id),
            )
            connection.execute(
                "DELETE FROM build_failures WHERE report_id = ?", (descriptor.report_id,)
            )
        return "built", len(tables), cell_count

    @staticmethod
    def _unit_before_table(raw_text: str, start_char: int | None) -> str | None:
        if start_char is None:
            return None
        page_start = raw_text.rfind("===== PAGE ", 0, start_char)
        prefix = raw_text[max(0, page_start) : start_char]
        lines = [SPACE_PATTERN.sub(" ", line).strip() for line in prefix.splitlines()]
        for line in reversed(lines[-100:]):
            unit = detect_unit(line)
            if unit:
                return unit
        return None

    def _backfill_row_labels(self, connection: sqlite3.Connection) -> None:
        """Migrate semantic row labels without reparsing or changing table ordinals."""
        pending = connection.execute(
            """
            SELECT table_id, report_id, wide_json FROM tables
            WHERE normalization_version < ? ORDER BY table_id
            """,
            (NORMALIZATION_VERSION,),
        )
        table_updates: list[tuple[int, int, str]] = []
        row_updates: list[tuple[str, str, int]] = []

        def flush() -> None:
            if not table_updates and not row_updates:
                return
            with connection:
                connection.executemany(
                    """
                    UPDATE tables SET row_label_column = ?, normalization_version = ?
                    WHERE table_id = ?
                    """,
                    table_updates,
                )
                connection.executemany(
                    "UPDATE cells SET row_label = ? WHERE table_id = ? AND row_index = ?",
                    row_updates,
                )
            table_updates.clear()
            row_updates.clear()

        for table_id, report_id, wide_json in pending:
            frame = pd.read_json(StringIO(wide_json), orient="split", dtype=False)
            table = ExtractedTable(str(table_id), str(report_id), frame)
            label_column = infer_row_label_column(table)
            table_updates.append((label_column, NORMALIZATION_VERSION, str(table_id)))
            if label_column != 0:
                row_updates.extend(
                    (str(value).strip(), str(table_id), row_index)
                    for row_index, value in enumerate(frame.iloc[:, label_column].tolist())
                )
            if len(table_updates) >= 2_000:
                flush()
        flush()

    def _backfill_quality(self, connection: sqlite3.Connection) -> None:
        """Classify legacy rows in place; rebuilt rows are already classified."""
        legacy_count = int(
            connection.execute(
                "SELECT COUNT(*) FROM tables WHERE quality_version < ?", (QUALITY_VERSION,)
            ).fetchone()[0]
        )
        if not legacy_count:
            return

        unit_candidates = connection.execute(
            """
            SELECT t.table_id, t.report_id, t.start_char, r.raw_text_zlib
            FROM tables t JOIN reports r ON r.report_id = t.report_id
            WHERE t.quality_version < ? AND t.unit IS NULL
            ORDER BY t.report_id, t.ordinal
            """,
            (QUALITY_VERSION,),
        ).fetchall()
        raw_cache: dict[str, str] = {}
        discovered_units: list[tuple[str, str]] = []
        for table_id, report_id, start_char, compressed in unit_candidates:
            if report_id not in raw_cache:
                raw_cache = {report_id: zlib.decompress(compressed).decode("utf-8")}
            unit = self._unit_before_table(raw_cache[report_id], start_char)
            if unit:
                discovered_units.append((unit, table_id))
        with connection:
            connection.executemany(
                "UPDATE tables SET unit = ? WHERE table_id = ?", discovered_units
            )
            connection.executemany("UPDATE cells SET unit = ? WHERE table_id = ?", discovered_units)

        suspicious_tables: set[str] = set()
        suspicious_rows = connection.execute(
            """
            SELECT c.cell_id, c.table_id, c.raw_value, c.numeric_value, c.numeric_text
            FROM cells c JOIN tables t ON t.table_id = c.table_id
            WHERE t.quality_version < ? AND (
                c.numeric_text IS NOT NULL OR LENGTH(COALESCE(c.raw_value, '')) > ? OR
                LENGTH(COALESCE(c.raw_value, '')) -
                    LENGTH(REPLACE(COALESCE(c.raw_value, ''), '%', '')) > 1
            )
            """,
            (QUALITY_VERSION, 500),
        ).fetchall()
        cell_updates: list[tuple[str, str]] = []
        for cell_id, table_id, raw_value, numeric_value, numeric_text in suspicious_rows:
            normalized: int | float | None = numeric_value
            if numeric_text is not None:
                try:
                    normalized = int(numeric_text)
                except ValueError:
                    normalized = None
            detected_flags = cell_quality_flags(raw_value, normalized)
            if detected_flags:
                suspicious_tables.add(str(table_id))
                cell_updates.append((json.dumps(detected_flags), str(cell_id)))
        with connection:
            connection.executemany(
                "UPDATE cells SET quality_flags_json = ? WHERE cell_id = ?", cell_updates
            )

        table_updates: list[tuple[str, int, int, str]] = []
        for row in connection.execute(
            """
            SELECT t.table_id, t.row_count, t.column_count, t.unit, t.raw_html,
                   SUM(CASE WHEN
                       (c.numeric_value IS NOT NULL OR c.numeric_text IS NOT NULL) AND
                       c.quality_flags_json = '[]' THEN 1 ELSE 0 END) AS usable_numeric
            FROM tables t LEFT JOIN cells c ON c.table_id = t.table_id
            WHERE t.quality_version < ?
            GROUP BY t.table_id
            ORDER BY t.table_id
            """,
            (QUALITY_VERSION,),
        ):
            table_id = str(row[0])
            rows = int(row[1])
            columns = int(row[2])
            table_flags: list[str] = []
            if rows <= 1 or columns <= 1:
                table_flags.append("tiny_shape")
            if rows > 250:
                table_flags.append("extreme_row_count")
            if columns > 64:
                table_flags.append("extreme_column_count")
            if row[3] is None:
                table_flags.append("missing_unit")
            spans = (int(value) for value in SPAN_ATTRIBUTE_PATTERN.findall(str(row[4])))
            if any(value > MAX_HTML_SPAN for value in spans):
                table_flags.append("invalid_span_pending_rebuild")
            if not int(row[5] or 0):
                table_flags.append("no_usable_numeric_cells")
            if table_id in suspicious_tables:
                table_flags.append("suspicious_cells")
            severe = {
                "extreme_row_count",
                "extreme_column_count",
                "invalid_span_pending_rebuild",
                "no_usable_numeric_cells",
            }
            eligible = not bool(severe & set(table_flags))
            table_updates.append(
                (
                    json.dumps(tuple(sorted(set(table_flags)))),
                    int(eligible),
                    QUALITY_VERSION,
                    table_id,
                )
            )
        with connection:
            connection.executemany(
                """
                UPDATE tables SET quality_flags_json = ?, retrieval_eligible = ?,
                                  quality_version = ? WHERE table_id = ?
                """,
                table_updates,
            )

    def build(self, *, max_reports: int | None = None) -> CorpusBuildResult:
        """Build or resume the corpus, isolating failures at report granularity."""
        self.dataset.validate()
        self.output_root.mkdir(parents=True, exist_ok=True)
        descriptors = list(self.dataset.iter_descriptors())
        if max_reports is not None:
            descriptors = descriptors[:max_reports]
        built = skipped = failed = 0
        with self._connect() as connection:
            self._validate_or_initialize(connection)
            for descriptor in descriptors:
                try:
                    status, _, _ = self._build_report(connection, descriptor)
                    if status == "skipped":
                        skipped += 1
                    else:
                        built += 1
                except Exception as error:
                    failed += 1
                    with connection:
                        connection.execute(
                            """
                            INSERT OR REPLACE INTO build_failures(
                                report_id, source_path, error_type, message
                            ) VALUES (?, ?, ?, ?)
                            """,
                            (
                                descriptor.report_id,
                                str(descriptor.file_path.resolve()),
                                type(error).__name__,
                                str(error),
                            ),
                        )
            self._backfill_row_labels(connection)
            self._backfill_quality(connection)
            report_count = int(
                connection.execute(
                    "SELECT COUNT(*) FROM reports WHERE status = 'complete'"
                ).fetchone()[0]
            )
            table_count = int(connection.execute("SELECT COUNT(*) FROM tables").fetchone()[0])
            cell_count = int(connection.execute("SELECT COUNT(*) FROM cells").fetchone()[0])
            source_checksums = [
                f"{row[0]}:{row[1]}"
                for row in connection.execute(
                    "SELECT report_id, checksum FROM reports "
                    "WHERE status = 'complete' ORDER BY report_id"
                )
            ]

        manifest = {
            "corpus_schema_version": CORPUS_SCHEMA_VERSION,
            "parser_version": PARSER_VERSION,
            "quality_version": QUALITY_VERSION,
            "normalization_version": NORMALIZATION_VERSION,
            "package_version": __version__,
            "config_hash": _config_hash(),
            "database": self.database_path.name,
            "dataset_root": str(self.dataset.root.resolve()),
            "built_at": datetime.now(UTC).isoformat(),
            "source_digest": hashlib.sha256(
                "\n".join(sorted(source_checksums)).encode()
            ).hexdigest(),
            "representations": {
                "raw": "reports.raw_text_zlib + tables.raw_html",
                "wide": "tables.wide_json",
                "long": "cells",
            },
            "run": {
                "discovered_reports": len(descriptors),
                "built_reports": built,
                "skipped_reports": skipped,
                "failed_reports": failed,
            },
            "corpus": {
                "report_count": report_count,
                "table_count": table_count,
                "cell_count": cell_count,
            },
        }
        temporary = self.manifest_path.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        temporary.replace(self.manifest_path)
        return CorpusBuildResult(
            database_path=self.database_path.resolve(),
            manifest_path=self.manifest_path.resolve(),
            discovered_reports=len(descriptors),
            built_reports=built,
            skipped_reports=skipped,
            failed_reports=failed,
            report_count=report_count,
            table_count=table_count,
            cell_count=cell_count,
        )
