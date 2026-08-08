"""Evaluate the locked Gold-40 holdout exactly once on a frozen commit."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from finpandas.evaluation.answer_accuracy import ANSWER_ABS_TOLERANCE, answers_match
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.planned import CorpusAnswerEngine

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EVIDENCE_PATH = Path("data/evaluation/gold40/evidence/gold40_evidence_pack.jsonl")
OUTPUT_DIR = Path("data/evaluation/gold40/experiments/frozen_patch7")
ATTEMPT_PATH = OUTPUT_DIR / "holdout12_once_attempt.json"
RESULTS_PATH = OUTPUT_DIR / "holdout12_once_results.json"
REPORT_PATH = OUTPUT_DIR / "holdout12_once_report.txt"
EXPECTED_DEVELOPMENT_SIZE = 28
EXPECTED_HOLDOUT_SIZE = 12
FROZEN_PATHS = (
    "src/finpandas",
    "tests",
    "scripts/eval_dev28.py",
    "scripts/eval_holdout12_once.py",
    "data/evaluation/gold40/evidence/gold40_evidence_pack.jsonl",
)


def _git(*arguments: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *arguments],
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _frozen_commit() -> str:
    commit = _git("rev-parse", "HEAD").stdout.strip()
    for path in FROZEN_PATHS:
        result = _git("diff", "--quiet", "HEAD", "--", path, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Frozen path differs from commit {commit}: {path}")
    return commit


def _load_locked_records() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records = [
        json.loads(line)
        for line in EVIDENCE_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    development = [row for row in records if row.get("split") == "development"]
    holdout = [row for row in records if row.get("split") == "holdout"]
    if len(development) != EXPECTED_DEVELOPMENT_SIZE:
        raise RuntimeError(f"Expected 28 development rows, got {len(development)}")
    if len(holdout) != EXPECTED_HOLDOUT_SIZE:
        raise RuntimeError(f"Expected 12 holdout rows, got {len(holdout)}")
    development_qids = {int(row["question_id"]) for row in development}
    holdout_qids = {int(row["question_id"]) for row in holdout}
    if len(development_qids) != len(development):
        raise RuntimeError("Development split contains duplicate question IDs")
    if len(holdout_qids) != len(holdout):
        raise RuntimeError("Holdout split contains duplicate question IDs")
    if development_qids & holdout_qids:
        raise RuntimeError("Development and holdout question IDs overlap")
    return development, holdout


def main() -> None:
    if ATTEMPT_PATH.exists() or RESULTS_PATH.exists() or REPORT_PATH.exists():
        raise RuntimeError("Holdout-12 has already been attempted; refusing to rerun.")

    commit = _frozen_commit()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    started_at = datetime.now(UTC).isoformat()
    ATTEMPT_PATH.write_text(
        json.dumps(
            {"status": "running", "commit": commit, "started_at": started_at},
            indent=2,
        ),
        encoding="utf-8",
    )

    development, holdout = _load_locked_records()
    split_digest = hashlib.sha256(
        ",".join(str(int(row["question_id"])) for row in holdout).encode()
    ).hexdigest()
    dataset = ViFinQADataset("data/vifinqa")
    questions = {question.id: question for question in dataset.load_questions()}
    engine = CorpusAnswerEngine(
        dataset,
        "data/processed/vifinqa_corpus/corpus.sqlite",
        "data/indexes/vifinqa_bm25/index.sqlite",
    )

    results: list[dict[str, Any]] = []
    buckets: dict[str, list[bool]] = defaultdict(list)
    for record in holdout:
        qid = int(record["question_id"])
        gold = record["annotation"]["gold_answer"]
        prediction: object = None
        error: str | None = None
        try:
            prediction = engine.answer(questions[qid], minimum_link_score=0.0).answer
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        correct = answers_match(gold, prediction)
        bucket = str(record.get("bucket") or "unknown")
        buckets[bucket].append(correct)
        results.append(
            {
                "question_id": qid,
                "bucket": bucket,
                "prediction": prediction,
                "gold_answer": gold,
                "correct": correct,
                "error": error,
            }
        )
        print(f"Q{qid}: pred={prediction!r} gold={gold!r} correct={correct}")

    correct_qids = sorted(row["question_id"] for row in results if row["correct"])
    wrong_qids = sorted(row["question_id"] for row in results if not row["correct"])
    bucket_summary = {
        bucket: {
            "correct": sum(values),
            "total": len(values),
            "accuracy_percent": 100.0 * sum(values) / len(values),
        }
        for bucket, values in sorted(buckets.items())
    }
    accuracy = 100.0 * len(correct_qids) / len(results)
    payload = {
        "frozen_commit": commit,
        "production_code_changed_after_freeze": False,
        "holdout_evaluation_count": 1,
        "metric": {
            "name": "math.isclose",
            "rel_tol": 0.0,
            "abs_tol": ANSWER_ABS_TOLERANCE,
        },
        "development_size": len(development),
        "holdout_size": len(holdout),
        "holdout_qid_digest": split_digest,
        "correct": len(correct_qids),
        "accuracy_percent": accuracy,
        "correct_qids": correct_qids,
        "wrong_qids": wrong_qids,
        "bucket_summary": bucket_summary,
        "results": results,
    }
    RESULTS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    report_lines = [
        "Gold-40 Holdout-12 one-time evaluation",
        f"Frozen commit: {commit}",
        f"Metric: math.isclose(rel_tol=0.0, abs_tol={ANSWER_ABS_TOLERANCE})",
        f"Holdout correct: {len(correct_qids)}/12",
        f"Holdout accuracy: {accuracy:.2f}%",
        f"Correct Holdout QIDs: {correct_qids}",
        f"Wrong Holdout QIDs: {wrong_qids}",
        "Bucket breakdown:",
    ]
    for bucket, summary in bucket_summary.items():
        report_lines.append(
            f"- {bucket}: {summary['correct']}/{summary['total']} "
            f"({summary['accuracy_percent']:.2f}%)"
        )
    REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    ATTEMPT_PATH.write_text(
        json.dumps(
            {
                "status": "complete",
                "commit": commit,
                "started_at": started_at,
                "completed_at": datetime.now(UTC).isoformat(),
                "results_path": str(RESULTS_PATH),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("\n" + "\n".join(report_lines))


if __name__ == "__main__":
    main()
