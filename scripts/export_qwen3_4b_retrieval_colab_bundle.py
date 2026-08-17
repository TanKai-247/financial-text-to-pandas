"""Export the compact Qwen3-4B/T4 Step-1B Colab input bundle."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
import sqlite3
import time
import zlib
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from finpandas.retrieval.qwen_table_v1 import (
    contract_hash,
    serialize_query,
    serialize_table_document,
)

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CATALOG_SHA256 = "c3ee25a6d47f28f7027b70d75b9f5d46199c2a4d8dc1e6d8a2fb96a454418aeb"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def jsonl(path: Path) -> Iterable[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def export_documents(catalog: Path, output: Path) -> tuple[int, int]:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    count = 0
    raw_bytes = 0
    query = """
        SELECT table_id, document_id, ticker, company, fiscal_year, scope, statement_type,
               canonical_unit, currency, title, section_context_json, column_paths_json,
               row_paths_json, source_reference, retrieval_text_zlib
        FROM table_catalog ORDER BY table_id
    """
    with (
        sqlite3.connect(f"file:{catalog.resolve()}?mode=ro", uri=True) as connection,
        temporary.open("wb") as raw_handle,
        gzip.GzipFile(
            filename="table_documents.jsonl",
            mode="wb",
            compresslevel=6,
            fileobj=raw_handle,
            mtime=0,
        ) as handle,
    ):
        for row in connection.execute(query):
            source_text = zlib.decompress(row[14]).decode("utf-8")
            column_paths = json.loads(row[11])
            row_paths = json.loads(row[12])
            unique_row_paths = list(dict.fromkeys(" > ".join(path) for path in row_paths if path))
            row_positions = (
                list(range(len(unique_row_paths)))
                if len(unique_row_paths) <= 40
                else sorted(
                    {round(index * (len(unique_row_paths) - 1) / 39) for index in range(40)}
                )
            )
            record = {
                "table_id": row[0],
                "document_id": row[1],
                "ticker": row[2],
                "company": row[3],
                "fiscal_year": row[4],
                "scope": row[5],
                "statement_type": row[6],
                "unit": row[7],
                "currency": row[8],
                "title": row[9],
                "section_context": json.loads(row[10]),
                "column_hierarchy_summary": [" > ".join(path) for path in column_paths],
                "row_hierarchy_summary": {
                    "path_count": len(unique_row_paths),
                    "representative_paths": [unique_row_paths[index] for index in row_positions],
                },
                "source_reference": row[13],
                "text": serialize_table_document(source_text),
            }
            line = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            encoded = line.encode("utf-8")
            handle.write(encoded)
            raw_bytes += len(encoded)
            count += 1
            if count % 10_000 == 0:
                print(f"serialized {count}/146246 tables", flush=True)
    temporary.replace(output)
    return count, raw_bytes


def export_queries(root: Path, prepared_records: Path, preflight: Path, output: Path) -> int:
    authoritative = json.loads(
        (root / "data/evaluation/phase2_program_ranker/phase2_train124.json").read_text(
            encoding="utf-8"
        )
    )["records"]
    evaluated = {int(row["qid"]): row for row in jsonl(prepared_records)}
    exclusions = {
        int(row["qid"]): row["reason"]
        for row in json.loads(preflight.read_text(encoding="utf-8"))["excluded"]
    }
    rows: list[dict[str, Any]] = []
    for source in sorted(authoritative, key=lambda item: int(item["qid"])):
        qid = int(source["qid"])
        evaluated_row = evaluated.get(qid)
        metadata = (
            evaluated_row["query_metadata"]
            if evaluated_row
            else {
                "tickers": source.get("ticker")
                if isinstance(source.get("ticker"), list)
                else ([source["ticker"]] if source.get("ticker") else []),
                "years": source.get("years", []),
                "scope": source.get("scope") or "unknown",
            }
        )
        rows.append(
            {
                "qid": qid,
                "question": source["question"],
                "query_text": serialize_query(source["question"]),
                "query_metadata": metadata,
                "retrieval_evaluable": evaluated_row is not None,
                "exclusion_reason": exclusions.get(qid),
                "required_table_groups": evaluated_row["required_table_groups"]
                if evaluated_row
                else [],
                "table_count_class": evaluated_row["table_count_class"] if evaluated_row else None,
                "difficulty": None,
                "gold_answer_included": False,
            }
        )
    if len(rows) != 124 or len({row["qid"] for row in rows}) != 124:
        raise RuntimeError("query export must contain exactly 124 unique authoritative QIDs")
    output.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8"
    )
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--catalog",
        type=Path,
        default=ROOT / "data/processed/vifinqa_cell_catalog/cell_catalog.sqlite",
    )
    parser.add_argument(
        "--bundle-root",
        type=Path,
        default=ROOT
        / "outputs/handoffs/qwen3_4b_retrieval_v1_colab/financial-text-to-pandas-colab",
    )
    args = parser.parse_args()
    evaluation = args.root / "data/evaluation/qwen3_4b_retrieval_v1"
    for required in (
        evaluation / "retrieval_eval_records.jsonl",
        evaluation / "evaluation_preflight.json",
        evaluation / "retrieval_config.json",
        evaluation / "model_budget_manifest.json",
    ):
        if not required.is_file():
            raise FileNotFoundError(required)
    actual_catalog_hash = sha256(args.catalog)
    if actual_catalog_hash != EXPECTED_CATALOG_SHA256:
        raise RuntimeError(f"frozen Cell Catalog SHA256 mismatch: {actual_catalog_hash}")

    started = time.perf_counter()
    for name in (
        "input",
        "embedding_checkpoints",
        "embeddings",
        "index",
        "retrieval",
        "reranker",
        "outputs",
        "logs",
        "scripts",
    ):
        (args.bundle_root / name).mkdir(parents=True, exist_ok=True)
    documents = args.bundle_root / "input/table_documents.jsonl.gz"
    count, uncompressed_bytes = export_documents(args.catalog, documents)
    if count != 146_246:
        raise RuntimeError(f"expected 146246 table documents, found {count}")
    queries = args.bundle_root / "input/evaluation_queries.jsonl"
    query_count = export_queries(
        args.root,
        evaluation / "retrieval_eval_records.jsonl",
        evaluation / "evaluation_preflight.json",
        queries,
    )
    model_budget = args.bundle_root / "input/model_budget_manifest.json"
    shutil.copy2(evaluation / "model_budget_manifest.json", model_budget)
    shutil.copy2(
        args.root / "scripts/run_qwen3_4b_retrieval_colab.py",
        args.bundle_root / "scripts/run_qwen3_4b_retrieval_colab.py",
    )
    shutil.copy2(
        args.root / "notebooks/phase3_step1_qwen4b_colab.ipynb",
        args.bundle_root / "phase3_step1_qwen4b_colab.ipynb",
    )
    input_manifest = {
        "schema_version": "1.0",
        "table_count": count,
        "authoritative_query_count": query_count,
        "retrieval_evaluable_query_count": sum(
            row["retrieval_evaluable"] for row in jsonl(queries)
        ),
        "cell_catalog_included": False,
        "gold_answers_included": False,
        "sealed_heldout_included": False,
        "serialization_contract_sha256": contract_hash(),
        "source_cell_catalog_sha256": actual_catalog_hash,
        "documents_uncompressed_bytes": uncompressed_bytes,
        "files": {
            "table_documents.jsonl.gz": sha256(documents),
            "evaluation_queries.jsonl": sha256(queries),
            "model_budget_manifest.json": sha256(model_budget),
        },
        "export_wall_seconds": time.perf_counter() - started,
    }
    input_manifest_path = args.bundle_root / "input/input_manifest.json"
    atomic_json(input_manifest_path, input_manifest)
    atomic_json(evaluation / "colab_input_manifest.json", input_manifest)
    runner = args.bundle_root / "scripts/run_qwen3_4b_retrieval_colab.py"
    notebook = args.bundle_root / "phase3_step1_qwen4b_colab.ipynb"
    atomic_json(
        args.bundle_root / "handoff_manifest.json",
        {
            "algorithm": "SHA256",
            "cell_catalog_included": False,
            "files": {
                "input/input_manifest.json": sha256(input_manifest_path),
                "input/table_documents.jsonl.gz": sha256(documents),
                "input/evaluation_queries.jsonl": sha256(queries),
                "input/model_budget_manifest.json": sha256(model_budget),
                "scripts/run_qwen3_4b_retrieval_colab.py": sha256(runner),
                "phase3_step1_qwen4b_colab.ipynb": sha256(notebook),
            },
        },
    )
    print(json.dumps(input_manifest, indent=2))


if __name__ == "__main__":
    main()
