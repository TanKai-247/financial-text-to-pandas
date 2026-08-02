"""Versioned development annotations and hierarchical retrieval evaluation."""

from __future__ import annotations

import hashlib
import json
import random
import sqlite3
import time
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from finpandas.benchmark.question_profiler import ProfiledQuestion, profile_questions
from finpandas.domain.questions import Question
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import HierarchicalBM25Retriever

ANNOTATION_SCHEMA_VERSION = "1.0"
EVALUATION_SCHEMA_VERSION = "1.1"
VALID_STATUSES = {"pending", "annotated", "skipped"}


@dataclass(frozen=True, slots=True)
class RelevantRow:
    """One relevant semantic row in a stable corpus table."""

    table_id: str
    row_index: int


@dataclass(frozen=True, slots=True)
class RetrievalAnnotation:
    """Validated relevance judgments for one development question."""

    question_id: int
    question: str
    stratum: str
    status: str
    relevant_report_ids: tuple[str, ...]
    relevant_table_ids: tuple[str, ...]
    relevant_rows: tuple[RelevantRow, ...]
    operation: str
    tickers: tuple[str, ...]
    periods: tuple[str, ...]
    notes: str = ""


@dataclass(frozen=True, slots=True)
class AnnotationSet:
    """A versioned collection of deterministic development judgments."""

    schema_version: str
    seed: int
    requested_sample_size: int
    source_question_digest: str
    annotations: tuple[RetrievalAnnotation, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class StageMetrics:
    """Aggregate ranking metrics for one retrieval stage."""

    evaluated: int
    recall_at_k: dict[int, float]
    mrr: float


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    """Serializable report for one hierarchical retrieval evaluation run."""

    schema_version: str
    annotation_schema_version: str
    evaluated_questions: int
    skipped_questions: int
    pending_questions: int
    report: StageMetrics
    table: StageMetrics
    row: StageMetrics
    latency_ms: dict[str, float]
    failures: tuple[dict[str, Any], ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _question_digest(questions: Iterable[Question]) -> str:
    payload = "\n".join(
        f"{question.id}\t{question.text}" for question in sorted(questions, key=lambda x: x.id)
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _stratum(question: ProfiledQuestion) -> str:
    company_count = (
        "none" if not question.tickers else "multi" if len(question.tickers) > 1 else "one"
    )
    period_count = (
        "none" if not question.periods else "multi" if len(question.periods) > 1 else "one"
    )
    return (
        f"{question.operation}|company:{company_count}|period:{period_count}|scope:{question.scope}"
    )


def create_annotation_set(
    questions: list[Question],
    companies: dict[str, str],
    *,
    sample_size: int = 150,
    seed: int = 17,
) -> AnnotationSet:
    """Create a deterministic round-robin sample across question-profile strata."""
    if sample_size < 1:
        raise ValueError("sample_size must be positive.")
    profile = profile_questions(questions, companies)
    groups: dict[str, list[ProfiledQuestion]] = defaultdict(list)
    for item in profile.questions:
        groups[_stratum(item)].append(item)

    rng = random.Random(seed)
    for items in groups.values():
        rng.shuffle(items)
    strata = sorted(groups)
    rng.shuffle(strata)
    selected: list[tuple[str, ProfiledQuestion]] = []
    while strata and len(selected) < min(sample_size, len(profile.questions)):
        remaining: list[str] = []
        for name in strata:
            if groups[name] and len(selected) < sample_size:
                selected.append((name, groups[name].pop()))
            if groups[name]:
                remaining.append(name)
        strata = remaining

    annotations = tuple(
        RetrievalAnnotation(
            question_id=item.id,
            question=item.text,
            stratum=name,
            status="pending",
            relevant_report_ids=(),
            relevant_table_ids=(),
            relevant_rows=(),
            operation=item.operation,
            tickers=item.tickers,
            periods=item.periods,
        )
        for name, item in sorted(selected, key=lambda pair: pair[1].id)
    )
    return AnnotationSet(
        schema_version=ANNOTATION_SCHEMA_VERSION,
        seed=seed,
        requested_sample_size=sample_size,
        source_question_digest=_question_digest(questions),
        annotations=annotations,
    )


def write_annotation_set(annotation_set: AnnotationSet, output_path: Path | str) -> Path:
    """Write an annotation template as stable, human-editable UTF-8 JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(annotation_set.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path.resolve()


def _string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{field} must be a list of non-empty strings.")
    if len(value) != len(set(value)):
        raise ValueError(f"{field} contains duplicates.")
    return tuple(value)


def load_annotation_set(
    path: Path | str,
    *,
    questions: list[Question] | None = None,
    corpus_database: Path | str | None = None,
) -> AnnotationSet:
    """Load annotations and validate schema, question text, and optional corpus IDs."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if raw.get("schema_version") != ANNOTATION_SCHEMA_VERSION:
        raise ValueError(f"Unsupported annotation schema: {raw.get('schema_version')!r}.")
    raw_annotations = raw.get("annotations")
    if not isinstance(raw_annotations, list):
        raise ValueError("annotations must be a list.")
    question_by_id = {question.id: question for question in questions or []}
    seen_ids: set[int] = set()
    annotations: list[RetrievalAnnotation] = []
    for index, item in enumerate(raw_annotations):
        if not isinstance(item, dict):
            raise ValueError(f"annotations[{index}] must be an object.")
        question_id = int(item["question_id"])
        if question_id in seen_ids:
            raise ValueError(f"Duplicate annotation for question {question_id}.")
        seen_ids.add(question_id)
        status = str(item.get("status", ""))
        if status not in VALID_STATUSES:
            raise ValueError(f"Question {question_id} has invalid status {status!r}.")
        question_text = str(item.get("question", "")).strip()
        if question_id in question_by_id and question_by_id[question_id].text != question_text:
            raise ValueError(f"Question text drift detected for question {question_id}.")
        report_ids = _string_tuple(item.get("relevant_report_ids", []), "relevant_report_ids")
        table_ids = _string_tuple(item.get("relevant_table_ids", []), "relevant_table_ids")
        raw_rows = item.get("relevant_rows", [])
        if not isinstance(raw_rows, list):
            raise ValueError("relevant_rows must be a list.")
        rows = tuple(
            RelevantRow(table_id=str(row["table_id"]), row_index=int(row["row_index"]))
            for row in raw_rows
        )
        if any(row.row_index < 0 for row in rows):
            raise ValueError(f"Question {question_id} contains a negative row index.")
        if len(rows) != len(set(rows)):
            raise ValueError(f"Question {question_id} contains duplicate relevant rows.")
        if status == "annotated" and (not report_ids or not table_ids):
            raise ValueError(
                f"Annotated question {question_id} requires relevant report and table IDs."
            )
        if any(row.table_id not in table_ids for row in rows):
            raise ValueError(f"Question {question_id} has a row outside relevant_table_ids.")
        annotations.append(
            RetrievalAnnotation(
                question_id=question_id,
                question=question_text,
                stratum=str(item.get("stratum", "")),
                status=status,
                relevant_report_ids=report_ids,
                relevant_table_ids=table_ids,
                relevant_rows=rows,
                operation=str(item.get("operation", "unknown")),
                tickers=_string_tuple(item.get("tickers", []), "tickers"),
                periods=_string_tuple(item.get("periods", []), "periods"),
                notes=str(item.get("notes", "")),
            )
        )

    result = AnnotationSet(
        schema_version=str(raw["schema_version"]),
        seed=int(raw["seed"]),
        requested_sample_size=int(raw["requested_sample_size"]),
        source_question_digest=str(raw["source_question_digest"]),
        annotations=tuple(annotations),
    )
    if questions is not None and result.source_question_digest != _question_digest(questions):
        raise ValueError("Annotation source question digest does not match the dataset.")
    if corpus_database is not None:
        _validate_corpus_references(result, Path(corpus_database))
    return result


def _validate_corpus_references(annotation_set: AnnotationSet, database: Path) -> None:
    with sqlite3.connect(database) as connection:
        for annotation in annotation_set.annotations:
            if annotation.status != "annotated":
                continue
            for report_id in annotation.relevant_report_ids:
                if (
                    connection.execute(
                        "SELECT 1 FROM reports WHERE report_id = ?", (report_id,)
                    ).fetchone()
                    is None
                ):
                    raise ValueError(f"Unknown relevant report ID: {report_id}.")
            for table_id in annotation.relevant_table_ids:
                row = connection.execute(
                    "SELECT report_id FROM tables WHERE table_id = ?", (table_id,)
                ).fetchone()
                if row is None:
                    raise ValueError(f"Unknown relevant table ID: {table_id}.")
                if str(row[0]) not in annotation.relevant_report_ids:
                    raise ValueError(f"Table {table_id} is not in a relevant report.")
            for relevant_row in annotation.relevant_rows:
                if (
                    connection.execute(
                        "SELECT 1 FROM cells WHERE table_id = ? AND row_index = ? LIMIT 1",
                        (relevant_row.table_id, relevant_row.row_index),
                    ).fetchone()
                    is None
                ):
                    raise ValueError(
                        f"Unknown row {relevant_row.table_id}[{relevant_row.row_index}]."
                    )


def _reciprocal_rank(ranked: list[Any], relevant: set[Any]) -> float:
    return next((1.0 / rank for rank, item in enumerate(ranked, 1) if item in relevant), 0.0)


def _stage_metrics(
    rankings: list[tuple[list[Any], set[Any]]], cutoffs: tuple[int, ...]
) -> StageMetrics:
    if not rankings:
        return StageMetrics(0, {cutoff: 0.0 for cutoff in cutoffs}, 0.0)
    recall = {
        cutoff: sum(
            len(set(ranked[:cutoff]) & relevant) / len(relevant) for ranked, relevant in rankings
        )
        / len(rankings)
        for cutoff in cutoffs
    }
    mrr = sum(_reciprocal_rank(ranked, relevant) for ranked, relevant in rankings) / len(rankings)
    return StageMetrics(len(rankings), recall, mrr)


def evaluate_hierarchical_retrieval(
    annotation_set: AnnotationSet,
    questions: list[Question],
    companies: dict[str, str],
    retriever: HierarchicalBM25Retriever,
    *,
    report_cutoffs: tuple[int, ...] = (1, 3, 5),
    table_cutoffs: tuple[int, ...] = (1, 5, 10, 20),
    row_cutoffs: tuple[int, ...] = (1, 5, 10, 30),
) -> EvaluationResult:
    """Evaluate report, fused-table, and semantic-row rankings on annotated items."""
    for cutoffs in (report_cutoffs, table_cutoffs, row_cutoffs):
        if not cutoffs or any(value < 1 for value in cutoffs):
            raise ValueError("Metric cutoffs must be non-empty positive integers.")
    question_by_id = {question.id: question for question in questions}
    report_rankings: list[tuple[list[Any], set[Any]]] = []
    table_rankings: list[tuple[list[Any], set[Any]]] = []
    row_rankings: list[tuple[list[Any], set[Any]]] = []
    failures: list[dict[str, Any]] = []
    latencies: list[float] = []
    annotated = [item for item in annotation_set.annotations if item.status == "annotated"]
    if not annotated:
        raise ValueError("The development set has no annotated questions to evaluate.")
    for annotation in annotated:
        question = question_by_id.get(annotation.question_id)
        if question is None:
            raise ValueError(f"Question {annotation.question_id} is absent from the dataset.")
        intent = parse_query_intent(question, companies)
        requested_years = {int(year) for year in intent.periods}
        useful_years = tuple(sorted(requested_years | {year + 1 for year in requested_years}))
        query = intent.metrics[0] if intent.metrics else question.text
        started = time.perf_counter()
        result = retriever.search(
            query,
            tickers=tuple(intent.tickers),
            years=useful_years,
            scope=intent.scope,
            report_top_k=max(report_cutoffs),
            table_top_k=max(table_cutoffs),
            row_top_k=max(row_cutoffs),
            final_top_k=max(table_cutoffs),
        )
        latencies.append((time.perf_counter() - started) * 1_000)
        ranked_reports = list(result.report_ids)
        ranked_tables = [candidate.table_id for candidate in result.table_candidates]
        ranked_rows = [(row.table_id, row.row_index) for row in result.row_candidates]
        report_rankings.append((ranked_reports, set(annotation.relevant_report_ids)))
        table_rankings.append((ranked_tables, set(annotation.relevant_table_ids)))
        if annotation.relevant_rows:
            row_rankings.append(
                (
                    ranked_rows,
                    {(row.table_id, row.row_index) for row in annotation.relevant_rows},
                )
            )
        if not set(ranked_tables) & set(annotation.relevant_table_ids):
            failures.append(
                {
                    "question_id": annotation.question_id,
                    "stratum": annotation.stratum,
                    "relevant_table_ids": list(annotation.relevant_table_ids),
                    "retrieved_table_ids": ranked_tables,
                }
            )

    sorted_latency = sorted(latencies)
    latency = {
        "mean": sum(latencies) / len(latencies) if latencies else 0.0,
        "p50": _percentile(sorted_latency, 0.50),
        "p95": _percentile(sorted_latency, 0.95),
    }
    return EvaluationResult(
        schema_version=EVALUATION_SCHEMA_VERSION,
        annotation_schema_version=annotation_set.schema_version,
        evaluated_questions=len(annotated),
        skipped_questions=sum(item.status == "skipped" for item in annotation_set.annotations),
        pending_questions=sum(item.status == "pending" for item in annotation_set.annotations),
        report=_stage_metrics(report_rankings, report_cutoffs),
        table=_stage_metrics(table_rankings, table_cutoffs),
        row=_stage_metrics(row_rankings, row_cutoffs),
        latency_ms=latency,
        failures=tuple(failures),
    )


def _percentile(sorted_values: list[float], percentile: float) -> float:
    if not sorted_values:
        return 0.0
    index = round((len(sorted_values) - 1) * percentile)
    return sorted_values[index]


def write_evaluation(result: EvaluationResult, output_path: Path | str) -> Path:
    """Write a stable JSON evaluation artifact."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path.resolve()
