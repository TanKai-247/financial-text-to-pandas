"""Validate Dev Set annotations according to upgraded Step 4 schema (Strict vs Permissive, Review Governance)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEV_ANNOTATION_PATH = "data/dev_24_gold_final.jsonl"

ALLOWED_CONFIDENCE = {"high", "medium", "low"}
ALLOWED_REVIEW_STATUS = {"draft", "pending_human_review", "approved", "rejected", "needs_revision"}
ALLOWED_ALTERNATIVE_REASONS = {
    "same_year_duplicate",
    "next_year_opening_balance",
    "next_year_comparative_period",
    "annual_report_duplicate",
    "restated_comparative",
    "same_value_different_report",
    "unverified_candidate",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{line_number}") from exc

    return rows


def validate_annotations(
    annotations: list[dict[str, Any]],
    valid_document_ids: set[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    seen_ids: set[int | str] = set()

    for annotation in annotations:
        question_id = annotation.get("question_id")

        if question_id in seen_ids:
            errors.append(f"Duplicate question_id: {question_id}")
        seen_ids.add(question_id)

        confidence = annotation.get("confidence")
        if confidence not in ALLOWED_CONFIDENCE:
            errors.append(f"{question_id}: invalid confidence={confidence}")

        review_status = annotation.get("review_status", "draft")
        if review_status not in ALLOWED_REVIEW_STATUS:
            errors.append(f"{question_id}: invalid review_status={review_status}")

        primary = annotation.get("primary_gold_document_id")
        if not primary:
            errors.append(f"{question_id}: missing primary_gold_document_id")
        elif valid_document_ids is not None and primary not in valid_document_ids:
            errors.append(f"{question_id}: unknown primary document {primary}")

        raw_alternatives = annotation.get("alternative_gold_documents") or annotation.get(
            "alternative_gold_document_ids", []
        )
        alt_ids: list[str] = []
        for alt in raw_alternatives:
            if isinstance(alt, str):
                alt_id = alt
            elif isinstance(alt, dict):
                alt_id = alt.get("document_id", "")
                reason = alt.get("reason", "")
                if reason and reason not in ALLOWED_ALTERNATIVE_REASONS:
                    errors.append(f"{question_id}: invalid alternative reason '{reason}' for {alt_id}")
            else:
                errors.append(f"{question_id}: invalid alternative format {alt}")
                continue

            if alt_id == primary:
                errors.append(f"{question_id}: primary {primary} duplicated in alternatives")
            if valid_document_ids is not None and alt_id not in valid_document_ids:
                errors.append(f"{question_id}: unknown alternative {alt_id}")
            alt_ids.append(alt_id)

        if confidence == "high" and review_status == "approved":
            if not str(annotation.get("evidence_summary", "")).strip() and not annotation.get(
                "primary_evidence_locator"
            ):
                errors.append(f"{question_id}: approved high-confidence requires evidence locator or summary")

    return errors


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Validate Dev Set Gold Document annotations.")
    parser.add_argument(
        "--annotations-path",
        type=Path,
        default=Path(DEV_ANNOTATION_PATH),
        help="Path to dev annotations jsonl",
    )
    parser.add_argument(
        "--questions-path",
        type=Path,
        default=Path("data/dev/dev_40_questions.jsonl"),
        help="Path to dev questions jsonl to verify ID matching",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Allow partial annotation files without failing on missing IDs",
    )
    args = parser.parse_args()

    annotations_path: Path = args.annotations_path
    questions_path: Path = args.questions_path

    if not annotations_path.exists():
        print(f"Error: {annotations_path} does not exist yet.", file=sys.stderr)
        sys.exit(1)

    annotations = load_jsonl(annotations_path)
    print(f"Loaded {len(annotations)} annotations from {annotations_path}")

    expected_ids = set()
    if questions_path.exists():
        questions = load_jsonl(questions_path)
        expected_ids = {q["question_id"] for q in questions}

    errors = validate_annotations(annotations)

    if expected_ids and not args.allow_partial:
        annotated_ids = {a.get("question_id") for a in annotations}
        missing = expected_ids - annotated_ids
        if missing:
            errors.append(f"Missing annotations for {len(missing)} question_ids: {sorted(missing)}")

    if errors:
        print(f"Validation FAILED with {len(errors)} errors:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("Validation PASSED successfully! All annotations conform to schema.")


if __name__ == "__main__":
    main()
