"""Deterministic profiling for a ViFinQA question collection."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import Question
from finpandas.query_understanding import parse_query_intent

PROFILE_SCHEMA_VERSION = "1.0"
UNSPECIFIED = "unspecified"


@dataclass(frozen=True, slots=True)
class ProfiledQuestion:
    """Routing-relevant attributes extracted from one question."""

    id: int
    text: str
    tickers: tuple[str, ...]
    periods: tuple[str, ...]
    operation: str
    scope: str
    output_unit: str | None
    metric_terms: tuple[str, ...]
    flags: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class QuestionProfile:
    """Serializable corpus-level summary plus per-question analysis."""

    schema_version: str
    question_count: int
    summary: dict[str, dict[str, int]]
    questions: tuple[ProfiledQuestion, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _cardinality_label(size: int) -> str:
    if size == 0:
        return "none"
    if size == 1:
        return "single"
    return "multiple"


def _flags(
    tickers: tuple[str, ...],
    periods: tuple[str, ...],
    operation: OperationType,
    scope: ReportScope,
) -> tuple[str, ...]:
    flags: list[str] = []
    if not tickers:
        flags.append("missing_ticker")
    elif len(tickers) > 1:
        flags.append("multi_company")
    if not periods:
        flags.append("missing_period")
    elif len(periods) > 1:
        flags.append("multi_period")
    if scope == ReportScope.UNKNOWN:
        flags.append("scope_unspecified")
    if operation in {
        OperationType.ROA,
        OperationType.ROE,
        OperationType.DEBT_TO_EQUITY,
        OperationType.PROFIT_MARGIN,
    }:
        flags.append("formula_definition_required")
    if operation in {OperationType.MINIMUM, OperationType.MAXIMUM, OperationType.RANKING}:
        flags.append("selection_required")
    return tuple(flags)


def profile_questions(questions: list[Question], companies: dict[str, str]) -> QuestionProfile:
    """Profile questions without reading or parsing financial reports."""
    ids = [question.id for question in questions]
    duplicate_ids = sorted(identifier for identifier, count in Counter(ids).items() if count > 1)
    if duplicate_ids:
        raise ValueError(f"Duplicate question IDs: {duplicate_ids}")

    profiled: list[ProfiledQuestion] = []
    counters: dict[str, Counter[str]] = {
        "company_cardinality": Counter(),
        "flags": Counter(),
        "operations": Counter(),
        "period_cardinality": Counter(),
        "scopes": Counter(),
        "tickers": Counter(),
        "units": Counter(),
        "years": Counter(),
    }
    for question in sorted(questions, key=lambda item: item.id):
        intent = parse_query_intent(question, companies)
        tickers = tuple(sorted(set(intent.tickers)))
        periods = tuple(sorted(set(intent.periods), key=int))
        flags = _flags(tickers, periods, intent.operation, intent.scope)
        item = ProfiledQuestion(
            id=question.id,
            text=question.text,
            tickers=tickers,
            periods=periods,
            operation=intent.operation.value,
            scope=intent.scope.value,
            output_unit=intent.output_unit,
            metric_terms=tuple(intent.metrics),
            flags=flags,
        )
        profiled.append(item)
        counters["company_cardinality"][_cardinality_label(len(tickers))] += 1
        counters["period_cardinality"][_cardinality_label(len(periods))] += 1
        counters["operations"][item.operation] += 1
        counters["scopes"][item.scope] += 1
        counters["units"][item.output_unit or UNSPECIFIED] += 1
        counters["tickers"].update(tickers)
        counters["years"].update(periods)
        counters["flags"].update(flags)

    summary = {name: dict(sorted(counter.items())) for name, counter in sorted(counters.items())}
    return QuestionProfile(
        schema_version=PROFILE_SCHEMA_VERSION,
        question_count=len(profiled),
        summary=summary,
        questions=tuple(profiled),
    )


def write_question_profile(profile: QuestionProfile, output_path: Path | str) -> Path:
    """Write a stable UTF-8 JSON artifact and return its resolved path."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(profile.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path.resolve()
