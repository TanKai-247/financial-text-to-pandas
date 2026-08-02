"""Deterministic structural audit for a persisted ViFinQA corpus."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import zlib
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

AUDIT_SCHEMA_VERSION = "1.1"
TABLE_START_PATTERN = re.compile(r"<table\b", re.IGNORECASE)
COMPLETE_TABLE_PATTERN = re.compile(r"<table\b[^>]*>.*?</table>", re.IGNORECASE | re.DOTALL)


@dataclass(frozen=True, slots=True)
class CorpusAudit:
    schema_version: str
    corpus: dict[str, Any]
    parsing: dict[str, Any]
    structure: dict[str, Any]
    values: dict[str, Any]
    quality: dict[str, Any]
    duplicates: dict[str, Any]
    samples: dict[str, list[dict[str, Any]]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _distribution(values: list[int]) -> dict[str, int | float]:
    if not values:
        return {"count": 0}
    ordered = sorted(values)

    def percentile(fraction: float) -> int:
        index = math.ceil(fraction * len(ordered)) - 1
        return ordered[max(0, index)]

    return {
        "count": len(ordered),
        "min": ordered[0],
        "p25": percentile(0.25),
        "p50": percentile(0.50),
        "p75": percentile(0.75),
        "p90": percentile(0.90),
        "p95": percentile(0.95),
        "p99": percentile(0.99),
        "max": ordered[-1],
        "mean": round(sum(ordered) / len(ordered), 4),
    }


def _sample(rows: list[dict[str, Any]], item: dict[str, Any], sample_limit: int) -> None:
    if len(rows) < sample_limit:
        rows.append(item)


def audit_corpus(
    database_path: Path | str,
    *,
    manifest_path: Path | str | None = None,
    reference_table_count: int | None = None,
    sample_limit: int = 20,
) -> CorpusAudit:
    """Audit parser coverage and table/cell quality without modifying the corpus."""
    path = Path(database_path)
    if not path.is_file():
        raise FileNotFoundError(path)
    manifest_file = Path(manifest_path) if manifest_path else path.with_name("manifest.json")
    manifest = (
        json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}
    )

    samples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    shape_rows: list[int] = []
    shape_columns: list[int] = []
    shape_cells: list[int] = []
    report_table_counts: list[int] = []
    content_counts: Counter[str] = Counter()
    content_first_table: dict[str, str] = {}
    quality_flag_counts: Counter[str] = Counter()
    tables_by_report: Counter[str] = Counter()
    maximum_ordinal: dict[str, int] = {}
    tiny_tables = single_row_tables = one_column_tables = single_cell_tables = 0
    wide_tables = tall_tables = missing_unit_tables = 0
    html_header_tables = merged_header_tables = missing_source_tables = 0

    with sqlite3.connect(path) as connection:
        connection.row_factory = sqlite3.Row
        integrity = str(connection.execute("PRAGMA integrity_check").fetchone()[0])
        report_count = int(connection.execute("SELECT COUNT(*) FROM reports").fetchone()[0])
        table_count = int(connection.execute("SELECT COUNT(*) FROM tables").fetchone()[0])
        cell_count = int(connection.execute("SELECT COUNT(*) FROM cells").fetchone()[0])
        failure_count = int(connection.execute("SELECT COUNT(*) FROM build_failures").fetchone()[0])

        for row in connection.execute(
            """
            SELECT table_id, report_id, ordinal, dashboard_reference, page, start_char,
                   end_char, title, unit, raw_html, wide_json, row_count, column_count
                   , quality_flags_json, retrieval_eligible, quality_version
            FROM tables ORDER BY report_id, ordinal
            """
        ):
            row_count = int(row["row_count"])
            column_count = int(row["column_count"])
            shape_rows.append(row_count)
            shape_columns.append(column_count)
            shape_cells.append(row_count * column_count)
            tables_by_report[row["report_id"]] += 1
            maximum_ordinal[row["report_id"]] = max(
                maximum_ordinal.get(row["report_id"], -1), int(row["ordinal"])
            )
            summary = {
                "table_id": row["table_id"],
                "dashboard_reference": row["dashboard_reference"],
                "page": row["page"],
                "title": row["title"],
                "rows": row_count,
                "columns": column_count,
            }
            if row_count <= 1 or column_count <= 1:
                tiny_tables += 1
                _sample(samples["tiny_tables"], summary, sample_limit)
            if row_count == 1:
                single_row_tables += 1
            if column_count <= 1:
                one_column_tables += 1
            if row_count == 1 and column_count == 1:
                single_cell_tables += 1
            if column_count > 20:
                wide_tables += 1
                _sample(samples["wide_tables"], summary, sample_limit)
            if row_count > 100:
                tall_tables += 1
                _sample(samples["tall_tables"], summary, sample_limit)
            if not row["unit"]:
                missing_unit_tables += 1
                _sample(samples["missing_unit_tables"], summary, sample_limit)
            raw_html = str(row["raw_html"])
            if "<th" in raw_html.lower():
                html_header_tables += 1
            if re.search(r"\b(?:rowspan|colspan)\s*=", raw_html, re.IGNORECASE):
                merged_header_tables += 1
                _sample(samples["merged_header_tables"], summary, sample_limit)
            if row["start_char"] is None or row["end_char"] is None:
                missing_source_tables += 1
                _sample(samples["missing_source_tables"], summary, sample_limit)
            content_hash = hashlib.sha256(str(row["wide_json"]).encode()).hexdigest()
            content_counts[content_hash] += 1
            content_first_table.setdefault(content_hash, str(row["table_id"]))
            quality_flag_counts.update(json.loads(row["quality_flags_json"]))

        report_table_counts.extend(tables_by_report.values())
        zero_table_reports = report_count - len(tables_by_report)
        report_table_counts.extend([0] * zero_table_reports)

        raw_start_tags = raw_complete_tables = 0
        reports_with_unclosed_tables = 0
        parser_gap_reports = 0
        parser_gap_tables = 0
        for row in connection.execute(
            "SELECT report_id, raw_text_zlib FROM reports ORDER BY report_id"
        ):
            raw = zlib.decompress(row["raw_text_zlib"]).decode("utf-8")
            starts = len(TABLE_START_PATTERN.findall(raw))
            complete = len(COMPLETE_TABLE_PATTERN.findall(raw))
            persisted = tables_by_report[row["report_id"]]
            raw_start_tags += starts
            raw_complete_tables += complete
            if starts != complete:
                reports_with_unclosed_tables += 1
                _sample(
                    samples["unclosed_table_reports"],
                    {
                        "report_id": row["report_id"],
                        "table_starts": starts,
                        "complete_tables": complete,
                    },
                    sample_limit,
                )
            gap = complete - persisted
            if complete == 0:
                _sample(
                    samples["zero_table_reports"],
                    {"report_id": row["report_id"]},
                    sample_limit,
                )
            if gap > 0:
                parser_gap_reports += 1
                parser_gap_tables += gap
                _sample(
                    samples["parser_gap_reports"],
                    {
                        "report_id": row["report_id"],
                        "complete_tables": complete,
                        "persisted_tables": persisted,
                        "gap": gap,
                    },
                    sample_limit,
                )

        value_row = connection.execute(
            """
            SELECT
                SUM(CASE WHEN numeric_value IS NOT NULL THEN 1 ELSE 0 END),
                SUM(CASE WHEN numeric_text IS NOT NULL THEN 1 ELSE 0 END),
                SUM(CASE WHEN period IS NOT NULL THEN 1 ELSE 0 END),
                SUM(CASE WHEN raw_value IS NULL OR TRIM(raw_value) = '' THEN 1 ELSE 0 END)
            FROM cells
            """
        ).fetchone()
        numeric_cells = int(value_row[0] or 0)
        oversized_numeric_cells = int(value_row[1] or 0)
        period_cells = int(value_row[2] or 0)
        blank_cells = int(value_row[3] or 0)
        suspicious_cell_count = int(
            connection.execute(
                "SELECT COUNT(*) FROM cells WHERE quality_flags_json != '[]'"
            ).fetchone()[0]
        )
        retrieval_eligible_tables = int(
            connection.execute(
                "SELECT COUNT(*) FROM tables WHERE retrieval_eligible = 1"
            ).fetchone()[0]
        )
        current_quality_tables = int(
            connection.execute("SELECT COUNT(*) FROM tables WHERE quality_version > 0").fetchone()[
                0
            ]
        )

        for row in connection.execute(
            """
            SELECT table_id, row_index, column_index, row_label, column_label,
                   raw_value, numeric_text
            FROM cells WHERE numeric_text IS NOT NULL
            ORDER BY table_id, row_index, column_index
            """
        ):
            raw_value = str(row["raw_value"])
            numeric_text = str(row["numeric_text"])
            _sample(
                samples["oversized_numeric_cells"],
                {
                    "table_id": row["table_id"],
                    "row_index": row["row_index"],
                    "column_index": row["column_index"],
                    "row_label": row["row_label"],
                    "column_label": row["column_label"],
                    "raw_value_length": len(raw_value),
                    "raw_value_preview": raw_value[:200],
                    "numeric_text_length": len(numeric_text),
                    "numeric_text_preview": numeric_text[:200],
                },
                sample_limit,
            )

        no_numeric_tables = 0
        numeric_density_buckets: Counter[str] = Counter()
        for row in connection.execute(
            """
            SELECT t.table_id, t.dashboard_reference, t.page, t.title,
                   t.row_count, t.column_count,
                   SUM(CASE WHEN c.numeric_value IS NOT NULL OR c.numeric_text IS NOT NULL
                            THEN 1 ELSE 0 END) AS numeric_count
            FROM tables t LEFT JOIN cells c ON c.table_id = t.table_id
            GROUP BY t.table_id
            ORDER BY t.table_id
            """
        ):
            table_cells = int(row["row_count"]) * int(row["column_count"])
            density = int(row["numeric_count"] or 0) / table_cells if table_cells else 0.0
            if density == 0:
                bucket = "zero"
            elif density < 0.10:
                bucket = "0_to_10_percent"
            elif density < 0.25:
                bucket = "10_to_25_percent"
            elif density < 0.50:
                bucket = "25_to_50_percent"
            elif density < 0.75:
                bucket = "50_to_75_percent"
            else:
                bucket = "75_to_100_percent"
            numeric_density_buckets[bucket] += 1
            if not row["numeric_count"]:
                no_numeric_tables += 1
                _sample(samples["no_numeric_tables"], dict(row), sample_limit)

    duplicate_groups = sum(count > 1 for count in content_counts.values())
    duplicate_excess = sum(count - 1 for count in content_counts.values() if count > 1)
    for content_hash, count in sorted(content_counts.items(), key=lambda item: (-item[1], item[0])):
        if count <= 1:
            continue
        _sample(
            samples["duplicate_wide_tables"],
            {
                "content_hash": content_hash,
                "count": count,
                "first_table_id": content_first_table[content_hash],
            },
            sample_limit,
        )

    ordinal_gap_reports = 0
    ordinal_gap_tables = 0
    for report_id, count in tables_by_report.items():
        gap = maximum_ordinal[report_id] + 1 - count
        if gap > 0:
            ordinal_gap_reports += 1
            ordinal_gap_tables += gap

    reference_delta = (
        table_count - reference_table_count if reference_table_count is not None else None
    )
    corpus = {
        "database_bytes": path.stat().st_size,
        "integrity": integrity,
        "reports": report_count,
        "tables": table_count,
        "cells": cell_count,
        "build_failures": failure_count,
        "corpus_schema_version": manifest.get("corpus_schema_version"),
        "parser_version": manifest.get("parser_version"),
        "source_digest": manifest.get("source_digest"),
    }
    parsing = {
        "raw_table_start_tags": raw_start_tags,
        "raw_complete_tables": raw_complete_tables,
        "persisted_tables": table_count,
        "complete_but_not_persisted": parser_gap_tables,
        "reports_with_parser_gap": parser_gap_reports,
        "reports_with_unclosed_tables": reports_with_unclosed_tables,
        "zero_table_reports": zero_table_reports,
        "ordinal_gap_reports": ordinal_gap_reports,
        "ordinal_gap_tables": ordinal_gap_tables,
        "reference_table_count": reference_table_count,
        "reference_delta": reference_delta,
    }
    structure = {
        "tables_per_report": _distribution(report_table_counts),
        "rows_per_table": _distribution(shape_rows),
        "columns_per_table": _distribution(shape_columns),
        "cells_per_table": _distribution(shape_cells),
        "tiny_tables": tiny_tables,
        "single_row_tables": single_row_tables,
        "one_column_tables": one_column_tables,
        "single_cell_tables": single_cell_tables,
        "wide_tables_over_20_columns": wide_tables,
        "tall_tables_over_100_rows": tall_tables,
        "html_header_tables": html_header_tables,
        "merged_header_tables": merged_header_tables,
        "missing_unit_tables": missing_unit_tables,
        "missing_source_tables": missing_source_tables,
    }
    values = {
        "numeric_cells": numeric_cells,
        "oversized_numeric_cells": oversized_numeric_cells,
        "numeric_density": round(
            (numeric_cells + oversized_numeric_cells) / cell_count if cell_count else 0.0, 6
        ),
        "period_labeled_cells": period_cells,
        "period_coverage": round(period_cells / cell_count if cell_count else 0.0, 6),
        "blank_cells": blank_cells,
        "blank_density": round(blank_cells / cell_count if cell_count else 0.0, 6),
        "tables_without_numeric_cells": no_numeric_tables,
        "table_numeric_density_buckets": dict(sorted(numeric_density_buckets.items())),
    }
    duplicates = {
        "unique_wide_contents": len(content_counts),
        "duplicate_content_groups": duplicate_groups,
        "duplicate_table_excess": duplicate_excess,
    }
    quality = {
        "classified_tables": current_quality_tables,
        "retrieval_eligible_tables": retrieval_eligible_tables,
        "retrieval_ineligible_tables": table_count - retrieval_eligible_tables,
        "suspicious_cells": suspicious_cell_count,
        "table_flag_counts": dict(sorted(quality_flag_counts.items())),
    }
    return CorpusAudit(
        schema_version=AUDIT_SCHEMA_VERSION,
        corpus=corpus,
        parsing=parsing,
        structure=structure,
        values=values,
        quality=quality,
        duplicates=duplicates,
        samples={name: rows for name, rows in sorted(samples.items())},
    )


def write_corpus_audit(audit: CorpusAudit, output_path: Path | str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(audit.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path.resolve()
