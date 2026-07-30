# src/finpandas/domain/reports.py

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from finpandas.domain.enums import (
    ReportingPeriod,
    ReportScope,
    ReportType,
)
from finpandas.domain.source import SourceSpan


@dataclass(slots=True)
class RawReport:
    report_id: str
    file_name: str
    raw_text: str
    lines: list[str]

    file_path: Path | None = None
    encoding: str = "utf-8"
    checksum: str | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.report_id.strip():
            raise ValueError("report_id must not be empty.")

        if not self.file_name.strip():
            raise ValueError("file_name must not be empty.")

        if not self.lines and self.raw_text:
            self.lines = self.raw_text.splitlines()


@dataclass(slots=True)
class ReportMetadata:
    company_name: str | None = None
    ticker: str | None = None

    fiscal_year: int | None = None
    quarter: int | None = None

    period: ReportingPeriod = ReportingPeriod.UNKNOWN
    scope: ReportScope = ReportScope.UNKNOWN
    report_type: ReportType = ReportType.UNKNOWN

    start_date: str | None = None
    end_date: str | None = None

    currency: str | None = None
    language: str = "vi"

    confidence: dict[str, float] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ExtractedTable:
    table_id: str
    report_id: str
    dataframe: Any

    title: str | None = None
    table_type: ReportType = ReportType.UNKNOWN
    unit: str | None = None

    row_names: list[str] = field(default_factory=list)
    column_names: list[str] = field(default_factory=list)

    source: SourceSpan | None = None
    raw_lines: list[str] = field(default_factory=list)

    extraction_confidence: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.table_id.strip():
            raise ValueError("table_id must not be empty.")

        if not self.report_id.strip():
            raise ValueError("report_id must not be empty.")

        if (
            self.extraction_confidence is not None
            and not 0 <= self.extraction_confidence <= 1
        ):
            raise ValueError(
                "extraction_confidence must be between 0 and 1."
            )


@dataclass(frozen=True, slots=True)
class TableCell:
    cell_id: str
    table_id: str

    row_index: int
    column_index: int

    row_label: str
    column_label: str

    raw_value: Any
    normalized_value: float | int | str | None

    unit: str | None = None
    period: str | None = None
    source: SourceSpan | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.row_index < 0:
            raise ValueError("row_index must be non-negative.")

        if self.column_index < 0:
            raise ValueError("column_index must be non-negative.")