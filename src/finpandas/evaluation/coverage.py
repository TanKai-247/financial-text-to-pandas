"""Evaluation for coverage-aware retrieval and direct calculation planning."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from finpandas.domain.exceptions import FinPandasError
from finpandas.domain.questions import Question
from finpandas.evaluation.retrieval import AnnotationSet
from finpandas.planning import build_calculation_plan
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import CoverageAwareEvidencePlanner
from finpandas.schema_linking import link_coverage_slots
from finpandas.storage import CorpusStore

COVERAGE_EVALUATION_SCHEMA_VERSION = "1.0"


@dataclass(frozen=True, slots=True)
class CoverageEvaluationResult:
    schema_version: str
    evaluated_questions: int
    report_recall: float
    table_recall: float
    row_recall: float
    complete_report_questions: int
    complete_table_questions: int
    complete_row_questions: int
    plannable_questions: int
    mean_latency_ms: float
    failures: tuple[dict[str, object], ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _recall(retrieved: set[Any], relevant: set[Any]) -> float:
    return len(retrieved & relevant) / len(relevant) if relevant else 1.0


def evaluate_coverage_planner(
    annotation_set: AnnotationSet,
    questions: list[Question],
    companies: dict[str, str],
    planner: CoverageAwareEvidencePlanner,
    corpus: CorpusStore,
    *,
    minimum_link_score: float = 0.55,
) -> CoverageEvaluationResult:
    """Measure full evidence coverage and whether a compiler-ready plan can be built."""
    annotated = [item for item in annotation_set.annotations if item.status == "annotated"]
    if not annotated:
        raise ValueError("The development set has no annotated questions to evaluate.")
    question_by_id = {question.id: question for question in questions}
    report_recalls: list[float] = []
    table_recalls: list[float] = []
    row_recalls: list[float] = []
    complete_reports = complete_tables = complete_rows = plannable = 0
    latencies: list[float] = []
    failures: list[dict[str, object]] = []
    for annotation in annotated:
        question = question_by_id[annotation.question_id]
        intent = parse_query_intent(question, companies)
        started = time.perf_counter()
        coverage = planner.search(question, intent)
        tables = {
            candidate.table_id: corpus.load_extracted_table(candidate.table_id)
            for candidate in coverage.table_candidates
        }
        links = link_coverage_slots(question, intent, coverage, tables)
        latencies.append((time.perf_counter() - started) * 1_000)

        retrieved_reports = set(coverage.report_ids)
        retrieved_tables = {candidate.table_id for candidate in coverage.table_candidates}
        retrieved_rows = {
            (candidate.reference.table_id, candidate.reference.row_index)
            for slot in links.slots
            for candidate in slot.candidates
            if candidate.reference.row_index is not None
        }
        relevant_reports = set(annotation.relevant_report_ids)
        relevant_tables = set(annotation.relevant_table_ids)
        relevant_rows = {(row.table_id, row.row_index) for row in annotation.relevant_rows}
        report_score = _recall(retrieved_reports, relevant_reports)
        table_score = _recall(retrieved_tables, relevant_tables)
        row_score = _recall(retrieved_rows, relevant_rows)
        report_recalls.append(report_score)
        table_recalls.append(table_score)
        row_recalls.append(row_score)
        complete_reports += report_score == 1.0
        complete_tables += table_score == 1.0
        complete_rows += row_score == 1.0
        planning_error: str | None = None
        try:
            build_calculation_plan(question, intent, links, minimum_link_score=minimum_link_score)
            plannable += 1
        except (FinPandasError, ValueError) as error:
            planning_error = str(error)
        if table_score < 1.0 or row_score < 1.0 or planning_error:
            failures.append(
                {
                    "question_id": annotation.question_id,
                    "missing_reports": sorted(relevant_reports - retrieved_reports),
                    "missing_tables": sorted(relevant_tables - retrieved_tables),
                    "missing_rows": sorted(relevant_rows - retrieved_rows),
                    "planning_error": planning_error,
                }
            )
    count = len(annotated)
    return CoverageEvaluationResult(
        schema_version=COVERAGE_EVALUATION_SCHEMA_VERSION,
        evaluated_questions=count,
        report_recall=sum(report_recalls) / count,
        table_recall=sum(table_recalls) / count,
        row_recall=sum(row_recalls) / count,
        complete_report_questions=complete_reports,
        complete_table_questions=complete_tables,
        complete_row_questions=complete_rows,
        plannable_questions=plannable,
        mean_latency_ms=sum(latencies) / count,
        failures=tuple(failures),
    )


def write_coverage_evaluation(result: CoverageEvaluationResult, output_path: Path | str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path.resolve()
