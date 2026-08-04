"""Select representative 40 questions for Dev Set Gold Document (Step 4, Phase 1)."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from finpandas.domain.enums import OperationType
from finpandas.domain.questions import Question
from finpandas.query_understanding.rules import parse_query_intent


def categorize_question(question: Question) -> str:
    """Categorize a question into one of 6 dev set buckets."""
    text_lower = question.text.lower()
    intent = parse_query_intent(question.text, {})
    operation = intent.operation

    if "của các công ty" in text_lower or "giữa hai công ty" in text_lower or "so sánh" in text_lower:
        return "multi_company"

    if "năm 20" in text_lower and ("và năm 20" in text_lower or "từ năm 20" in text_lower or "giai đoạn" in text_lower):
        return "multi_year"

    if operation in (OperationType.MAXIMUM, OperationType.MINIMUM, OperationType.RANKING):
        return "aggregation"

    if operation in (
        OperationType.RATIO,
        OperationType.ROE,
        OperationType.ROA,
        OperationType.DEBT_TO_EQUITY,
        OperationType.PROFIT_MARGIN,
    ) or any(k in text_lower for k in ("roe", "roa", "tỷ lệ", "tỉ lệ", "trên")):
        return "ratio"

    if operation in (OperationType.DIFFERENCE, OperationType.GROWTH_RATE) or any(
        k in text_lower for k in ("chênh lệch", "tăng trưởng", "tăng bao nhiêu", "giảm bao nhiêu", "hơn kém")
    ):
        return "diff_growth"

    return "lookup"


TARGET_DISTRIBUTION = {
    "lookup": 12,
    "diff_growth": 8,
    "ratio": 8,
    "multi_year": 5,
    "multi_company": 3,
    "aggregation": 4,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Select 40 representative questions for Step 4 dev set.")
    parser.add_argument(
        "--questions-path",
        type=Path,
        default=Path("data/vifinqa/questions/questions.jsonl"),
        help="Path to VifinQA questions.jsonl",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/dev"),
        help="Output directory for dev set files",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic sampling")
    args = parser.parse_args()

    random.seed(args.seed)

    questions_path: Path = args.questions_path
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    buckets: dict[str, list[Question]] = {k: [] for k in TARGET_DISTRIBUTION}

    with questions_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            question = Question(id=int(data["id"]), text=data["question"])
            category = categorize_question(question)
            if category in buckets:
                buckets[category].append(question)
            else:
                buckets["lookup"].append(question)

    selected_questions: list[Question] = []
    for category, target_count in TARGET_DISTRIBUTION.items():
        pool = buckets.get(category, [])
        if len(pool) >= target_count:
            selected = random.sample(pool, target_count)
        else:
            selected = pool
            # fill deficit from lookup pool
            deficit = target_count - len(selected)
            if deficit > 0 and len(buckets["lookup"]) >= deficit:
                extra = random.sample(buckets["lookup"], deficit)
                selected.extend(extra)
                for q in extra:
                    buckets["lookup"].remove(q)
        selected_questions.extend(selected)

    selected_questions.sort(key=lambda q: q.id)

    ids_path = output_dir / "dev_40_ids.txt"
    jsonl_path = output_dir / "dev_40_questions.jsonl"

    with ids_path.open("w", encoding="utf-8") as f:
        for q in selected_questions:
            f.write(f"{q.id}\n")

    with jsonl_path.open("w", encoding="utf-8") as f:
        for q in selected_questions:
            row = {
                "question_id": q.id,
                "question": q.text,
                "predicted_operation": parse_query_intent(q.text, {}).operation.value,
                "ticker_hint": "",
                "year_hints": [],
                "scope_hint": "",
                "baseline_planned": True,
                "baseline_answer": None,
                "baseline_top_documents": [],
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Successfully selected {len(selected_questions)} questions:")
    for cat, count in TARGET_DISTRIBUTION.items():
        actual = sum(1 for q in selected_questions if categorize_question(q) == cat)
        print(f"  - {cat}: {actual} / {count}")
    print(f"Wrote question IDs to {ids_path}")
    print(f"Wrote questions JSONL to {jsonl_path}")


if __name__ == "__main__":
    main()
