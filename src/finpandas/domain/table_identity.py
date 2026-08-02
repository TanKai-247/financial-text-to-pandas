"""Stable identities for tables in source financial reports."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

TABLE_REFERENCE_PATTERN = re.compile(r"^(?P<report>[^|]+)\|(?:(?:table_)?(?P<ordinal>\d+))$")


class TableReferenceStyle(StrEnum):
    """Supported external table-reference representations."""

    POSITION = "position"
    LABELED = "labeled"


@dataclass(frozen=True, slots=True)
class TableIdentity:
    """A source-stable report ID plus zero-based table ordinal."""

    report_id: str
    ordinal: int

    def __post_init__(self) -> None:
        if not self.report_id.strip() or "|" in self.report_id:
            raise ValueError("report_id must be non-empty and must not contain '|'.")
        if self.ordinal < 0:
            raise ValueError("table ordinal must be non-negative.")

    @property
    def canonical(self) -> str:
        """Internal/reference-repository representation."""
        return self.format(TableReferenceStyle.LABELED)

    def format(self, style: TableReferenceStyle = TableReferenceStyle.LABELED) -> str:
        suffix = (
            str(self.ordinal) if style == TableReferenceStyle.POSITION else f"table_{self.ordinal}"
        )
        return f"{self.report_id}|{suffix}"

    @property
    def dashboard_reference(self) -> str:
        """Competition reference using a one-based source-table position."""
        return f"{self.report_id}|{self.ordinal + 1}"

    @property
    def benchmark_reference(self) -> str:
        """Gold/evaluator representation used by the official ViFinQA codebase."""
        return f"{self.report_id}|table_{self.ordinal + 1}"

    @classmethod
    def parse_dashboard(cls, value: str) -> TableIdentity:
        """Parse the strict one-based `REPORT|N` competition representation."""
        report_id, separator, position = value.strip().rpartition("|")
        if not separator or not report_id or not position.isdigit() or int(position) < 1:
            raise ValueError(f"Invalid dashboard table reference: {value!r}")
        return cls(report_id=report_id, ordinal=int(position) - 1)

    @classmethod
    def parse_benchmark(cls, value: str) -> TableIdentity:
        """Parse the one-based `REPORT|table_N` evaluator representation."""
        report_id, separator, position = value.strip().rpartition("|table_")
        if not separator or not report_id or not position.isdigit() or int(position) < 1:
            raise ValueError(f"Invalid benchmark table reference: {value!r}")
        return cls(report_id=report_id, ordinal=int(position) - 1)

    @classmethod
    def parse(cls, value: str) -> TableIdentity:
        match = TABLE_REFERENCE_PATTERN.fullmatch(value.strip())
        if not match:
            raise ValueError(f"Invalid table reference: {value!r}")
        return cls(report_id=match.group("report"), ordinal=int(match.group("ordinal")))
