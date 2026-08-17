from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from finpandas.domain.enums import (
    ReportingPeriod,
    ReportScope,
    ReportType,
)
from finpandas.domain.source import SourceSpan
from finpandas.domain.table_identity import TableIdentity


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


@dataclass(frozen=True, slots=True)
class ReportDescriptor:
    """Metadata derivable without opening a ViFinQA report."""

    report_id: str
    ticker: str
    fiscal_year: int
    scope: ReportScope
    file_path: Path

    def __post_init__(self) -> None:
        if not self.report_id.strip():
            raise ValueError("report_id must not be empty.")
        if not self.ticker.strip():
            raise ValueError("ticker must not be empty.")
        if self.fiscal_year < 1900:
            raise ValueError("fiscal_year must be a four-digit year.")


@dataclass(frozen=True, slots=True)
class ParsedPage:
    """One OCR page with its original line span preserved."""

    report_id: str
    page_number: int
    text: str
    source: SourceSpan

    def __post_init__(self) -> None:
        if self.page_number < 1:
            raise ValueError("page_number must be at least 1.")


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
    table_ordinal: int | None = None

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

        if self.table_ordinal is not None and self.table_ordinal < 0:
            raise ValueError("table_ordinal must be non-negative.")

        if self.extraction_confidence is not None and not 0 <= self.extraction_confidence <= 1:
            raise ValueError("extraction_confidence must be between 0 and 1.")

    @property
    def identity(self) -> TableIdentity:
        if self.table_ordinal is None:
            raise ValueError("Extracted table has no source ordinal.")
        return TableIdentity(self.report_id, self.table_ordinal)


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
    row_path: tuple[str, ...] = ()
    column_path: tuple[str, ...] = ()
    raw_unit: str | None = None
    canonical_unit: str | None = None
    currency: str | None = None
    scale: float | None = None
    source_reference: str | None = None
    source: SourceSpan | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.row_index < 0:
            raise ValueError("row_index must be non-negative.")

        if self.column_index < 0:
            raise ValueError("column_index must be non-negative.")
