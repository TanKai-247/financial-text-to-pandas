"""Prepare top-10 document candidates for dev set questions (Step 4, Phase 2)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from finpandas.domain.questions import Question
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.baseline import retrieve_tables_from_corpus


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Populate baseline_top_documents for dev set questions.")
    parser.add_argument(
        "--questions-path",
        type=Path,
        default=Path("data/dev/dev_40_questions.jsonl"),
        help="Path to dev questions jsonl",
    )
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("data/vifinqa"),
        help="Path to VifinQA dataset root",
    )
    parser.add_argument(
        "--corpus-db",
        type=str,
        default="data/processed/vifinqa_corpus/corpus.sqlite",
        help="Path to corpus sqlite db",
    )
    parser.add_argument(
        "--index-db",
        type=str,
        default="data/indexes/vifinqa_bm25/index.sqlite",
        help="Path to index sqlite db",
    )
    parser.add_argument("--top-k", type=int, default=10, help="Number of top candidates to retrieve")
    args = parser.parse_args()

    questions_path: Path = args.questions_path
    dataset = ViFinQADataset(args.data_root)

    with questions_path.open("r", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    print(f"Retrieving top-{args.top_k} candidates for {len(rows)} questions...")

    updated_rows = []
    for row in rows:
        q = Question(id=int(row["question_id"]), text=row["question"])
        try:
            retrieval = retrieve_tables_from_corpus(
                dataset,
                args.corpus_db,
                args.index_db,
                q,
                top_k=args.top_k,
            )
            candidates = []
            seen_reports = set()
            for cand in retrieval.candidates:
                report_id = cand.report_id
                if report_id not in seen_reports:
                    seen_reports.add(report_id)
                    candidates.append(
                        {
                            "doc_id": report_id,
                            "rank": len(candidates) + 1,
                            "score": round(float(cand.score), 4),
                        }
                    )
                if len(candidates) >= args.top_k:
                    break
            row["baseline_top_documents"] = candidates
            row["ticker_hint"] = ", ".join(retrieval.intent.tickers)
            row["year_hints"] = retrieval.intent.periods
            row["scope_hint"] = retrieval.intent.scope.value
        except Exception as exc:
            print(f"Warning: Failed to retrieve for question {q.id}: {exc}")

        updated_rows.append(row)

    with questions_path.open("w", encoding="utf-8") as f:
        for row in updated_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Successfully updated {len(updated_rows)} questions in {questions_path} with top candidates.")

    # Print first 5 questions for inspection
    print("\n--- FIRST 5 QUESTIONS AND TOP RETRIEVED DOCUMENTS ---")
    for row in updated_rows[:5]:
        print(f"\n[QID {row['question_id']}] ({row['predicted_operation']}) {row['question']}")
        print(f"  Hints: Ticker={row['ticker_hint']} | Years={row['year_hints']} | Scope={row['scope_hint']}")
        print("  Top-3 Baseline Documents:")
        for doc in row["baseline_top_documents"][:3]:
            print(f"    #{doc['rank']} {doc['doc_id']} (score={doc['score']})")


if __name__ == "__main__":
    main()
