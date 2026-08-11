"""Run the final production-style Typed Planner/Compiler v2.1 gate on Dev-v2."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from finpandas.codegen import compile_plan  # noqa: E402
from finpandas.codegen.typed_compiler import compile_typed_ir  # noqa: E402
from finpandas.domain.planning import flatten_plan_inputs  # noqa: E402
from finpandas.evaluation.answer_accuracy import answers_match  # noqa: E402
from finpandas.ingestion import ViFinQADataset  # noqa: E402
from finpandas.pipeline.batch import (  # noqa: E402
    AnswerStatus,
    RejectionCode,
    _best_proxy_reference,
    _classify,
    _compile_proxy,
)
from finpandas.pipeline.planned import CorpusAnswerEngine  # noqa: E402
from finpandas.planning.typed_planner import build_typed_calculation_ir  # noqa: E402
from finpandas.submission import execute_pandas_query  # noqa: E402

FROZEN_COMMIT = "c5c1d3c077ae196da082a48ae16dd166fa8e0991"
EXPECTED_GOLD_HASH = "c5a163ec73eec73ef301dc84ee29dea94c68c120950d797ce87a69cd1d864076"
EXPECTED_BLIND_HASH = "95b374b3a1cb01b91652a7877d79995e6f943e6a309ca9bac382bfc3ea034428"
EXCLUDED_UNRESOLVED = {397, 419, 428, 558}
EXPECTED_REVIEWED = 44
EXPECTED_CHAMPION = 17
EXPECTED_CHAMPION_EXECUTION_ERRORS = 1


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: Any) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None) -> None:
    fieldnames = fields or (list(rows[0]) if rows else [])
    with path.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def ir_trace(ir: Any) -> dict[str, Any] | None:
    if ir is None:
        return None
    return {
        "operation": ir.operation.value,
        "output_dimension": ir.output_dimension.value,
        "output_unit": ir.output_unit,
        "confidence": ir.confidence,
        "period_semantics": {
            "kind": ir.period_semantics.kind.value,
            "year": ir.period_semantics.year,
            "years": list(ir.period_semantics.years),
            "selected_by": ir.period_semantics.selected_by,
        },
        "operands": [
            {
                "key": operand.key,
                "role": operand.role.value,
                "metric": operand.metric,
                "ticker": operand.ticker,
                "period_kind": operand.period.kind.value,
                "period": operand.period.year,
                "scope": operand.scope,
                "unit": operand.unit,
                "dimension": operand.dimension.value,
                "confidence": operand.confidence,
                "table_id": operand.reference.table_id,
                "row_index": operand.reference.row_index,
                "column_index": operand.reference.column_index,
                "row_label": operand.reference.row_label,
            }
            for operand in ir.operands
        ],
        "dependencies": [
            {
                "step_id": step.step_id,
                "operation": step.operation.value,
                "input_roles": [role.value for role in step.input_roles],
                "output_role": step.output_role.value,
                "depends_on": list(step.depends_on),
            }
            for step in ir.dependencies
        ],
        "parameters": ir.parameters,
    }


def execute_program(program: Any, inputs: dict[str, Any], prepared: Any) -> float:
    table_ids = dict.fromkeys(reference.table_id for reference in inputs.values())
    bindings = {table_id: f"df{index}" for index, table_id in enumerate(table_ids, 1)}
    frames = {
        variable: prepared.tables[table_id].dataframe for table_id, variable in bindings.items()
    }
    compiled = program(bindings)
    answer = float(execute_pandas_query(compiled.code, frames))
    if not math.isfinite(answer):
        raise RuntimeError("non-finite answer")
    return answer, compiled.code


def predict_one(engine: CorpusAnswerEngine, question: Any) -> dict[str, Any]:
    started = time.perf_counter()
    prepared = None
    decision = None
    query = ""
    answer = 0.0
    error = None
    typed_error = None
    typed_activated = False
    fallback_used = False
    primary_execution = False
    try:
        prepared = engine.prepare(question)
        decision = build_typed_calculation_ir(question, prepared.intent, prepared.links)
        if decision.activated and decision.ir is not None:
            try:
                inputs = {operand.key: operand.reference for operand in decision.ir.operands}
                answer, query = execute_program(
                    lambda bindings: compile_typed_ir(decision.ir, bindings),
                    inputs,
                    prepared,
                )
                confidence = decision.ir.confidence
                typed_activated = True
            except Exception as exc:
                typed_error = f"{type(exc).__name__}: {exc}"
                fallback_used = True
        else:
            fallback_used = True

        if not typed_activated:
            if decision.champion_plan is None:
                raise RuntimeError("Champion planner did not produce a fallback plan")
            calculation = decision.champion_plan
            inputs = flatten_plan_inputs(calculation.plan)
            answer, query = execute_program(
                lambda bindings: compile_plan(calculation.plan, bindings),
                inputs,
                prepared,
            )
            confidence = calculation.minimum_confidence

        status = AnswerStatus.RELAXED if confidence < 0.55 else AnswerStatus.PLANNED
        rejection = (
            RejectionCode.LOW_LINK_CONFIDENCE
            if status == AnswerStatus.RELAXED
            else RejectionCode.NONE
        )
        primary_execution = True
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        rejection = _classify(exc)
        if prepared is None:
            status = AnswerStatus.CONSTANT_FALLBACK
        else:
            reference = _best_proxy_reference(prepared)
            if reference is None:
                status = AnswerStatus.CONSTANT_FALLBACK
                rejection = RejectionCode.EMPTY_RETRIEVAL
            else:
                try:
                    answer, query, _bindings = _compile_proxy(prepared, reference)
                    answer = float(answer)
                    status = AnswerStatus.PROXY_LOOKUP
                except Exception:
                    answer = float(reference.normalized_value or 0.0)
                    answer = answer if math.isfinite(answer) else 0.0
                    status = AnswerStatus.CONSTANT_FALLBACK

    return {
        "qid": int(question.id),
        "question": question.text,
        "parsed_operation": prepared.intent.operation.value if prepared else "unknown",
        "typed_ir": ir_trace(decision.ir) if decision else None,
        "validator_valid": decision.validation.valid if decision else False,
        "validator_errors": list(decision.validation.errors) if decision else [],
        "typed_planner_activated": typed_activated,
        "champion_fallback": fallback_used,
        "decision_reason": decision.reason if decision else "prepare_failed",
        "typed_compile_error": typed_error,
        "pandas_query": query,
        "answer": answer,
        "primary_execution_success": primary_execution,
        "status": status.value,
        "rejection_code": rejection.value,
        "error": error,
        "latency_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def numeric_changed(left: Any, right: Any) -> bool:
    try:
        return abs(float(left) - float(right)) > 0.01
    except (TypeError, ValueError):
        return left != right


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=ROOT / "data/vifinqa")
    parser.add_argument(
        "--corpus-database",
        type=Path,
        default=ROOT / "data/processed/vifinqa_corpus/corpus.sqlite",
    )
    parser.add_argument(
        "--index-database",
        type=Path,
        default=ROOT / "data/indexes/vifinqa_bm25/index.sqlite",
    )
    parser.add_argument(
        "--split", type=Path, default=ROOT / "data/evaluation/eval_v2/reranker_dev_v2.csv"
    )
    parser.add_argument(
        "--gold",
        type=Path,
        default=ROOT / "data/evaluation/eval_v2/annotation/reranker_dev_v2_gold.jsonl",
    )
    parser.add_argument(
        "--blind-v2", type=Path, default=ROOT / "data/evaluation/eval_v2/blind_v2.csv"
    )
    parser.add_argument(
        "--champion",
        type=Path,
        default=(
            ROOT / "data/evaluation/eval_v2/experiments/dense_candidate_shadow/"
            "champion_dev_v2_baseline.json"
        ),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/evaluation/eval_v2/experiments/planner_compiler_v2_1",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.output_dir.exists():
        raise RuntimeError(f"Refusing to overwrite evaluation output: {args.output_dir}")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if head != FROZEN_COMMIT:
        raise RuntimeError(f"Champion HEAD mismatch: {head}")
    schema_diff = subprocess.check_output(
        ["git", "diff", "--name-only", "--", "src/finpandas/schema_linking"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    if schema_diff:
        raise RuntimeError(f"Champion schema linker is not restored: {schema_diff}")
    if sha256(args.gold) != EXPECTED_GOLD_HASH:
        raise RuntimeError("Dev-v2 Gold hash mismatch")
    if sha256(args.blind_v2) != EXPECTED_BLIND_HASH:
        raise RuntimeError("Blind-v2 hash mismatch")

    with args.split.open(encoding="utf-8-sig", newline="") as handle:
        split_rows = list(csv.DictReader(handle))
    qids = [int(row["qid"]) for row in split_rows if int(row["qid"]) not in EXCLUDED_UNRESOLVED]
    if len(qids) != EXPECTED_REVIEWED or len(set(qids)) != EXPECTED_REVIEWED:
        raise RuntimeError(f"Expected 44 reviewed split QIDs, found {len(qids)}")

    dataset = ViFinQADataset(args.data_root)
    questions = {question.id: question for question in dataset.load_questions()}
    engine = CorpusAnswerEngine(dataset, args.corpus_database, args.index_database)
    predictions = []
    for position, qid in enumerate(qids, 1):
        prediction = predict_one(engine, questions[qid])
        predictions.append(prediction)
        print(
            f"[{position}/44] Q{qid} status={prediction['status']} "
            f"typed={prediction['typed_planner_activated']} "
            f"fallback={prediction['champion_fallback']}",
            flush=True,
        )

    args.output_dir.mkdir(parents=True)
    write_jsonl(args.output_dir / "planner_v2_1_predictions_unscored.jsonl", predictions)

    # Gold is loaded only after every inference result has been frozen above.
    gold_rows = [
        json.loads(line)
        for line in args.gold.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    unresolved = {int(row["qid"]) for row in gold_rows if row["annotation_status"] == "unresolved"}
    reviewed = {int(row["qid"]): row for row in gold_rows if row["annotation_status"] == "reviewed"}
    if unresolved != EXCLUDED_UNRESOLVED or set(reviewed) != set(qids):
        raise RuntimeError("Frozen Gold annotation membership mismatch")
    champion = json.loads(args.champion.read_text(encoding="utf-8"))
    if champion["answer_correct"] != EXPECTED_CHAMPION:
        raise RuntimeError("Frozen Champion score mismatch")
    champion_rows = {int(row["qid"]): row for row in champion["results"]}

    per_question: list[dict[str, Any]] = []
    by_operation: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "questions": 0,
            "champion_correct": 0,
            "challenger_correct": 0,
            "gains": 0,
            "regressions": 0,
        }
    )
    rejections: Counter[str] = Counter()
    for prediction in predictions:
        qid = prediction["qid"]
        gold = reviewed[qid]
        old = champion_rows[qid]
        old_correct = bool(old["correct"])
        new_correct = answers_match(gold["gold_answer_normalized"], prediction["answer"])
        gained = not old_correct and new_correct
        regressed = old_correct and not new_correct
        family = str(gold["gold_operation_family"])
        bucket = by_operation[family]
        bucket["questions"] += 1
        bucket["champion_correct"] += int(old_correct)
        bucket["challenger_correct"] += int(new_correct)
        bucket["gains"] += int(gained)
        bucket["regressions"] += int(regressed)
        rejections[prediction["rejection_code"]] += 1
        per_question.append(
            {
                "qid": qid,
                "operation_family": family,
                "parsed_operation": prediction["parsed_operation"],
                "typed_ir_operation": (prediction["typed_ir"] or {}).get("operation"),
                "validator_valid": prediction["validator_valid"],
                "validator_errors": json.dumps(prediction["validator_errors"]),
                "typed_planner_activated": prediction["typed_planner_activated"],
                "champion_fallback": prediction["champion_fallback"],
                "decision_reason": prediction["decision_reason"],
                "champion_answer": old["prediction"],
                "challenger_answer": prediction["answer"],
                "champion_correct": old_correct,
                "challenger_correct": new_correct,
                "gained": gained,
                "regressed": regressed,
                "final_answer_changed": numeric_changed(old["prediction"], prediction["answer"]),
                "status": prediction["status"],
                "rejection_code": prediction["rejection_code"],
                "error": prediction["error"],
                "typed_compile_error": prediction["typed_compile_error"],
                "compiled_pandas_query": prediction["pandas_query"],
            }
        )

    fallback_categories = (
        "unsupported_operation",
        "incomplete_semantics",
        "missing_operands",
        "validator_rejected",
        "low_confidence",
    )
    fallback_reasons: Counter[str] = Counter()
    for row in per_question:
        if row["typed_planner_activated"]:
            continue
        reason = str(row["decision_reason"])
        if row["typed_compile_error"]:
            reason = "validator_rejected"
        if reason not in fallback_categories:
            reason = "unsupported_operation"
        fallback_reasons[reason] += 1
    correct_count = sum(row["challenger_correct"] for row in per_question)
    gains = sum(row["gained"] for row in per_question)
    regressions = sum(row["regressed"] for row in per_question)
    net_gain = gains - regressions
    execution_errors = rejections[RejectionCode.EXECUTION_ERROR.value]
    conditions = {
        "accuracy_at_least_22": correct_count >= 22,
        "net_gain_at_least_5": net_gain >= 5,
        "regressions_at_most_1": regressions <= 1,
        "execution_errors_not_increased": execution_errors <= EXPECTED_CHAMPION_EXECUTION_ERRORS,
    }
    if all(conditions.values()) and correct_count >= 24:
        gate = "PASS STRONG"
    elif all(conditions.values()):
        gate = "PASS"
    else:
        gate = "FAIL"

    operation_rows = [
        {
            "operation_family": family,
            **values,
            "champion_accuracy": values["champion_correct"] / values["questions"],
            "challenger_accuracy": values["challenger_correct"] / values["questions"],
            "net_gain": values["gains"] - values["regressions"],
        }
        for family, values in sorted(by_operation.items())
    ]
    regressions_rows = [row for row in per_question if row["regressed"]]
    ir_rows = [
        {
            "qid": prediction["qid"],
            "parsed_operation": prediction["parsed_operation"],
            "typed_ir": prediction["typed_ir"],
            "validator": {
                "valid": prediction["validator_valid"],
                "errors": prediction["validator_errors"],
            },
            "activated": prediction["typed_planner_activated"],
            "fallback": prediction["champion_fallback"],
            "decision_reason": prediction["decision_reason"],
        }
        for prediction in predictions
    ]
    summary = {
        "title": "PLANNER / COMPILER V2.1 REPORT",
        "frozen_champion_commit": FROZEN_COMMIT,
        "dev_v2_questions": EXPECTED_REVIEWED,
        "champion_correct": EXPECTED_CHAMPION,
        "champion_accuracy": EXPECTED_CHAMPION / EXPECTED_REVIEWED,
        "planner_v2_correct": 19,
        "planner_v2_1_correct": correct_count,
        "planner_v2_accuracy": 19 / EXPECTED_REVIEWED,
        "planner_v2_1_accuracy": correct_count / EXPECTED_REVIEWED,
        "gains": gains,
        "gained_qids": [row["qid"] for row in per_question if row["gained"]],
        "regressions": regressions,
        "regressed_qids": [row["qid"] for row in regressions_rows],
        "net_gain": net_gain,
        "champion_execution_errors": EXPECTED_CHAMPION_EXECUTION_ERRORS,
        "challenger_execution_errors": execution_errors,
        "typed_planner_activated": sum(row["typed_planner_activated"] for row in per_question),
        "champion_fallback": sum(row["champion_fallback"] for row in per_question),
        "fallback_reasons": {
            reason: fallback_reasons[reason] for reason in fallback_categories
        },
        "final_answers_changed": sum(row["final_answer_changed"] for row in per_question),
        "financial_formula_correct": by_operation["financial_formula"]["challenger_correct"],
        "compound_correct": by_operation["compound/multi-step"]["challenger_correct"],
        "max_min_correct": by_operation["maximum/minimum"]["challenger_correct"],
        "gate_conditions": conditions,
        "gate": gate,
        "retrieval_changed": False,
        "schema_linker_changed": False,
        "blind_v2_evaluated": False,
        "full_1012_run": False,
        "gold_loaded_only_after_predictions_frozen": True,
    }
    write_json(args.output_dir / "planner_v2_1_summary.json", summary)
    write_csv(args.output_dir / "planner_v2_1_per_question.csv", per_question)
    write_csv(args.output_dir / "planner_v2_1_operation_breakdown.csv", operation_rows)
    write_csv(
        args.output_dir / "planner_v2_1_regressions.csv",
        regressions_rows,
        fields=list(per_question[0]),
    )
    write_jsonl(args.output_dir / "planner_v2_1_ir_dump.jsonl", ir_rows)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()

