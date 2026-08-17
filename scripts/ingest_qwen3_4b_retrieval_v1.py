"""Verify Colab artifacts and produce the frozen Step-1 retrieval report locally."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from finpandas.retrieval.qwen_table_v1 import retrieval_metrics, validate_ranking

ROOT = Path(__file__).resolve().parents[1]


def read_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_and_verify_colab_manifest(bundle: Path) -> dict[str, Any]:
    manifest_path = bundle / "hash_manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mismatches: list[str] = []
    for relative, expected in manifest["files"].items():
        path = bundle / relative
        if not path.is_file() or sha256(path) != expected:
            mismatches.append(relative)
    if mismatches:
        raise RuntimeError(f"Colab hash mismatch/missing files: {mismatches}")
    return manifest


def load_rankings(path: Path, expected: int, depth: int) -> dict[int, list[str]]:
    rows = list(read_jsonl(path))
    if len(rows) != expected or len({int(row["qid"]) for row in rows}) != expected:
        raise RuntimeError(f"{path}: expected {expected} unique QIDs")
    result: dict[int, list[str]] = {}
    for row in rows:
        ranking = [str(item["table_id"]) for item in row["candidates"]]
        validate_ranking(ranking, maximum=depth)
        if len(ranking) != depth:
            raise RuntimeError(f"Q{row['qid']}: expected ranking depth {depth}, got {len(ranking)}")
        result[int(row["qid"])] = ranking
    return result


def table_metadata(documents: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(documents):
        table_id = str(row["table_id"])
        if table_id in result:
            raise RuntimeError(f"duplicate table ID in input: {table_id}")
        result[table_id] = {
            "ticker": str(row["ticker"]).upper(),
            "fiscal_year": int(row["fiscal_year"]),
            "scope": row.get("scope"),
        }
    if len(result) != 146_246:
        raise RuntimeError(f"expected 146246 table IDs, found {len(result)}")
    return result


def metadata_allows(query: dict[str, Any], table: dict[str, Any]) -> bool:
    tickers = {str(item).upper() for item in query["query_metadata"].get("tickers", [])}
    return not tickers or table["ticker"] in tickers


def subset_metrics(
    records: list[dict[str, Any]], key: str, cutoffs: tuple[int, ...]
) -> dict[str, Any]:
    if not records:
        return {"questions": 0, "available": False}
    return {"available": True, **retrieval_metrics(records, key, cutoffs)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--bundle-root",
        type=Path,
        default=ROOT
        / "outputs/handoffs/qwen3_4b_retrieval_v1_colab/financial-text-to-pandas-colab",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/evaluation/qwen3_4b_retrieval_v1",
    )
    parser.add_argument("--tests-passed", type=int, default=0)
    parser.add_argument("--ruff-pass", action="store_true")
    args = parser.parse_args()
    colab_manifest = load_and_verify_colab_manifest(args.bundle_root)
    model_budget = json.loads(
        (args.bundle_root / "input/model_budget_manifest.json").read_text(encoding="utf-8")
    )
    if (
        not model_budget["within_limit"]
        or model_budget["projected_system_unique_parameters_billion"] >= 14
    ):
        raise RuntimeError("competition model budget contract violated")
    input_manifest = json.loads(
        (args.bundle_root / "input/input_manifest.json").read_text(encoding="utf-8")
    )
    bad_inputs = [
        name
        for name, expected in input_manifest["files"].items()
        if not (args.bundle_root / "input" / name).is_file()
        or sha256(args.bundle_root / "input" / name) != expected
    ]
    if bad_inputs:
        raise RuntimeError(f"input hash mismatch/missing files: {bad_inputs}")
    if input_manifest["cell_catalog_included"] or input_manifest["gold_answers_included"]:
        raise RuntimeError("invalid Step-1A input policy")
    queries = [row for row in read_jsonl(args.bundle_root / "input/evaluation_queries.jsonl")]
    evaluable = [row for row in queries if row["retrieval_evaluable"]]
    if len(queries) != 124 or len(evaluable) != input_manifest["retrieval_evaluable_query_count"]:
        raise RuntimeError("query counts do not match the frozen input manifest")
    raw = load_rankings(args.bundle_root / "retrieval/qwen4b_top100.jsonl", len(evaluable), 100)
    reranked = load_rankings(args.bundle_root / "outputs/reranked_top20.jsonl", len(evaluable), 20)
    metadata = table_metadata(args.bundle_root / "input/table_documents.jsonl.gz")

    scored: list[dict[str, Any]] = []
    metadata_loss_qids: set[int] = set()
    mapping_error_qids: set[int] = set()
    metadata_lost_groups = 0
    for source in evaluable:
        qid = int(source["qid"])
        groups = source["required_table_groups"]
        for group in groups:
            known = [table_id for table_id in group if table_id in metadata]
            if not known:
                mapping_error_qids.add(qid)
            elif not any(metadata_allows(source, metadata[table_id]) for table_id in known):
                metadata_lost_groups += 1
                metadata_loss_qids.add(qid)
        scored.append(
            {
                **source,
                "qwen_raw_top100": raw[qid],
                "reranked_top20": reranked[qid],
            }
        )
    raw_metrics = retrieval_metrics(scored, "qwen_raw_top100", (10, 20, 50, 100))
    reranked_metrics = retrieval_metrics(scored, "reranked_top20", (1, 3, 5, 10, 20))

    failures: dict[str, set[int]] = defaultdict(set)
    for row in scored:
        qid = int(row["qid"])
        groups = row["required_table_groups"]
        raw50 = set(row["qwen_raw_top100"][:50])
        rerank10 = set(row["reranked_top20"][:10])
        raw_hits = [bool(set(group) & raw50) for group in groups]
        final_hits = [bool(set(group) & rerank10) for group in groups]
        if qid in metadata_loss_qids:
            failures["metadata_filter_loss"].add(qid)
        if any(not hit for hit in raw_hits):
            failures["absent_from_qwen_top50"].add(qid)
        if any(
            raw_hit and not final_hit
            for raw_hit, final_hit in zip(raw_hits, final_hits, strict=True)
        ):
            failures["dropped_by_reranker"].add(qid)
        if len(groups) > 1 and any(final_hits) and not all(final_hits):
            failures["partial_multi_table"].add(qid)
        if qid in mapping_error_qids:
            failures["mapping_error"].add(qid)

    table_count_metrics = {
        class_name: {
            "raw": subset_metrics(
                [row for row in scored if row["table_count_class"] == class_name],
                "qwen_raw_top100",
                (10, 20, 50, 100),
            ),
            "reranked": subset_metrics(
                [row for row in scored if row["table_count_class"] == class_name],
                "reranked_top20",
                (1, 3, 5, 10, 20),
            ),
        }
        for class_name in ("single-table", "multi-table")
    }
    difficulty_metrics = {
        "available_questions": 0,
        "note": (
            "No authoritative Easy/Medium/Intermediate/Hard labels are available; none invented."
        ),
        "easy": None,
        "medium": None,
        "intermediate": None,
        "hard": None,
    }
    raw10 = raw_metrics["recall_at_10"]
    rerank10 = reranked_metrics["recall_at_10"]
    complete10 = reranked_metrics["complete_coverage_at_10"]
    regression = raw10 - rerank10
    if rerank10 >= 0.82 and complete10 >= 0.75 and metadata_lost_groups == 0:
        gate = "STRONG PASS"
    elif rerank10 >= 0.78 and rerank10 > raw10 and metadata_lost_groups <= 1 and regression <= 0.01:
        gate = "PASS"
    elif rerank10 >= 0.70 and regression <= 0.01 and metadata_lost_groups <= 1:
        gate = "WEAK"
    else:
        gate = "FAIL"

    embedding_manifest = json.loads(
        (args.bundle_root / "embeddings/embedding_manifest.json").read_text(encoding="utf-8")
    )
    index_manifest = json.loads(
        (args.bundle_root / "index/index_manifest.json").read_text(encoding="utf-8")
    )
    reranker_manifest = json.loads(
        (args.bundle_root / "reranker/reranker_manifest.json").read_text(encoding="utf-8")
    )
    index_files = [
        *args.bundle_root.joinpath("embeddings").glob("*"),
        *args.bundle_root.joinpath("index").glob("*"),
    ]
    index_bytes = sum(path.stat().st_size for path in index_files if path.is_file())
    resources = {
        "embedding_index_bytes": index_bytes,
        "checkpoint_bytes": sum(
            path.stat().st_size
            for path in args.bundle_root.joinpath("embedding_checkpoints").glob("*")
            if path.is_file()
        ),
        "embedding_build_wall_seconds": embedding_manifest["wall_seconds_this_run"],
        "peak_embedding_gpu_memory_bytes": embedding_manifest["peak_gpu_memory_bytes"],
        "average_query_retrieval_seconds": index_manifest["search_wall_seconds"] / len(evaluable),
        "average_reranker_seconds": reranker_manifest["wall_seconds_this_run"] / len(evaluable),
        "peak_reranker_gpu_memory_bytes": reranker_manifest["peak_gpu_memory_bytes"],
        "total_colab_wall_seconds_this_run": colab_manifest["total_wall_seconds_this_process"],
        "gpu": colab_manifest["gpu"],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "retrieval_eval_records.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in scored), encoding="utf-8"
    )
    write_json(args.output_dir / "qwen_raw_metrics.json", raw_metrics)
    write_json(args.output_dir / "reranked_metrics.json", reranked_metrics)
    write_json(args.output_dir / "retrieval_metrics_by_difficulty.json", difficulty_metrics)
    write_json(args.output_dir / "retrieval_metrics_by_table_count.json", table_count_metrics)
    write_json(
        args.output_dir / "retrieval_failure_decomposition.json",
        {
            name: {"count": len(qids), "qids": sorted(qids)}
            for name, qids in sorted(failures.items())
        },
    )
    with (args.output_dir / "retrieval_failure_qids.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["category", "qid"])
        for category, qids in sorted(failures.items()):
            writer.writerows((category, qid) for qid in sorted(qids))
    write_json(
        args.output_dir / "metadata_filter_report.json",
        {
            "hard_filter": "explicit ticker(s) only",
            "gold_table_groups_lost": metadata_lost_groups,
            "affected_qids": sorted(metadata_loss_qids),
            "mapping_error_qids": sorted(mapping_error_qids),
            "survivor_counts_by_qid": {
                str(row["qid"]): next(
                    item["metadata_corpus_after"]
                    for item in read_jsonl(args.bundle_root / "retrieval/qwen4b_top100.jsonl")
                    if int(item["qid"]) == int(row["qid"])
                )
                for row in scored
            },
        },
    )
    write_json(args.output_dir / "resource_report.json", resources)
    report = {
        "authoritative_qids": 124,
        "retrieval_evaluable": len(evaluable),
        "required_gold_table_groups": raw_metrics["required_gold_table_groups"],
        "raw": raw_metrics,
        "reranked": reranked_metrics,
        "metadata_filter_loss": metadata_lost_groups,
        "tests_passed": args.tests_passed,
        "ruff": "PASS" if args.ruff_pass else "NOT_RECORDED",
        "gate": gate,
        "step2_cell_grounding_allowed": gate in {"STRONG PASS", "PASS"},
        "model_budget": model_budget,
    }
    write_json(args.output_dir / "step1_summary.json", report)
    hash_targets = [
        path
        for path in args.output_dir.iterdir()
        if path.is_file() and path.name != "retrieval_hash_manifest.json"
    ]
    write_json(
        args.output_dir / "retrieval_hash_manifest.json",
        {
            "algorithm": "SHA256",
            "files": {path.name: sha256(path) for path in sorted(hash_targets)},
        },
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
