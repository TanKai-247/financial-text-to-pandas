# src/finpandas/domain/retrieval.py

from dataclasses import dataclass, field
from typing import Any

from finpandas.domain.source import SourceSpan


@dataclass(slots=True)
class RetrievalCandidate:
    table_id: str
    score: float

    report_id: str | None = None
    rank: int | None = None

    score_details: dict[str, float] = field(default_factory=dict)
    matched_terms: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.table_id.strip():
            raise ValueError("table_id must not be empty.")


@dataclass(frozen=True, slots=True)
class CellReference:
    table_id: str
    row_label: str
    column_label: str

    raw_value: Any
    normalized_value: float | int | str | None

    unit: str | None = None
    period: str | None = None

    metric_id: str | None = None
    source: SourceSpan | None = None

    confidence: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.table_id.strip():
            raise ValueError("table_id must not be empty.")

        if not self.row_label.strip():
            raise ValueError("row_label must not be empty.")

        if not self.column_label.strip():
            raise ValueError("column_label must not be empty.")

        if (
            self.confidence is not None
            and not 0 <= self.confidence <= 1
        ):
            raise ValueError("confidence must be between 0 and 1.")