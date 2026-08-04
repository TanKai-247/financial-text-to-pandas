"""Evaluate Document Retrieval against Gold Document Dev Set (Strict vs Permissive Metrics)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def recall_at_k(gold_documents: set[str], predicted_documents: list[str], k: int) -> float:
    return float(bool(gold_documents & set(predicted_documents[:k])))


def reciprocal_rank_at_k(gold_documents: set[str], predicted_documents: list[str], k: int = 5) -> float:
    for rank, document_id in enumerate(predicted_documents[:k], start=1):
        if document_id in gold_documents:
            return 1.0 / rank
    return 0.0


def top1_accuracy(gold_documents: set[str], predicted_documents: list[str]) -> float:
    if not predicted_documents:
        return 0.0
    return float(predicted_documents[0] in gold_documents)


def extract_permissive_gold(annotation: dict[str, Any]) -> set[str]:
    primary = annotation.get("primary_gold_document_id")
    gold_set = {primary} if primary else set()
    raw_alternatives = annotation.get("alternative_gold_documents") or annotation.get(
        "alternative_gold_document_ids", []
    )
    for alt in raw_alternatives:
        if isinstance(alt, str):
            gold_set.add(alt)
        elif isinstance(alt, dict):
            # Only count as Permissive Gold if verified or explicitly included
            if alt.get("evidence_verified", True):
                gold_set.add(alt.get("document_id", ""))
    gold_set.discard("")
    return gold_set


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Evaluate Document Retrieval against Dev Set.")
    parser.add_argument(
        "--annotations-path",
        type=Path,
        default=Path("data/dev/dev_40_annotations.jsonl"),
        help="Path to dev annotations jsonl",
    )
    parser.add_argument(
        "--predictions-path",
        type=Path,
        required=True,
        help="Path to retrieval predictions jsonl (must contain question_id and retrieved_document_ids)",
    )
    parser.add_argument(
        "--output-path",
        type=Path,
        default=Path("artifacts/dev_retrieval/baseline_report.json"),
        help="Path to write JSON evaluation report",
    )
    parser.add_argument("--run-name", type=str, default="a1_a2_a3_baseline", help="Run name identifier")
    args = parser.parse_args()

    annotations_path: Path = args.annotations_path
    predictions_path: Path = args.predictions_path
    output_path: Path = args.output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with annotations_path.open("r", encoding="utf-8") as f:
        annotations = [json.loads(line) for line in f if line.strip()]

    with predictions_path.open("r", encoding="utf-8") as f:
        predictions = {json.loads(line)["question_id"]: json.loads(line) for line in f if line.strip()}

    num_questions = len(annotations)
    num_high_confidence = 0
    num_approved = 0

    strict_top1_sum = 0.0
    strict_r1_sum = 0.0
    strict_r5_sum = 0.0
    strict_r10_sum = 0.0
    strict_mrr5_sum = 0.0
    strict_mrr10_sum = 0.0

    perm_top1_sum = 0.0
    perm_r1_sum = 0.0
    perm_r5_sum = 0.0
    perm_r10_sum = 0.0
    perm_mrr5_sum = 0.0
    perm_mrr10_sum = 0.0

    for ann in annotations:
        qid = ann["question_id"]
        conf = ann.get("confidence", "high")
        status = ann.get("review_status", "draft")
        if conf == "high":
            num_high_confidence += 1
        if status == "approved":
            num_approved += 1

        raw_preds = predictions.get(qid, {}).get("retrieved_document_ids") or predictions.get(qid, {}).get(
            "baseline_top_documents", []
        )
        pred_docs = []
        for item in raw_preds:
            if isinstance(item, str):
                pred_docs.append(item)
            elif isinstance(item, dict) and "doc_id" in item:
                pred_docs.append(item["doc_id"])

        primary_gold = {ann["primary_gold_document_id"]}
        permissive_gold = extract_permissive_gold(ann)

        # Strict calculation
        strict_top1_sum += top1_accuracy(primary_gold, pred_docs)
        strict_r1_sum += recall_at_k(primary_gold, pred_docs, 1)
        strict_r5_sum += recall_at_k(primary_gold, pred_docs, 5)
        strict_r10_sum += recall_at_k(primary_gold, pred_docs, 10)
        strict_mrr5_sum += reciprocal_rank_at_k(primary_gold, pred_docs, 5)
        strict_mrr10_sum += reciprocal_rank_at_k(primary_gold, pred_docs, 10)

        # Permissive calculation
        perm_top1_sum += top1_accuracy(permissive_gold, pred_docs)
        perm_r1_sum += recall_at_k(permissive_gold, pred_docs, 1)
        perm_r5_sum += recall_at_k(permissive_gold, pred_docs, 5)
        perm_r10_sum += recall_at_k(permissive_gold, pred_docs, 10)
        perm_mrr5_sum += reciprocal_rank_at_k(permissive_gold, pred_docs, 5)
        perm_mrr10_sum += reciprocal_rank_at_k(permissive_gold, pred_docs, 10)

    n = max(1, num_questions)
    report = {
        "run_name": args.run_name,
        "num_questions": num_questions,
        "num_high_confidence": num_high_confidence,
        "num_approved_reviews": num_approved,
        "strict_metrics": {
            "top1_accuracy": round(strict_top1_sum / n, 4),
            "recall_at_1": round(strict_r1_sum / n, 4),
            "recall_at_5": round(strict_r5_sum / n, 4),
            "recall_at_10": round(strict_r10_sum / n, 4),
            "mrr_at_5": round(strict_mrr5_sum / n, 4),
            "mrr_at_10": round(strict_mrr10_sum / n, 4),
        },
        "permissive_metrics": {
            "top1_accuracy": round(perm_top1_sum / n, 4),
            "recall_at_1": round(perm_r1_sum / n, 4),
            "recall_at_5": round(perm_r5_sum / n, 4),
            "recall_at_10": round(perm_r10_sum / n, 4),
            "mrr_at_5": round(perm_mrr5_sum / n, 4),
            "mrr_at_10": round(perm_mrr10_sum / n, 4),
        },
    }

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Evaluation report written to {output_path}:")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
