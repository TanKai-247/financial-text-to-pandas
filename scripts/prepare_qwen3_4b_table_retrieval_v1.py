"""Prepare leakage-safe Phase-3 Step-1 table-retrieval inputs and contracts."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from finpandas.retrieval.qwen_table_v1 import contract_hash, serialization_contract

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CATALOG_SHA256 = "c3ee25a6d47f28f7027b70d75b9f5d46199c2a4d8dc1e6d8a2fb96a454418aeb"
MODEL_ID = "Qwen/Qwen3-Embedding-4B"
RERANKER_ID = "Qwen/Qwen3-Reranker-4B"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def jsonl(path: Path) -> Iterable[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"invalid JSONL at {path}:{line_number}") from error


def atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def extract_table_ids(value: Any) -> list[str]:
    result: list[str] = []
    if isinstance(value, str) and "|table_" in value:
        result.append(value)
    elif isinstance(value, list):
        for item in value:
            result.extend(extract_table_ids(item))
    elif isinstance(value, dict):
        for key in ("table_id", "gold_table"):
            result.extend(extract_table_ids(value.get(key)))
    return list(dict.fromkeys(result))


def required_groups(record: dict[str, Any]) -> list[list[str]]:
    reference = record["gold_source_information"].get("evidence_reference")
    if record["gold_source"] == "reranker_dev_v2_gold":
        groups: list[list[str]] = []
        for slot in reference if isinstance(reference, list) else []:
            if not isinstance(slot, dict):
                continue
            alternatives = extract_table_ids(slot)
            if alternatives:
                groups.append(alternatives)
        unique = {tuple(sorted(group)): group for group in groups}
        return [unique[key] for key in sorted(unique)]
    return [[table_id] for table_id in extract_table_ids(reference)]


def strict_gold24_exclusions(root: Path) -> set[int]:
    """Exclude compound Gold24 rows whose authoritative table mapping is incomplete."""
    path = root / "data/dev/dev_24_gold_final.jsonl"
    return {
        int(row["question_id"])
        for row in jsonl(path)
        if row.get("requires_multiple_documents") is True
    }


def normalize_tickers(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value] if value else []
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    return []


def recall_safe_hard_tickers(question: str, tickers: list[str]) -> list[str]:
    """Disable incomplete single-ticker constraints for explicit entity comparisons."""
    folded = question.casefold()
    organization_markers = ("ctcp", "c\u00f4ng ty", "ng\u00e2n h\u00e0ng", "t\u1ed5ng c\u00f4ng ty")
    marker_count = sum(folded.count(marker) for marker in organization_markers)
    if len(tickers) == 1 and " v\u00e0 " in folded and marker_count >= 2:
        return []
    return tickers


def prepare_records(root: Path, catalog: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    source = root / "data/evaluation/phase2_program_ranker/phase2_train124.json"
    payload = json.loads(source.read_text(encoding="utf-8"))
    authoritative = payload["records"]
    if len(authoritative) != 124 or len({int(row["qid"]) for row in authoritative}) != 124:
        raise RuntimeError("authoritative source must contain exactly 124 unique QIDs")

    excluded_gold24 = strict_gold24_exclusions(root)
    with sqlite3.connect(f"file:{catalog.resolve()}?mode=ro", uri=True) as connection:
        known = {str(row[0]) for row in connection.execute("SELECT table_id FROM table_catalog")}

    evaluable: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    for row in sorted(authoritative, key=lambda item: int(item["qid"])):
        qid = int(row["qid"])
        groups = required_groups(row)
        missing = sorted({table_id for group in groups for table_id in group} - known)
        reason: str | None = None
        if row["gold_source"] == "gold24_final" and qid in excluded_gold24:
            reason = "incomplete_authoritative_multi_table_mapping"
        elif not groups:
            reason = "no_authoritative_table_reference"
        elif missing:
            reason = "table_reference_not_in_frozen_catalog"
        if reason:
            exclusions.append(
                {
                    "qid": qid,
                    "gold_source": row["gold_source"],
                    "reason": reason,
                    "missing": missing,
                }
            )
            continue
        tickers = recall_safe_hard_tickers(
            str(row["question"]), normalize_tickers(row.get("ticker"))
        )
        evaluable.append(
            {
                "qid": qid,
                "question": row["question"],
                "gold_source": row["gold_source"],
                "required_table_groups": groups,
                "required_table_group_count": len(groups),
                "table_count_class": "single-table" if len(groups) == 1 else "multi-table",
                "difficulty": None,
                "query_metadata": {
                    "tickers": tickers,
                    "years": [int(year) for year in row.get("years", [])],
                    "scope": row.get("scope") or "unknown",
                },
                "qwen_raw_top100": [],
                "reranked_top20": [],
            }
        )
    return evaluable, exclusions


def contract_markdown() -> str:
    contract = serialization_contract()
    return f"""# Qwen3-4B Table Retrieval Serialization Contract v1

- Source: frozen Step-0 `table_catalog.retrieval_text_zlib`.
- Metadata retained: company/ticker, fiscal year, scope, statement type, unit/currency,
  title, section context, column hierarchy, and row hierarchy.
- Row projection: all rows through 80 rows; longer tables use deterministic evenly-spaced
  sampling including the first and final rows.
- Each retained row is capped at 500 characters after whitespace normalization.
- Query format: `{contract["query_format"]}`.
- Table IDs are mapping keys and are not embedded as the only document content.
- Contract SHA256: `{contract_hash()}`.
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--catalog",
        type=Path,
        default=ROOT / "data/processed/vifinqa_cell_catalog/cell_catalog.sqlite",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/evaluation/qwen3_4b_retrieval_v1",
    )
    args = parser.parse_args()
    actual_catalog_hash = sha256(args.catalog)
    if actual_catalog_hash != EXPECTED_CATALOG_SHA256:
        raise RuntimeError(f"frozen Cell Catalog SHA256 mismatch: {actual_catalog_hash}")

    records, exclusions = prepare_records(args.root, args.catalog)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records_path = args.output_dir / "retrieval_eval_records.jsonl"
    records_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8"
    )
    atomic_json(
        args.output_dir / "retrieval_config.json",
        {
            "schema_version": "1.0",
            "step0_catalog": str(args.catalog),
            "step0_catalog_sha256": actual_catalog_hash,
            "authoritative_qids": 124,
            "retrieval_evaluable_qids": len(records),
            "required_gold_table_groups": sum(row["required_table_group_count"] for row in records),
            "excluded_qids": exclusions,
            "embedding": {
                "model_id": MODEL_ID,
                "revision": None,
                "pooling": "model-card SentenceTransformer last-token pooling",
                "query_instruction": serialization_contract()["query_format"],
                "dimension": 2560,
                "normalized": True,
                "dtype": "float16 inference / float16 persisted",
                "batch_size": 2,
                "device": "cuda:T4",
                "maximum_sequence_length": 2048,
            },
            "index": {"type": "exact sharded cosine", "shard_size": 5000},
            "metadata": {
                "hard_filter": "explicit ticker(s) only",
                "soft_features": {"exact_year": 0.02, "adjacent_year": 0.008, "scope": 0.01},
            },
            "reranker": {
                "model_id": RERANKER_ID,
                "revision": None,
                "input": "official Qwen3 query/document yes-no relevance template",
                "max_sequence_length": 2048,
                "batch_size": 1,
                "device": "cuda:T4",
                "instruction": serialization_contract()["query_format"],
                "dtype": "float16",
                "quantization": None,
                "score": "raw CrossEncoder logit difference; descending",
            },
            "candidate_pool": 50,
            "raw_retrieval_depth": 100,
            "fine_tuned": False,
            "bm25_hybrid": False,
        },
    )
    atomic_json(
        args.output_dir / "model_budget_manifest.json",
        {
            "competition_limit_billion": 14,
            "limit_is_strictly_less_than": True,
            "models": [
                {
                    "id": MODEL_ID,
                    "role": "table_embedding",
                    "approx_parameters_billion": 4,
                },
                {
                    "id": RERANKER_ID,
                    "role": "table_reranking",
                    "approx_parameters_billion": 4,
                },
            ],
            "step1_unique_parameters_billion": 8,
            "reserved_future_solver_budget_billion": 4,
            "projected_system_unique_parameters_billion": 12,
            "within_limit": True,
            "same_model_reuse_counted_once": True,
        },
    )
    (args.output_dir / "table_serialization_contract.md").write_text(
        contract_markdown(), encoding="utf-8"
    )
    atomic_json(
        args.output_dir / "table_serialization_hash.json",
        {
            "algorithm": "SHA256",
            "contract_sha256": contract_hash(),
            "contract": serialization_contract(),
        },
    )
    atomic_json(
        args.output_dir / "evaluation_preflight.json",
        {
            "authoritative_qids": 124,
            "retrieval_evaluable_qids": len(records),
            "required_gold_table_groups": sum(row["required_table_group_count"] for row in records),
            "single_table": sum(row["table_count_class"] == "single-table" for row in records),
            "multi_table": sum(row["table_count_class"] == "multi-table" for row in records),
            "source_counts": dict(Counter(row["gold_source"] for row in records)),
            "difficulty_labels_available": 0,
            "excluded": exclusions,
            "sealed_heldout_loaded": False,
            "predictions_used_as_gold": False,
        },
    )
    print(
        json.dumps(
            {
                "authoritative": 124,
                "evaluable": len(records),
                "required_groups": sum(row["required_table_group_count"] for row in records),
                "excluded": len(exclusions),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
