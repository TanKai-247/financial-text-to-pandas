

from dataclasses import dataclass, field
from typing import Any

from finpandas.domain.questions import Question
from finpandas.domain.source import SourceSpan


@dataclass(frozen=True, slots=True)
class Citation:
    table_id: str
    report_id: str

    company_name: str | None = None
    ticker: str | None = None
    fiscal_year: int | None = None

    table_title: str | None = None
    row_label: str | None = None
    column_label: str | None = None

    raw_value: Any = None
    unit: str | None = None

    source: SourceSpan | None = None


@dataclass(slots=True)
class Prediction:
    question_id: int
    answer: Any

    retrieved_table_ids: list[str]
    pandas_query: str

    citations: list[Citation] = field(default_factory=list)

    success: bool = True
    confidence: float | None = None

    trace_id: str | None = None
    error_message: str | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if (
            self.confidence is not None
            and not 0 <= self.confidence <= 1
        ):
            raise ValueError("confidence must be between 0 and 1.")


@dataclass(slots=True)
class TraceEvent:
    stage: str
    payload: Any

    duration_ms: float | None = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class PipelineTrace:
    trace_id: str
    question: Question

    events: list[TraceEvent] = field(default_factory=list)
    success: bool | None = None

    def add_event(
        self,
        stage: str,
        payload: Any,
        *,
        duration_ms: float | None = None,
        error: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.events.append(
            TraceEvent(
                stage=stage,
                payload=payload,
                duration_ms=duration_ms,
                error=error,
                metadata=metadata or {},
            )
        )