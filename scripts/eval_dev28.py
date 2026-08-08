"""Evaluate the locked Gold-40 development split without reading holdout rows."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from finpandas.evaluation.answer_accuracy import ANSWER_ABS_TOLERANCE, answers_match
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.planned import CorpusAnswerEngine

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EVIDENCE_PATH = Path(
    "data/evaluation/gold40/evidence/gold40_evidence_pack.jsonl"
)
OUTPUT_DIR = Path(
    "data/evaluation/gold40/experiments/schema_role_selection_patch"
)
EXPECTED_DEVELOPMENT_SIZE = 28

# Locked result before Patch 4, evaluated with official abs_tol=0.01 semantics.
PRE_PATCH4_CORRECT_QIDS = {
    155,
    215,
    222,
    232,
    244,
    340,
    638,
    755,
    763,
    812,
    838,
    866,
    874,
    878,
    888,
}
PATCH4_TARGET_QIDS = {670, 674, 695, 705, 711, 887}
PATCH5_TARGET_QIDS = {429, 509, 523, 761, 882}
PATCH6_TARGET_QIDS = {761}
PATCH7_TARGET_QIDS = {882}
BASELINE_CORRECT_QIDS = {
    "pre_patch4": PRE_PATCH4_CORRECT_QIDS,
    "patch4": PRE_PATCH4_CORRECT_QIDS | {670, 674, 711},
    "patch5": PRE_PATCH4_CORRECT_QIDS | {509, 523, 670, 674, 711},
    "patch6": PRE_PATCH4_CORRECT_QIDS | {509, 523, 670, 674, 711, 761},
}
EXPERIMENT_TARGET_QIDS = {
    "patch4": PATCH4_TARGET_QIDS,
    "patch5": PATCH5_TARGET_QIDS,
    "patch6": PATCH6_TARGET_QIDS,
    "patch7": PATCH7_TARGET_QIDS,
}


def load_development_records() -> list[dict[str, Any]]:
    """Load and validate only the locked development records."""
    records = [
        json.loads(line)
        for line in EVIDENCE_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    development = [record for record in records if record.get("split") == "development"]
    qids = [int(record["question_id"]) for record in development]
    if len(development) != EXPECTED_DEVELOPMENT_SIZE:
        raise RuntimeError(
            f"Expected {EXPECTED_DEVELOPMENT_SIZE} development rows, got {len(development)}"
        )
    if len(qids) != len(set(qids)):
        raise RuntimeError("Development split contains duplicate question IDs")
    if any(record.get("split") != "development" for record in development):
        raise RuntimeError("Holdout leakage detected")
    return development


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment", default="patch4")
    parser.add_argument(
        "--baseline",
        choices=tuple(BASELINE_CORRECT_QIDS),
        default="pre_patch4",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    baseline_qids = BASELINE_CORRECT_QIDS[args.baseline]
    records = load_development_records()
    dataset = ViFinQADataset("data/vifinqa")
    questions = {question.id: question for question in dataset.load_questions()}
    engine = CorpusAnswerEngine(
        dataset,
        "data/processed/vifinqa_corpus/corpus.sqlite",
        "data/indexes/vifinqa_bm25/index.sqlite",
    )

    results: list[dict[str, Any]] = []
    for record in records:
        qid = int(record["question_id"])
        gold = record["annotation"]["gold_answer"]
        prediction: object = None
        error: str | None = None
        try:
            prediction = engine.answer(
                questions[qid], minimum_link_score=0.0
            ).answer
        except Exception as exc:  # Keep a complete artifact on failures.
            error = f"{type(exc).__name__}: {exc}"

        correct = answers_match(gold, prediction)
        try:
            absolute_error = abs(float(prediction) - float(gold))  # type: ignore[arg-type]
        except (TypeError, ValueError):
            absolute_error = None
        results.append(
            {
                "question_id": qid,
                "prediction": prediction,
                "gold_answer": gold,
                "absolute_error": absolute_error,
                "correct": correct,
                "error": error,
            }
        )
        print(f"Q{qid}: pred={prediction!r} gold={gold!r} correct={correct}")

    correct_qids = {
        result["question_id"] for result in results if result["correct"]
    }
    newly_correct = sorted(correct_qids - baseline_qids)
    regressed = sorted(baseline_qids - correct_qids)
    still_wrong = sorted(
        result["question_id"] for result in results if not result["correct"]
    )

    report_lines = [
        "Gold-40 Development evaluation",
        f"Metric: math.isclose(rel_tol=0.0, abs_tol={ANSWER_ABS_TOLERANCE})",
        f"Score: {len(correct_qids)}/{len(records)}",
        f"Baseline: {args.baseline}",
        f"Baseline score: {len(baseline_qids)}/{len(records)}",
        f"Newly correct: {newly_correct}",
        f"Regressed: {regressed}",
        f"Still wrong: {still_wrong}",
        "",
        f"{args.experiment} targets:",
    ]
    by_qid = {result["question_id"]: result for result in results}
    target_qids = EXPERIMENT_TARGET_QIDS.get(
        args.experiment,
        PATCH4_TARGET_QIDS,
    )
    for qid in sorted(target_qids):
        result = by_qid[qid]
        report_lines.append(
            f"Q{qid}: pred={result['prediction']!r}, "
            f"gold={result['gold_answer']!r}, "
            f"abs_error={result['absolute_error']!r}, "
            f"correct={result['correct']}"
        )
    report = "\n".join(report_lines) + "\n"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / f"{args.experiment}_eval_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (OUTPUT_DIR / f"{args.experiment}_eval_report.txt").write_text(
        report,
        encoding="utf-8",
    )
    print("\n" + report)


if __name__ == "__main__":
    main()
