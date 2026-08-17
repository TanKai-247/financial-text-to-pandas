"""Deterministic header and row-hierarchy reconstruction for financial tables."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

import pandas as pd  # type: ignore[import-untyped]

from finpandas.domain.enums import ReportType
from finpandas.normalization.numbers import infer_row_label_column, parse_vietnamese_number

YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
ROMAN_RE = re.compile(r"^(?:[IVXLC]+)[.)\-:]\s+", re.IGNORECASE)
LETTER_RE = re.compile(r"^[A-ZĐ][.)\-:]\s+", re.IGNORECASE)
NUMBERED_RE = re.compile(r"^\d+(?:\.\d+)*[.)\-:]\s+")


def _clean(value: Any) -> str:
    return re.sub(r"\s+", " ", "" if value is None else str(value)).strip()


def _fold(value: str) -> str:
    text = unicodedata.normalize("NFD", value.lower().replace("đ", "d"))
    return "".join(char for char in text if not unicodedata.combining(char))


def infer_header_row_count(frame: pd.DataFrame, header_flags: list[list[bool]]) -> int:
    """Infer a conservative leading header depth without removing source rows."""
    if frame.empty:
        return 0
    explicit = 0
    for flags in header_flags:
        if any(flags):
            explicit += 1
        else:
            break
    if explicit:
        return min(explicit, 6)

    inferred = 0
    for row_index in range(min(4, len(frame))):
        values = [_clean(value) for value in frame.iloc[row_index].tolist()]
        nonempty = [value for value in values if value]
        if not nonempty:
            inferred += 1
            continue
        numerical_data = [
            value
            for value in nonempty[1:]
            if parse_vietnamese_number(value) is not None and not YEAR_RE.fullmatch(value)
        ]
        year_or_date = any(YEAR_RE.search(value) for value in nonempty)
        if not numerical_data and (row_index == 0 or year_or_date):
            inferred += 1
            continue
        break
    return inferred


def build_column_paths(
    frame: pd.DataFrame, header_flags: list[list[bool]]
) -> tuple[list[list[str]], list[str], int]:
    """Return hierarchical header paths and stable flat labels for every column."""
    depth = infer_header_row_count(frame, header_flags)
    paths: list[list[str]] = []
    labels: list[str] = []
    for column_index in range(frame.shape[1]):
        path: list[str] = []
        for row_index in range(depth):
            value = _clean(frame.iat[row_index, column_index])
            if value and (not path or value != path[-1]):
                path.append(value)
        if not path:
            path = [str(frame.columns[column_index])]
        paths.append(path)
        labels.append(" | ".join(path))
    return paths, labels, depth


def _heading_level(label: str) -> int:
    if ROMAN_RE.match(label):
        return 1
    if LETTER_RE.match(label) or (label.isupper() and len(label) > 3):
        return 0
    if NUMBERED_RE.match(label):
        token = NUMBERED_RE.match(label)
        assert token is not None
        return min(token.group().count(".") + 2, 5)
    return 2


def build_row_paths(
    frame: pd.DataFrame,
    *,
    label_column: int | None = None,
    header_row_count: int = 0,
) -> tuple[list[list[str]], list[bool]]:
    """Propagate section headings while keeping every original row label unchanged."""
    if frame.empty:
        return [], []
    label_column = (
        infer_row_label_column_from_frame(frame) if label_column is None else label_column
    )
    stack: list[str] = []
    paths: list[list[str]] = []
    group_flags: list[bool] = []
    for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
        label = _clean(row[label_column]) if row else ""
        other_values = [
            value for index, value in enumerate(row) if index != label_column and _clean(value)
        ]
        has_numeric = any(parse_vietnamese_number(value) is not None for value in other_values)
        looks_group = bool(
            row_index >= header_row_count
            and label
            and not has_numeric
            and (
                label.isupper()
                or ROMAN_RE.match(label)
                or LETTER_RE.match(label)
                or NUMBERED_RE.match(label)
            )
        )
        if looks_group:
            level = _heading_level(label)
            stack = stack[:level]
            stack.append(label)
            path = list(stack)
        elif label:
            path = [*stack, label]
        else:
            path = list(stack)
        paths.append(list(dict.fromkeys(item for item in path if item)))
        group_flags.append(looks_group)
    return paths, group_flags


def infer_row_label_column_from_frame(frame: pd.DataFrame) -> int:
    """Use the production label-column heuristic without fabricating metadata."""
    from finpandas.domain.reports import ExtractedTable

    return infer_row_label_column(ExtractedTable("temporary|table_0", "temporary", frame))


def detect_statement_type(title: str | None, context_lines: list[str]) -> ReportType:
    """Classify broad statement type from source title/context; return UNKNOWN if absent."""
    folded = _fold(" ".join([*(context_lines[-8:]), title or ""]))
    if "luu chuyen tien te" in folded:
        return ReportType.CASH_FLOW
    if "ket qua hoat dong kinh doanh" in folded or "bao cao ket qua kinh doanh" in folded:
        return ReportType.INCOME_STATEMENT
    if "bang can doi ke toan" in folded or "tinh hinh tai chinh" in folded:
        return ReportType.BALANCE_SHEET
    if "thuyet minh" in folded:
        return ReportType.FINANCIAL_NOTES
    return ReportType.UNKNOWN


def retrieval_table_text(
    *,
    ticker: str,
    fiscal_year: int,
    scope: str,
    statement_type: str,
    title: str | None,
    unit: str | None,
    context_lines: list[str],
    frame: pd.DataFrame,
    row_paths: list[list[str]],
    column_labels: list[str],
) -> str:
    """Serialize metadata and hierarchy as human-readable retrieval input."""
    header = [
        f"Company/Ticker: {ticker}",
        f"Year: {fiscal_year}",
        f"Scope: {scope}",
        f"Statement: {statement_type}",
        f"Unit: {unit or 'unknown'}",
        f"Title: {title or ''}",
        "Context: " + " | ".join(context_lines[-5:]),
        "Rows:",
    ]
    row_lines: list[str] = []
    for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
        row_name = " > ".join(row_paths[row_index]) if row_index < len(row_paths) else ""
        values = [
            f"{column_labels[index] if index < len(column_labels) else index}: {_clean(value)}"
            for index, value in enumerate(row)
            if _clean(value)
        ]
        row_lines.append(f"{row_name} | " + " | ".join(values))
    return "\n".join([*header, *row_lines])
