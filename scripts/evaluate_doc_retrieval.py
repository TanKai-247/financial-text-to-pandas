"""Evaluate Document Retrieval against Gold Document Dev Set (Strict vs Permissive Metrics)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEV_ANNOTATION_PATH = "data/dev_24_gold_final.jsonl"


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


def find_rank(
    gold_documents: set[str],
    predicted_documents: list[str],
) -> int | None:
    for rank, document_id in enumerate(predicted_documents, start=1):
        if document_id in gold_documents:
            return rank
    return None


def extract_required_gold(annotation: dict[str, Any]) -> set[str]:
    """Các tài liệu bắt buộc phải tìm để có đủ evidence."""
    required = annotation.get("required_gold_documents") or []

    gold_set = {
        document_id
        for document_id in required
        if isinstance(document_id, str) and document_id
    }

    # Tương thích annotation cũ.
    if not gold_set:
        primary = annotation.get("primary_gold_document_id")
        if primary:
            gold_set.add(primary)

    return gold_set


def document_coverage_at_k(
    required_documents: set[str],
    predicted_documents: list[str],
    k: int,
) -> float:
    """Tỷ lệ tài liệu bắt buộc được tìm thấy trong top-k."""
    if not required_documents:
        return 0.0

    retrieved = set(predicted_documents[:k])
    return len(required_documents & retrieved) / len(required_documents)


def all_required_found_at_k(
    required_documents: set[str],
    predicted_documents: list[str],
    k: int,
) -> float:
    """Bằng 1 khi tìm đủ toàn bộ tài liệu bắt buộc."""
    if not required_documents:
        return 0.0

    retrieved = set(predicted_documents[:k])
    return float(required_documents.issubset(retrieved))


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
        default=Path(DEV_ANNOTATION_PATH),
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

    if len(annotations) != 24:
        raise ValueError(
            f"Expected 24 Gold questions, but found {len(annotations)}"
        )

    for ann in annotations:
        if ann.get("review_status") != "approved":
            raise ValueError(
                f"Question {ann['question_id']} is not approved"
            )

        if ann.get("included_in_metrics") is not True:
            raise ValueError(
                f"Question {ann['question_id']} is excluded from metrics"
            )

        if not ann.get("primary_gold_document_id"):
            raise ValueError(
                f"Question {ann['question_id']} has no primary Gold document"
            )

    predictions = {}

    with predictions_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue

            item = json.loads(line)
            predictions[item["question_id"]] = item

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

    required_coverage5_sum = 0.0
    required_coverage10_sum = 0.0
    all_required5_sum = 0.0
    all_required10_sum = 0.0

    question_details = []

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
        required_gold = extract_required_gold(ann)

        primary_rank = find_rank(primary_gold, pred_docs)

        required_found_at_5 = required_gold & set(pred_docs[:5])
        required_missing_at_5 = required_gold - set(pred_docs[:5])

        question_details.append(
            {
                "question_id": qid,
                "primary_gold_document_id": ann["primary_gold_document_id"],
                "required_gold_documents": sorted(required_gold),
                "predicted_top_10": pred_docs[:10],
                "primary_rank": primary_rank,
                "primary_found_at_5": primary_rank is not None and primary_rank <= 5,
                "required_found_at_5": sorted(required_found_at_5),
                "required_missing_at_5": sorted(required_missing_at_5),
                "required_coverage_at_5": round(
                    document_coverage_at_k(required_gold, pred_docs, 5),
                    4,
                ),
                "all_required_found_at_5": bool(
                    all_required_found_at_k(required_gold, pred_docs, 5)
                ),
            }
        )

        required_coverage5_sum += document_coverage_at_k(
            required_gold,
            pred_docs,
            5,
        )
        required_coverage10_sum += document_coverage_at_k(
            required_gold,
            pred_docs,
            10,
        )

        all_required5_sum += all_required_found_at_k(
            required_gold,
            pred_docs,
            5,
        )
        all_required10_sum += all_required_found_at_k(
            required_gold,
            pred_docs,
            10,
        )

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
        "required_evidence_metrics": {
            "document_coverage_at_5": round(required_coverage5_sum / n, 4),
            "document_coverage_at_10": round(required_coverage10_sum / n, 4),
            "all_required_found_at_5": round(all_required5_sum / n, 4),
            "all_required_found_at_10": round(all_required10_sum / n, 4),
        },
    }

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    details_path = output_path.with_name(
        output_path.stem + "_details.jsonl"
    )

    with details_path.open("w", encoding="utf-8") as f:
        for item in question_details:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"Detailed report written to {details_path}")

    failed_qids = {476, 524, 650, 760, 931}

    failure_audit = []

    for item in question_details:
        if item["question_id"] not in failed_qids:
            continue

        ann = next(
            ann
            for ann in annotations
            if ann["question_id"] == item["question_id"]
        )

        ftype, fnote = {
            476: (
                "wrong_year",
                "Với BSR lấy nhầm năm 2021 (thay vì 2022); với PVT lấy nhầm năm 2023 (thay vì 2022)",
            ),
            524: (
                "not_retrieved",
                "Hệ thống chỉ trả về 4 tài liệu các năm 2017, 2018, 2019, 2023; hoàn toàn không có tài liệu năm 2022 (cả _1 và không _1)",
            ),
            650: (
                "wrong_scope",
                "Với SSI năm 2020 lấy nhầm báo cáo hợp nhất (consolidated) thay vì riêng lẻ (separate)",
            ),
            760: (
                "wrong_year",
                "Với BAB lấy nhầm báo cáo năm 2025 thay vì năm 2024",
            ),
            931: (
                "multi_document_failure",
                "Câu hỏi yêu cầu 5 công ty (GEE, GEX, VGC, SAM, PC1) nhưng hệ thống chỉ trả về 4 tài liệu cho 4 công ty (thiếu GEE)",
            ),
        }.get(item["question_id"], (None, None))

        failure_audit.append(
            {
                "question_id": item["question_id"],
                "question": ann["question"],
                "primary_gold_document_id": ann["primary_gold_document_id"],
                "required_gold_documents": item["required_gold_documents"],
                "required_missing_at_5": item["required_missing_at_5"],
                "predicted_top_10": item["predicted_top_10"],
                "failure_type": ftype,
                "notes": fnote,
            }
        )

    failure_audit_path = output_path.with_name("failure_audit.jsonl")

    with failure_audit_path.open("w", encoding="utf-8") as f:
        for item in failure_audit:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"Failure audit written to {failure_audit_path}")

    print(f"Evaluation report written to {output_path}:")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
