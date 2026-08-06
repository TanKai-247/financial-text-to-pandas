"""Checkpointed batch answering and competition submission construction."""

from __future__ import annotations

import json
import math
import re
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from finpandas.codegen import compile_plan
from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import ProgramPlan, flatten_plan_inputs
from finpandas.domain.questions import Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import CellReference
from finpandas.domain.table_identity import TableIdentity
from finpandas.ingestion import ViFinQADataset
from finpandas.normalization import parse_vietnamese_number
from finpandas.pipeline.planned import CorpusAnswerEngine, PreparedEvidence
from finpandas.planning import build_calculation_plan
from finpandas.submission import (
    SubmissionRecord,
    build_submission_archive,
    execute_pandas_query,
    export_table_evidence,
)


class RejectionCode(StrEnum):
    """Stable failure categories used to direct later baseline improvements."""

    NONE = "none"
    UNRESOLVED_EVIDENCE = "unresolved_evidence"
    LOW_LINK_CONFIDENCE = "low_link_confidence"
    UNSUPPORTED_PLAN = "unsupported_plan"
    EXECUTION_ERROR = "execution_error"
    EMPTY_RETRIEVAL = "empty_retrieval"
    INTERNAL_ERROR = "internal_error"


class AnswerStatus(StrEnum):
    PLANNED = "planned"
    RELAXED = "relaxed"
    PROXY_LOOKUP = "proxy_lookup"
    CONSTANT_FALLBACK = "constant_fallback"


EVIDENCE_ORDINAL_PATTERN = re.compile(r"_table_(\d+)\.csv$")


@dataclass(frozen=True, slots=True)
class BatchBuildResult:
    archive_path: Path
    build_root: Path
    summary_path: Path
    total: int
    status_counts: dict[str, int]
    rejection_counts: dict[str, int]
    elapsed_seconds: float
    processing_seconds: float
    generated_records: int
    resumed_records: int


def _atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f"{path.suffix}.tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2),
        encoding="utf-8",
    )
    temporary.replace(path)


def _classify(error: Exception) -> RejectionCode:
    message = str(error).casefold()
    if "unresolved evidence" in message:
        return RejectionCode.UNRESOLVED_EVIDENCE
    if "below confidence" in message:
        return RejectionCode.LOW_LINK_CONFIDENCE
    if isinstance(error, InvalidProgramPlanError):
        return RejectionCode.UNSUPPORTED_PLAN
    if isinstance(error, (ArithmeticError, ValueError, TypeError)):
        return RejectionCode.EXECUTION_ERROR
    return RejectionCode.INTERNAL_ERROR


def _intent_trace(prepared: PreparedEvidence) -> dict[str, Any]:
    intent = prepared.intent
    return {
        "tickers": intent.tickers,
        "periods": intent.periods,
        "metrics": intent.metrics,
        "operation": intent.operation.value,
        "scope": intent.scope.value,
        "output_unit": intent.output_unit,
    }


def _coverage_trace(prepared: PreparedEvidence) -> list[dict[str, Any]]:
    linked_by_slot = {item.slot.slot_id: item for item in prepared.links.slots}
    result = []
    for item in prepared.coverage.slots:
        linked = linked_by_slot[item.slot.slot_id]
        best = linked.candidates[0] if linked.candidates else None
        result.append(
            {
                "slot_id": item.slot.slot_id,
                "report_ids": list(item.report_ids),
                "table_ids": [candidate.table_id for candidate in item.table_candidates],
                "best_link": (
                    {
                        "table_id": best.reference.table_id,
                        "row_index": best.reference.row_index,
                        "column_index": best.reference.column_index,
                        "row_label": best.reference.row_label,
                        "column_label": best.reference.column_label,
                        "raw_value": str(best.reference.raw_value),
                        "unit": best.reference.unit,
                        "score": best.score,
                    }
                    if best
                    else None
                ),
            }
        )
    return result


def _first_numeric_reference(table: ExtractedTable) -> CellReference | None:
    frame = table.dataframe
    for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
        for column_index, raw_value in enumerate(row):
            numeric = parse_vietnamese_number(raw_value)
            if numeric is None:
                continue
            return CellReference(
                table_id=table.table_id,
                row_label=str(row[0]) or f"row_{row_index}",
                column_label=str(frame.columns[column_index]),
                raw_value=raw_value,
                normalized_value=numeric,
                row_index=row_index,
                column_index=column_index,
                unit=table.unit,
                metadata={"report_id": table.report_id},
            )
    return None


def _best_proxy_reference(prepared: PreparedEvidence) -> CellReference | None:
    links = [candidate for item in prepared.links.slots for candidate in item.candidates]
    if links:
        return max(links, key=lambda item: item.score).reference
    for candidate in prepared.coverage.table_candidates:
        reference = _first_numeric_reference(prepared.tables[candidate.table_id])
        if reference is not None:
            return reference
    return None


def _compile_proxy(
    prepared: PreparedEvidence, reference: CellReference
) -> tuple[float, str, dict[str, str]]:
    bindings = {reference.table_id: "df1"}
    requested_unit = prepared.intent.output_unit if reference.unit else None
    plan = ProgramPlan(
        operation=OperationType.LOOKUP,
        inputs={"value": reference},
        output_unit=requested_unit,
        metadata={"fallback": "proxy_lookup"},
    )
    program = compile_plan(plan, bindings)
    frames = {"df1": prepared.tables[reference.table_id].dataframe}
    answer = execute_pandas_query(program.code, frames)
    return answer, program.code, bindings


def _record(
    question: Question,
    answer: float,
    pandas_query: str,
    bindings: dict[str, str],
    tables: dict[str, ExtractedTable],
    build_root: Path,
) -> SubmissionRecord:
    ordered = sorted(bindings.items(), key=lambda item: int(item[1][2:]))
    evidence = tuple(
        export_table_evidence(
            tables[table_id],
            output_root=build_root,
            question_id=question.id,
            variable=variable,
        )
        for table_id, variable in ordered
    )
    relevant_tables = tuple(
        tables[table_id].identity.dashboard_reference for table_id, _ in ordered
    )
    relevant_docs = tuple(dict.fromkeys(tables[table_id].report_id for table_id, _ in ordered))
    return SubmissionRecord(
        id=question.id,
        question=question.text,
        answer=answer,
        relevant_docs=relevant_docs,
        relevant_tables=relevant_tables,
        evidence=evidence,
        pandas_query=pandas_query,
    )


def _load_checkpoint(path: Path, question: Question, build_root: Path) -> SubmissionRecord | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            return None
        references = payload.get("relevant_tables")
        evidence = payload.get("evidence")
        if isinstance(references, list) and isinstance(evidence, list):
            migrated_refs = []
            migrated_evidence = []
            for reference, item in zip(references, evidence, strict=True):
                identity = TableIdentity.parse(str(reference))
                report_id = identity.report_id
                old_csv_path = str(item.get("csv_path", "")) if isinstance(item, dict) else ""
                match = EVIDENCE_ORDINAL_PATTERN.search(old_csv_path)
                if match is None:
                    return None
                ordinal = int(match.group(1))
                new_csv_path = f"data/{report_id}_table_{ordinal}.csv"
                # Physically copy old CSV to new path if needed.
                new_abs = build_root / Path(*new_csv_path.split("/"))
                old_abs = build_root / Path(*old_csv_path.split("/"))
                if not new_abs.is_file() and old_abs.is_file():
                    new_abs.parent.mkdir(parents=True, exist_ok=True)
                    new_abs.write_bytes(old_abs.read_bytes())
                migrated_refs.append(TableIdentity(report_id, ordinal).dashboard_reference)
                variable = item.get("variable", "df1") if isinstance(item, dict) else "df1"
                migrated_evidence.append({"variable": variable, "csv_path": new_csv_path})
            payload["relevant_tables"] = migrated_refs
            payload["evidence"] = migrated_evidence
        record = SubmissionRecord.from_dict(payload)
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return None
    if record.id != question.id or record.question != question.text:
        return None
    if not all(
        (build_root / Path(*item.csv_path.split("/"))).is_file() for item in record.evidence
    ):
        return None
    return record


def build_batch_submission(
    dataset: ViFinQADataset,
    corpus_database: Path | str,
    index_database: Path | str,
    *,
    build_root: Path | str,
    archive_path: Path | str,
    minimum_link_score: float = 0.55,
    resume: bool = True,
    progress: Callable[[int, int, int, AnswerStatus], None] | None = None,
) -> BatchBuildResult:
    """Answer every question, checkpoint each record, and build a deterministic ZIP."""
    started = time.perf_counter()
    root = Path(build_root)
    records_root = root / "records"
    traces_root = root / "traces"
    records_root.mkdir(parents=True, exist_ok=True)
    traces_root.mkdir(parents=True, exist_ok=True)
    questions = dataset.load_questions()
    engine = CorpusAnswerEngine(dataset, corpus_database, index_database)
    records: list[SubmissionRecord] = []
    statuses: Counter[str] = Counter()
    rejections: Counter[str] = Counter()
    processing_seconds = 0.0
    generated_records = 0
    resumed_records = 0

    for position, question in enumerate(questions, start=1):
        record_path = records_root / f"q{question.id:04d}.json"
        trace_path = traces_root / f"q{question.id:04d}.json"
        cached = _load_checkpoint(record_path, question, root) if resume else None
        if cached is not None:
            records.append(cached)
            try:
                cached_trace = json.loads(trace_path.read_text(encoding="utf-8"))
                status = AnswerStatus(cached_trace["status"])
                rejection = RejectionCode(cached_trace["rejection_code"])
                processing_seconds += float(cached_trace.get("latency_ms", 0.0)) / 1000.0
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
                status = AnswerStatus.PLANNED
                rejection = RejectionCode.NONE
            resumed_records += 1
            statuses[status.value] += 1
            rejections[rejection.value] += 1
            if progress:
                progress(position, len(questions), question.id, status)
            continue

        question_started = time.perf_counter()
        status = AnswerStatus.PLANNED
        rejection = RejectionCode.NONE
        failure_message: str | None = None
        prepared: PreparedEvidence | None = None
        try:
            prepared = engine.prepare(question)
            calculation = build_calculation_plan(
                question, prepared.intent, prepared.links, minimum_link_score=0.0
            )
            plan_inputs = flatten_plan_inputs(calculation.plan)
            bindings = {
                table_id: f"df{index}"
                for index, table_id in enumerate(
                    dict.fromkeys(
                        reference.table_id for reference in plan_inputs.values()
                    ),
                    1,
                )
            }
            program = compile_plan(calculation.plan, bindings)
            frames = {
                variable: prepared.tables[table_id].dataframe
                for table_id, variable in bindings.items()
            }
            answer = execute_pandas_query(program.code, frames)
            if calculation.minimum_confidence < minimum_link_score:
                status = AnswerStatus.RELAXED
                rejection = RejectionCode.LOW_LINK_CONFIDENCE
            record = _record(question, answer, program.code, bindings, prepared.tables, root)
            selected_inputs = {
                name: {
                    "table_id": reference.table_id,
                    "row_index": reference.row_index,
                    "column_index": reference.column_index,
                    "row_label": reference.row_label,
                    "column_label": reference.column_label,
                    "raw_value": str(reference.raw_value),
                    "unit": reference.unit,
                }
                for name, reference in plan_inputs.items()
            }
            confidence: float | None = calculation.minimum_confidence
        except Exception as error:
            failure_message = f"{type(error).__name__}: {error}"
            rejection = _classify(error)
            if prepared is None:
                raise RuntimeError(
                    f"Question {question.id} failed before evidence retrieval: {failure_message}"
                ) from error
            reference = _best_proxy_reference(prepared)
            if reference is None:
                rejection = RejectionCode.EMPTY_RETRIEVAL
                raise RuntimeError(f"Question {question.id} has no numeric evidence") from error
            try:
                answer, code, bindings = _compile_proxy(prepared, reference)
                status = AnswerStatus.PROXY_LOOKUP
            except Exception:
                bindings = {reference.table_id: "df1"}
                answer = float(reference.normalized_value or 0.0)
                if not math.isfinite(answer):
                    answer = 0.0
                code = f"result = float({answer!r})"
                status = AnswerStatus.CONSTANT_FALLBACK
            record = _record(question, answer, code, bindings, prepared.tables, root)
            selected_inputs = {
                "proxy": {
                    "table_id": reference.table_id,
                    "row_index": reference.row_index,
                    "column_index": reference.column_index,
                    "row_label": reference.row_label,
                    "column_label": reference.column_label,
                    "raw_value": str(reference.raw_value),
                    "unit": reference.unit,
                }
            }
            confidence = reference.confidence

        latency_ms = round((time.perf_counter() - question_started) * 1000, 3)
        trace = {
            "question_id": question.id,
            "question": question.text,
            "status": status.value,
            "rejection_code": rejection.value,
            "failure_message": failure_message,
            "latency_ms": latency_ms,
            "intent": _intent_trace(prepared),
            "coverage": _coverage_trace(prepared),
            "selected_inputs": selected_inputs,
            "minimum_confidence": confidence,
            "answer": record.answer,
            "pandas_query": record.pandas_query,
        }
        _atomic_json(record_path, record.to_dict())
        _atomic_json(trace_path, trace)
        processing_seconds += latency_ms / 1000.0
        generated_records += 1
        records.append(record)
        statuses[status.value] += 1
        rejections[rejection.value] += 1
        if progress:
            progress(position, len(questions), question.id, status)

    archive = build_submission_archive(
        records,
        evidence_root=root,
        output_path=archive_path,
        expected_questions=questions,
    )
    elapsed = time.perf_counter() - started
    summary = {
        "archive_path": str(archive),
        "total": len(records),
        "status_counts": dict(sorted(statuses.items())),
        "rejection_counts": dict(sorted(rejections.items())),
        "elapsed_seconds": round(elapsed, 3),
        "processing_seconds": round(processing_seconds, 3),
        "generated_records": generated_records,
        "resumed_records": resumed_records,
        "minimum_link_score": minimum_link_score,
    }
    summary_path = root / "summary.json"
    _atomic_json(summary_path, summary)
    return BatchBuildResult(
        archive,
        root,
        summary_path,
        len(records),
        dict(statuses),
        dict(rejections),
        elapsed,
        processing_seconds,
        generated_records,
        resumed_records,
    )
