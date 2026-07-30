# src/finpandas/domain/questions.py

from dataclasses import dataclass, field
from typing import Any

from finpandas.domain.enums import (
    OperationType,
    ReportScope,
    ReportType,
)


@dataclass(frozen=True, slots=True)
class Question:
    id: int
    text: str

    def __post_init__(self) -> None:
        if self.id < 0:
            raise ValueError("Question.id must be non-negative.")

        if not self.text.strip():
            raise ValueError("Question.text must not be empty.")


@dataclass(slots=True)
class QueryIntent:
    companies: list[str] = field(default_factory=list)
    tickers: list[str] = field(default_factory=list)

    periods: list[str] = field(default_factory=list)
    metrics: list[str] = field(default_factory=list)

    operation: OperationType = OperationType.UNKNOWN
    report_types: list[ReportType] = field(default_factory=list)

    scope: ReportScope = ReportScope.UNKNOWN
    output_unit: str | None = None

    aggregation: str | None = None
    ranking_direction: str | None = None

    confidence: dict[str, float] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)