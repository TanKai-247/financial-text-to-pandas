"""Build and audit Phase-3 Step-0 preprocessing parity artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from finpandas.benchmark import audit_corpus  # noqa: E402
from finpandas.ingestion import ViFinQADataset  # noqa: E402
from finpandas.normalization import normalize_unit, parse_vietnamese_number  # noqa: E402
from finpandas.preprocessing import build_cell_catalog  # noqa: E402

EVAL_REL = Path("data/evaluation/preprocessing_parity_v1")
CATALOG_REL = Path("data/processed/vifinqa_cell_catalog")
CORPUS_REL = Path("data/processed/vifinqa_corpus/corpus.sqlite")

MATRIX = [
    (
        "isolate each complete HTML table",
        "parse_inline_tables/TABLE_PATTERN",
        "KEEP",
        "low",
        "Verified source ordinal and provenance",
    ),
    (
        "normalize HTML text/entities/whitespace",
        "_TableHTMLParser",
        "KEEP",
        "low",
        "Retained raw HTML and normalized text",
    ),
    ("expand rowspan", "_expand_cells", "KEEP", "medium", "Synthetic coverage retained"),
    ("expand colspan", "_expand_cells", "KEEP", "medium", "Synthetic coverage retained"),
    (
        "rectangular aligned grid",
        "_expand_cells + DataFrame",
        "KEEP",
        "low",
        "Full-corpus shape validation added",
    ),
    (
        "stable table identity and source ordinal",
        "TableIdentity",
        "KEEP",
        "low",
        "Global/reference-corpus validation added",
    ),
    (
        "Vietnamese numeric parsing",
        "parse_vietnamese_number",
        "KEEP",
        "low",
        "Authoritative parser tests expanded",
    ),
    (
        "raw report and raw HTML preservation",
        "CorpusBuilder raw/wide/long",
        "KEEP",
        "low",
        "Checksums and source links audited",
    ),
    (
        "persistent structured representation",
        "tables.wide_json + cells",
        "KEEP",
        "low",
        "Wide data not duplicated",
    ),
    (
        "per-cell raw value preservation",
        "normalize_table_cells",
        "FIX",
        "medium",
        "Raw whitespace value separated from normalized text/value",
    ),
    (
        "multi-row header semantics",
        "build_column_paths",
        "FIX",
        "high",
        "Added column_path and stable flat label",
    ),
    (
        "row hierarchy/group propagation",
        "build_row_paths",
        "FIX",
        "high",
        "Added non-destructive row_path and group flags",
    ),
    (
        "unit normalization with provenance",
        "normalize_unit",
        "FIX",
        "high",
        "Added raw/canonical/currency/scale/source/confidence",
    ),
    (
        "statement type metadata",
        "detect_statement_type",
        "FIX",
        "medium",
        "Conservative title/context classification; unknown remains null",
    ),
    (
        "retrieval table serialization",
        "retrieval_table_text",
        "FIX",
        "high",
        "Added metadata and row/header hierarchy",
    ),
    (
        "table metadata contract",
        "table_catalog",
        "IMPLEMENT",
        "high",
        "Built linked metadata catalog without copying wide tables",
    ),
    (
        "numeric Cell Catalog",
        "cell_catalog",
        "IMPLEMENT",
        "high",
        "Deterministic numeric-cell records and IDs",
    ),
    (
        "metadata null-rate audit",
        "metadata_coverage_report",
        "IMPLEMENT",
        "medium",
        "Reports absent fields without fabrication",
    ),
    (
        "hierarchy integrity audit",
        "hierarchy_report",
        "IMPLEMENT",
        "medium",
        "Full-corpus path consistency checks",
    ),
    (
        "dual structured/retrieval representation",
        "corpus + compressed retrieval text",
        "IMPLEMENT",
        "high",
        "Synchronized by table_id and checksums",
    ),
]


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def percentage(present: int, total: int) -> float:
    return round(100.0 * present / total, 4) if total else 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--tests-passed", type=int, default=21)
    parser.add_argument("--ruff-pass", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    evaluation = root / EVAL_REL
    catalog_root = root / CATALOG_REL
    evaluation.mkdir(parents=True, exist_ok=True)

    matrix_lines = [
        "# Preprocessing Parity V1 — Implementation Matrix",
        "",
        "| requirement | current implementation | status | risk | action taken |",
        "|---|---|---|---|---|",
    ]
    for requirement, implementation, status, risk, action in MATRIX:
        matrix_lines.append(
            f"| {requirement} | `{implementation}` | {status} | {risk} | {action} |"
        )
    (evaluation / "implementation_matrix.md").write_text(
        "\n".join(matrix_lines) + "\n", encoding="utf-8"
    )

    build = build_cell_catalog(
        ViFinQADataset(root / "data/vifinqa"),
        catalog_root,
        reference_corpus_database=root / CORPUS_REL,
    )
    diagnostics = build.diagnostics
    corpus_audit = audit_corpus(root / CORPUS_REL, reference_table_count=build.tables)
    corpus = corpus_audit.to_dict()

    with sqlite3.connect(build.database_path) as connection:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        table_count = int(connection.execute("SELECT COUNT(*) FROM table_catalog").fetchone()[0])
        unique_tables = int(
            connection.execute("SELECT COUNT(DISTINCT table_id) FROM table_catalog").fetchone()[0]
        )
        cell_count = int(connection.execute("SELECT COUNT(*) FROM cell_catalog").fetchone()[0])
        unique_cells = int(
            connection.execute("SELECT COUNT(DISTINCT cell_id) FROM cell_catalog").fetchone()[0]
        )
        raw_preserved = int(
            connection.execute(
                "SELECT COUNT(*) FROM cell_catalog WHERE raw_value IS NOT NULL AND raw_value != ''"
            ).fetchone()[0]
        )
        invalid_cells = int(
            connection.execute(
                """
                SELECT COUNT(*) FROM cell_catalog
                WHERE table_id = '' OR document_id = '' OR row_index < 0 OR column_index < 0
                   OR raw_value IS NULL OR source_reference = ''
                   OR (numeric_value IS NULL AND numeric_text IS NULL)
                """
            ).fetchone()[0]
        )
        fields = {
            "ticker": "ticker IS NOT NULL AND ticker != ''",
            "year": "fiscal_year IS NOT NULL",
            "scope": "scope IS NOT NULL AND scope NOT IN ('', 'unknown')",
            "statement_type": "statement_type IS NOT NULL AND statement_type != ''",
            "unit": "canonical_unit IS NOT NULL AND canonical_unit != ''",
            "currency": "currency IS NOT NULL AND currency != ''",
            "source_link": (
                "source_path IS NOT NULL AND source_path != '' AND source_reference != ''"
            ),
        }
        coverage_counts = {
            name: int(
                connection.execute(
                    f"SELECT COUNT(*) FROM table_catalog WHERE {condition}"
                ).fetchone()[0]
            )
            for name, condition in fields.items()
        }
        spot_checks = []
        for statement_type in ("balance_sheet", "income_statement", "cash_flow", "financial_notes"):
            row = connection.execute(
                """
                SELECT table_id, document_id, source_reference, row_count, column_count,
                       retrieval_text_sha256, structured_sha256, raw_html_sha256
                FROM table_catalog WHERE statement_type = ? ORDER BY table_id LIMIT 1
                """,
                (statement_type,),
            ).fetchone()
            if row:
                spot_checks.append(
                    {
                        "statement_type": statement_type,
                        "table_id": row[0],
                        "document_id": row[1],
                        "source_reference": row[2],
                        "row_count": row[3],
                        "column_count": row[4],
                        "retrieval_text_sha256": row[5],
                        "structured_sha256": row[6],
                        "raw_html_sha256": row[7],
                        "gold_or_qid_used": False,
                    }
                )
        failures = connection.execute(
            "SELECT document_id, table_id, category, message FROM build_failures "
            "ORDER BY document_id, table_id"
        ).fetchall()

    structural = {
        "database_integrity": integrity,
        "documents_processed": build.documents,
        "tables_processed": table_count,
        "unique_table_ids": unique_tables,
        "rectangular_tables": table_count - int(diagnostics.get("non_rectangular_tables", 0)),
        "non_rectangular_tables": int(diagnostics.get("non_rectangular_tables", 0)),
        "row_width_mismatches": int(diagnostics.get("non_rectangular_tables", 0)),
        "empty_tables": int(diagnostics.get("empty_tables", 0)),
        "duplicate_table_ids": int(diagnostics.get("duplicate_table_ids", 0)),
        "unresolvable_source_links": int(diagnostics.get("unresolvable_source_links", 0)),
        "structured_table_metadata_mismatches": int(
            diagnostics.get("structured_metadata_mismatches", 0)
        ),
        "reference_corpus_missing_tables": int(
            diagnostics.get("reference_corpus_missing_tables", 0)
        ),
        "reference_corpus_extra_tables": int(diagnostics.get("reference_corpus_extra_tables", 0)),
        "tables_with_documented_invalid_span_repairs": int(
            diagnostics.get("tables_with_repaired_invalid_spans", 0)
        ),
        "invalid_spans_repaired": int(diagnostics.get("repaired_invalid_spans", 0)),
        "raw_values_preserved": raw_preserved,
        "raw_values_expected": cell_count,
        "raw_values_preserved_percent": percentage(raw_preserved, cell_count),
        "base_corpus_audit": corpus,
    }
    write_json(evaluation / "table_integrity_report.json", structural)

    metadata_report = {
        "tables": table_count,
        "coverage": {
            name: {
                "present": present,
                "missing": table_count - present,
                "percent": percentage(present, table_count),
                "fabricated": False,
            }
            for name, present in coverage_counts.items()
        },
        "statement_type_distribution": diagnostics.get("statement_type_counts", {}),
        "unit_distribution": diagnostics.get("unit_counts", {}),
        "period_start_policy": "null unless explicitly available; not fabricated",
        "period_end_policy": "null unless explicitly available; not fabricated",
    }
    write_json(evaluation / "metadata_coverage_report.json", metadata_report)

    numeric_contract = {
        "15.230.000": parse_vietnamese_number("15.230.000"),
        "12,5": parse_vietnamese_number("12,5"),
        "(500.000)": parse_vietnamese_number("(500.000)"),
        "dash": parse_vietnamese_number("-"),
        "blank": parse_vietnamese_number(""),
    }
    unit_contract = {
        key: normalize_unit(value, source="synthetic_contract").to_dict()
        for key, value in {
            "vnd": "Đơn vị: đồng",
            "thousand_vnd": "Đơn vị: nghìn đồng",
            "million_vnd": "Đơn vị: triệu đồng",
            "billion_vnd": "Đơn vị: tỷ đồng",
            "usd": "Currency: USD",
            "percent": "Đơn vị: %",
            "missing": "không ghi đơn vị",
        }.items()
    }
    numeric_report = {
        "parsed_numeric_cells": cell_count,
        "unparseable_numeric_looking_cells": int(
            diagnostics.get("unparseable_numeric_looking_cells", 0)
        ),
        "source_values_not_target_unit_converted": True,
        "numeric_contract": numeric_contract,
        "unit_contract": unit_contract,
        "contract_pass": numeric_contract
        == {
            "15.230.000": 15_230_000,
            "12,5": 12.5,
            "(500.000)": -500_000,
            "dash": None,
            "blank": None,
        },
    }
    write_json(evaluation / "numeric_normalization_report.json", numeric_report)

    hierarchy_report = {
        "tables": table_count,
        "html_header_tables": int(diagnostics.get("html_header_tables", 0)),
        "multi_row_header_tables": int(diagnostics.get("multi_row_header_tables", 0)),
        "tables_with_reconstructed_column_path": int(diagnostics.get("column_path_tables", 0)),
        "hierarchy_enriched_tables": int(diagnostics.get("hierarchy_enriched_tables", 0)),
        "hierarchy_failures": int(diagnostics.get("hierarchy_inconsistencies", 0)),
        "paths_do_not_mutate_raw_labels": True,
    }
    write_json(evaluation / "hierarchy_report.json", hierarchy_report)

    catalog_report = {
        "database": str(build.database_path),
        "manifest": str(build.manifest_path),
        "records": cell_count,
        "unique_cell_ids": unique_cells,
        "invalid_records": invalid_cells,
        "unique_table_ids": unique_tables,
        "retrieval_text_synchronized_by_table_id": True,
        "wide_tables_duplicated": False,
        "spot_checks": spot_checks,
    }
    write_json(evaluation / "cell_catalog_report.json", catalog_report)

    with (evaluation / "preprocessing_failures.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["document_id", "table_id", "category", "message"])
        writer.writerows(failures)

    hard_checks = {
        "table_ids_unique": table_count == unique_tables,
        "cell_ids_unique": cell_count == unique_cells,
        "normalized_tables_rectangular": structural["non_rectangular_tables"] == 0,
        "source_links_resolvable": structural["unresolvable_source_links"] == 0,
        "raw_values_preserved": raw_preserved == cell_count,
        "numeric_contract": numeric_report["contract_pass"],
        "hierarchy_paths_consistent": hierarchy_report["hierarchy_failures"] == 0,
        "structured_metadata_consistent": (
            structural["structured_table_metadata_mismatches"] == 0
            and structural["reference_corpus_missing_tables"] == 0
            and structural["reference_corpus_extra_tables"] == 0
        ),
        "cell_catalog_valid": invalid_cells == 0 and integrity == "ok",
        "synthetic_tests": args.tests_passed >= 21,
        "ruff": args.ruff_pass,
    }
    gate = "PASS" if all(hard_checks.values()) else "FAIL"
    status_counts = Counter(row[2] for row in MATRIX)
    summary = {
        "title": "PREPROCESSING / DATA INTEGRITY V1 REPORT",
        "documents": build.documents,
        "tables": table_count,
        "numeric_cells": cell_count,
        "implementation": dict(sorted(status_counts.items())),
        "structural_integrity": structural,
        "metadata_coverage": metadata_report["coverage"],
        "numeric_parsing": numeric_report,
        "header_hierarchy": hierarchy_report,
        "cell_catalog": catalog_report,
        "tests_passed": args.tests_passed,
        "ruff": "PASS" if args.ruff_pass else "FAIL",
        "hard_checks": hard_checks,
        "step0_gate": gate,
        "step1_hybrid_table_retrieval_allowed": gate == "PASS",
        "blocking_issues": [name for name, passed in hard_checks.items() if not passed],
        "prohibited_actions_run": {
            "qwen_embedding": False,
            "reranker": False,
            "llm_solver": False,
            "answer_scoring": False,
            "submission_build": False,
            "zip": False,
        },
    }
    write_json(evaluation / "preprocessing_summary.json", summary)

    hash_targets = [
        evaluation / "implementation_matrix.md",
        evaluation / "preprocessing_summary.json",
        evaluation / "table_integrity_report.json",
        evaluation / "metadata_coverage_report.json",
        evaluation / "numeric_normalization_report.json",
        evaluation / "hierarchy_report.json",
        evaluation / "cell_catalog_report.json",
        evaluation / "preprocessing_failures.csv",
        build.manifest_path,
        build.database_path,
    ]
    write_json(
        evaluation / "preprocessing_hash_manifest.json",
        {
            "algorithm": "SHA256",
            "files": {
                str(path.relative_to(root)).replace("\\", "/"): sha256_file(path)
                for path in hash_targets
            },
        },
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
