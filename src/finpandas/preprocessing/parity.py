"""Build an enriched table metadata and numeric-cell catalog without copying wide tables."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import zlib
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from finpandas.document_parsing import parse_inline_tables
from finpandas.ingestion import ViFinQADataset
from finpandas.normalization import normalize_table_cells, retrieval_table_text

CELL_CATALOG_SCHEMA_VERSION = "1.0"
NUMERIC_LOOKING = re.compile(r"^[\s()+\-\d.,%]+$")

SCHEMA = """
CREATE TABLE catalog_meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE table_catalog(
    table_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    ticker TEXT NOT NULL,
    company TEXT,
    fiscal_year INTEGER NOT NULL,
    period_start TEXT,
    period_end TEXT,
    scope TEXT,
    statement_type TEXT,
    raw_unit TEXT,
    canonical_unit TEXT,
    currency TEXT,
    scale REAL,
    unit_source TEXT,
    unit_confidence REAL,
    page INTEGER,
    table_ordinal INTEGER NOT NULL,
    title TEXT,
    section_context_json TEXT NOT NULL,
    source_path TEXT NOT NULL,
    source_reference TEXT NOT NULL,
    source_checksum TEXT NOT NULL,
    row_count INTEGER NOT NULL,
    column_count INTEGER NOT NULL,
    header_row_count INTEGER NOT NULL,
    column_paths_json TEXT NOT NULL,
    row_paths_json TEXT NOT NULL,
    retrieval_text_zlib BLOB NOT NULL,
    retrieval_text_sha256 TEXT NOT NULL,
    structured_sha256 TEXT NOT NULL,
    raw_html_sha256 TEXT NOT NULL,
    UNIQUE(document_id, table_ordinal)
);
CREATE TABLE cell_catalog(
    cell_id TEXT PRIMARY KEY,
    table_id TEXT NOT NULL REFERENCES table_catalog(table_id) ON DELETE CASCADE,
    document_id TEXT NOT NULL,
    ticker TEXT NOT NULL,
    company TEXT,
    fiscal_year INTEGER NOT NULL,
    scope TEXT,
    statement_type TEXT,
    row_index INTEGER NOT NULL,
    row_label TEXT NOT NULL,
    row_path_json TEXT NOT NULL,
    column_index INTEGER NOT NULL,
    column_label TEXT NOT NULL,
    column_path_json TEXT NOT NULL,
    raw_value TEXT NOT NULL,
    numeric_value REAL,
    numeric_text TEXT,
    raw_unit TEXT,
    canonical_unit TEXT,
    currency TEXT,
    scale REAL,
    source_reference TEXT NOT NULL,
    UNIQUE(table_id, row_index, column_index)
);
CREATE TABLE build_failures(
    document_id TEXT NOT NULL,
    table_id TEXT,
    category TEXT NOT NULL,
    message TEXT NOT NULL
);
CREATE INDEX idx_cell_table ON cell_catalog(table_id, row_index, column_index);
CREATE INDEX idx_cell_metadata ON cell_catalog(ticker, fiscal_year, scope);
CREATE INDEX idx_table_metadata ON table_catalog(ticker, fiscal_year, scope, statement_type);
"""


@dataclass(frozen=True, slots=True)
class CellCatalogBuildResult:
    database_path: Path
    manifest_path: Path
    documents: int
    tables: int
    numeric_cells: int
    failures: int
    diagnostics: dict[str, Any]


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sqlite_number(value: int | float) -> tuple[float | None, str | None]:
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None, str(value)
    return (number, None) if math.isfinite(number) else (None, str(value))


def _source_reference(source_path: Path, start_line: int, end_line: int) -> str:
    return f"{source_path.resolve()}:{start_line}-{end_line}"


def build_cell_catalog(
    dataset: ViFinQADataset,
    output_root: Path | str,
    *,
    reference_corpus_database: Path | str | None = None,
) -> CellCatalogBuildResult:
    """Build table metadata and numeric cells atomically from immutable source reports."""
    dataset.validate()
    output = Path(output_root)
    output.mkdir(parents=True, exist_ok=True)
    database = output / "cell_catalog.sqlite"
    manifest_path = output / "manifest.json"
    temporary = output / "cell_catalog.sqlite.tmp"
    if temporary.exists():
        temporary.unlink()

    reference_ids: set[str] | None = None
    reference_metadata: dict[str, tuple[int, int, str]] = {}
    if reference_corpus_database is not None:
        reference_path = Path(reference_corpus_database)
        with sqlite3.connect(reference_path) as reference:
            reference_ids = {
                str(row[0]) for row in reference.execute("SELECT table_id FROM tables")
            }
            reference_metadata = {
                str(row[0]): (int(row[1]), int(row[2]), str(row[3]))
                for row in reference.execute(
                    "SELECT table_id, row_count, column_count, report_id FROM tables"
                )
            }

    companies = dataset.load_companies()
    descriptors = list(dataset.iter_descriptors())
    counts: Counter[str] = Counter()
    statement_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()
    failure_rows: list[tuple[str, str | None, str, str]] = []
    seen_tables: set[str] = set()
    seen_cells: set[str] = set()
    source_digest_items: list[str] = []

    connection = sqlite3.connect(temporary)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = OFF")
        connection.execute("PRAGMA synchronous = OFF")
        connection.executescript(SCHEMA)
        for document_index, descriptor in enumerate(descriptors, 1):
            try:
                report, _ = dataset.load_report(descriptor)
                source_checksum = report.checksum or _sha256_bytes(report.raw_text.encode("utf-8"))
                source_digest_items.append(f"{descriptor.report_id}:{source_checksum}")
                tables = parse_inline_tables(report)
                table_rows: list[tuple[Any, ...]] = []
                cell_rows: list[tuple[Any, ...]] = []
                for table in tables:
                    if table.table_id in seen_tables:
                        counts["duplicate_table_ids"] += 1
                        failure_rows.append(
                            (
                                descriptor.report_id,
                                table.table_id,
                                "duplicate_table_id",
                                table.table_id,
                            )
                        )
                        continue
                    seen_tables.add(table.table_id)
                    frame = table.dataframe
                    row_count, column_count = map(int, frame.shape)
                    if any(
                        len(row) != column_count for row in frame.itertuples(index=False, name=None)
                    ):
                        counts["non_rectangular_tables"] += 1
                    if row_count == 0 or column_count == 0:
                        counts["empty_tables"] += 1
                    metadata = table.metadata
                    repaired_spans = int(metadata.get("repaired_span_count", 0))
                    if repaired_spans:
                        counts["tables_with_repaired_invalid_spans"] += 1
                        counts["repaired_invalid_spans"] += repaired_spans
                    if metadata.get("contains_header_cells"):
                        counts["html_header_tables"] += 1
                    column_paths = metadata.get("column_paths", [])
                    row_paths = metadata.get("row_paths", [])
                    if len(column_paths) != column_count or len(row_paths) != row_count:
                        counts["hierarchy_inconsistencies"] += 1
                        failure_rows.append(
                            (
                                descriptor.report_id,
                                table.table_id,
                                "hierarchy_inconsistency",
                                (
                                    f"rows={row_count}/{len(row_paths)} "
                                    f"columns={column_count}/{len(column_paths)}"
                                ),
                            )
                        )
                    if metadata.get("header_row_count", 0) > 1:
                        counts["multi_row_header_tables"] += 1
                    if any(len(path) > 1 for path in column_paths):
                        counts["column_path_tables"] += 1
                    if any(len(path) > 1 for path in row_paths):
                        counts["hierarchy_enriched_tables"] += 1
                    unit = metadata.get("unit_metadata", {})
                    statement_type = metadata.get("statement_type")
                    if statement_type == "unknown":
                        statement_type = None
                    statement_counts[statement_type or "null"] += 1
                    unit_counts[unit.get("canonical_unit") or "null"] += 1
                    context = metadata.get("context_lines", [])
                    retrieval_text = retrieval_table_text(
                        ticker=descriptor.ticker,
                        fiscal_year=descriptor.fiscal_year,
                        scope=descriptor.scope.value,
                        statement_type=statement_type or "unknown",
                        title=table.title,
                        unit=unit.get("canonical_unit"),
                        context_lines=context,
                        frame=frame,
                        row_paths=row_paths,
                        column_labels=metadata.get("column_labels_flat", list(frame.columns)),
                    )
                    retrieval_bytes = retrieval_text.encode("utf-8")
                    structured_json = frame.to_json(orient="split", force_ascii=False)
                    source = table.source
                    if source is None:
                        counts["unresolvable_source_links"] += 1
                        failure_rows.append(
                            (descriptor.report_id, table.table_id, "missing_source_span", "")
                        )
                        continue
                    source_reference = _source_reference(
                        descriptor.file_path, source.start_line, source.end_line
                    )
                    if not descriptor.file_path.is_file():
                        counts["unresolvable_source_links"] += 1
                    if reference_ids is not None and table.table_id not in reference_ids:
                        counts["reference_corpus_missing_tables"] += 1
                    elif table.table_id in reference_metadata:
                        ref_rows, ref_columns, ref_document = reference_metadata[table.table_id]
                        if (ref_rows, ref_columns, ref_document) != (
                            row_count,
                            column_count,
                            descriptor.report_id,
                        ):
                            counts["structured_metadata_mismatches"] += 1
                    raw_html = "\n".join(table.raw_lines)
                    table_rows.append(
                        (
                            table.table_id,
                            descriptor.report_id,
                            descriptor.ticker,
                            companies.get(descriptor.ticker),
                            descriptor.fiscal_year,
                            None,
                            None,
                            descriptor.scope.value,
                            statement_type,
                            unit.get("raw_unit"),
                            unit.get("canonical_unit"),
                            unit.get("currency"),
                            unit.get("scale"),
                            unit.get("source"),
                            unit.get("confidence"),
                            source.page_hint,
                            table.table_ordinal,
                            table.title,
                            _canonical_json(context),
                            str(descriptor.file_path.resolve()),
                            source_reference,
                            source_checksum,
                            row_count,
                            column_count,
                            int(metadata.get("header_row_count", 0)),
                            _canonical_json(column_paths),
                            _canonical_json(row_paths),
                            zlib.compress(retrieval_bytes),
                            _sha256_bytes(retrieval_bytes),
                            _sha256_bytes(structured_json.encode("utf-8")),
                            _sha256_bytes(raw_html.encode("utf-8")),
                        )
                    )
                    for cell in normalize_table_cells(table):
                        text = "" if cell.raw_value is None else str(cell.raw_value).strip()
                        if cell.normalized_value is None:
                            if any(char.isdigit() for char in text) and NUMERIC_LOOKING.fullmatch(
                                text
                            ):
                                counts["unparseable_numeric_looking_cells"] += 1
                            continue
                        if cell.cell_id in seen_cells:
                            counts["duplicate_cell_ids"] += 1
                            failure_rows.append(
                                (
                                    descriptor.report_id,
                                    table.table_id,
                                    "duplicate_cell_id",
                                    cell.cell_id,
                                )
                            )
                            continue
                        seen_cells.add(cell.cell_id)
                        normalized_value = cell.normalized_value
                        if isinstance(normalized_value, bool) or not isinstance(
                            normalized_value, (int, float)
                        ):
                            raise TypeError(
                                f"{cell.cell_id}: normalized numeric value has invalid type "
                                f"{type(normalized_value).__name__}"
                            )
                        numeric_value, numeric_text = _sqlite_number(normalized_value)
                        cell_rows.append(
                            (
                                cell.cell_id,
                                table.table_id,
                                descriptor.report_id,
                                descriptor.ticker,
                                companies.get(descriptor.ticker),
                                descriptor.fiscal_year,
                                descriptor.scope.value,
                                statement_type,
                                cell.row_index,
                                cell.row_label,
                                _canonical_json(cell.row_path),
                                cell.column_index,
                                cell.column_label,
                                _canonical_json(cell.column_path),
                                str(cell.raw_value),
                                numeric_value,
                                numeric_text,
                                cell.raw_unit,
                                cell.canonical_unit,
                                cell.currency,
                                cell.scale,
                                cell.source_reference or source_reference,
                            )
                        )
                with connection:
                    connection.executemany(
                        """
                        INSERT INTO table_catalog VALUES (
                            ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
                        )
                        """,
                        table_rows,
                    )
                    connection.executemany(
                        "INSERT INTO cell_catalog VALUES "
                        "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        cell_rows,
                    )
                counts["documents"] += 1
                counts["tables"] += len(table_rows)
                counts["numeric_cells"] += len(cell_rows)
            except Exception as error:
                counts["document_failures"] += 1
                failure_rows.append((descriptor.report_id, None, type(error).__name__, str(error)))
            if document_index % 50 == 0:
                print(
                    f"[{document_index}/{len(descriptors)}] "
                    f"tables={counts['tables']} numeric_cells={counts['numeric_cells']}",
                    flush=True,
                )

        if reference_ids is not None:
            counts["reference_corpus_extra_tables"] = len(reference_ids - seen_tables)
        connection.executemany(
            "INSERT INTO build_failures(document_id, table_id, category, message) VALUES (?,?,?,?)",
            failure_rows,
        )
        source_digest = _sha256_bytes("\n".join(sorted(source_digest_items)).encode("utf-8"))
        metadata = {
            "schema_version": CELL_CATALOG_SCHEMA_VERSION,
            "built_at": datetime.now(UTC).isoformat(),
            "source_digest": source_digest,
            "source_dataset": str(dataset.root.resolve()),
        }
        connection.executemany(
            "INSERT INTO catalog_meta(key, value) VALUES (?, ?)",
            ((key, str(value)) for key, value in metadata.items()),
        )
        connection.commit()
    finally:
        connection.close()

    temporary.replace(database)
    diagnostics = {
        **dict(sorted(counts.items())),
        "statement_type_counts": dict(sorted(statement_counts.items())),
        "unit_counts": dict(sorted(unit_counts.items())),
        "unique_table_ids": len(seen_tables),
        "unique_cell_ids": len(seen_cells),
    }
    manifest = {
        "schema_version": CELL_CATALOG_SCHEMA_VERSION,
        "built_at": datetime.now(UTC).isoformat(),
        "database": database.name,
        "database_sha256": _sha256_file(database),
        "source_digest": source_digest,
        "documents": counts["documents"],
        "tables": counts["tables"],
        "numeric_cells": counts["numeric_cells"],
        "diagnostics": diagnostics,
        "representations": {
            "structured": "existing corpus tables.wide_json (not duplicated)",
            "retrieval_text": "table_catalog.retrieval_text_zlib",
            "numeric_cells": "cell_catalog",
        },
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return CellCatalogBuildResult(
        database.resolve(),
        manifest_path.resolve(),
        counts["documents"],
        counts["tables"],
        counts["numeric_cells"],
        len(failure_rows),
        diagnostics,
    )
