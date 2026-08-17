"""Deterministic parser for ViFinQA OCR pages and inline HTML tables."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any

import pandas as pd  # type: ignore[import-untyped]

from finpandas.domain.reports import ExtractedTable, ParsedPage, RawReport
from finpandas.domain.source import SourceSpan
from finpandas.domain.table_identity import TableIdentity
from finpandas.normalization import (
    build_column_paths,
    build_row_paths,
    detect_statement_type,
    detect_unit,
    infer_row_label_column,
    normalize_unit,
)

PAGE_MARKER = re.compile(r"(?m)^===== PAGE (\d+) =====\s*$")
TABLE_PATTERN = re.compile(r"<table\b[^>]*>.*?</table>", re.IGNORECASE | re.DOTALL)
SPACE_PATTERN = re.compile(r"\s+")
MAX_HTML_SPAN = 64


@dataclass(frozen=True, slots=True)
class _Cell:
    text: str
    raw_text: str
    rowspan: int = 1
    colspan: int = 1
    header: bool = False


class _TableHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[_Cell]] = []
        self._row: list[_Cell] | None = None
        self._cell_parts: list[str] | None = None
        self._cell_attrs: dict[str, str | None] = {}
        self._header = False
        self.repaired_span_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag == "tr":
            self._row = []
        elif tag in {"td", "th"} and self._row is not None:
            self._cell_parts = []
            self._cell_attrs = dict(attrs)
            self._header = tag == "th"
        elif tag == "br" and self._cell_parts is not None:
            self._cell_parts.append(" ")

    def handle_data(self, data: str) -> None:
        if self._cell_parts is not None:
            self._cell_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"td", "th"} and self._cell_parts is not None and self._row is not None:
            raw_text = "".join(self._cell_parts)
            text = SPACE_PATTERN.sub(" ", raw_text).strip()
            self._row.append(
                _Cell(
                    text=text,
                    raw_text=raw_text,
                    rowspan=self._safe_span(self._cell_attrs.get("rowspan")),
                    colspan=self._safe_span(self._cell_attrs.get("colspan")),
                    header=self._header,
                )
            )
            self._cell_parts = None
            self._cell_attrs = {}
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def _safe_span(self, value: str | None) -> int:
        parsed = _positive_int(value)
        if parsed > MAX_HTML_SPAN:
            self.repaired_span_count += 1
            return 1
        return parsed


def _positive_int(value: str | None) -> int:
    try:
        return max(1, int(value or "1"))
    except ValueError:
        return 1


def _expand_cells(rows: list[list[_Cell]]) -> list[list[str]]:
    grid: dict[tuple[int, int], str] = {}
    for row_index, row in enumerate(rows):
        column_index = 0
        for cell in row:
            while (row_index, column_index) in grid:
                column_index += 1
            for row_offset in range(cell.rowspan):
                for column_offset in range(cell.colspan):
                    grid[(row_index + row_offset, column_index + column_offset)] = cell.text
            column_index += cell.colspan
    if not grid:
        return []
    height = max(row for row, _ in grid) + 1
    width = max(column for _, column in grid) + 1
    return [[grid.get((row, column), "") for column in range(width)] for row in range(height)]


def _expand_attribute(rows: list[list[_Cell]], attribute: str, default: Any) -> list[list[Any]]:
    grid: dict[tuple[int, int], Any] = {}
    for row_index, row in enumerate(rows):
        column_index = 0
        for cell in row:
            while (row_index, column_index) in grid:
                column_index += 1
            value = getattr(cell, attribute)
            for row_offset in range(cell.rowspan):
                for column_offset in range(cell.colspan):
                    grid[(row_index + row_offset, column_index + column_offset)] = value
            column_index += cell.colspan
    if not grid:
        return []
    height = max(row for row, _ in grid) + 1
    width = max(column for _, column in grid) + 1
    return [[grid.get((row, column), default) for column in range(width)] for row in range(height)]


def _line_number(text: str, character_offset: int) -> int:
    return text.count("\n", 0, character_offset) + 1


def _context_lines(text: str, table_start: int) -> list[str]:
    prefix = text[:table_start]
    previous_lines = [SPACE_PATTERN.sub(" ", line).strip() for line in prefix.splitlines()]
    return [line for line in previous_lines[-20:] if line and not line.startswith("=====")]


def _context_unit(text: str, table_start: int) -> str | None:
    prefix = text[:table_start]
    candidates = [SPACE_PATTERN.sub(" ", line).strip() for line in prefix.splitlines()]
    for line in reversed(candidates[-100:]):
        unit = detect_unit(line)
        if unit:
            return unit
    return None


def _context_title(text: str, table_start: int) -> str | None:
    candidates = _context_lines(text, table_start)
    return candidates[-1] if candidates else None


def parse_pages(report: RawReport) -> list[ParsedPage]:
    """Split a report at OCR page markers while retaining absolute line spans."""
    markers = list(PAGE_MARKER.finditer(report.raw_text))
    if not markers:
        source = SourceSpan(
            report_id=report.report_id,
            file_name=report.file_name,
            start_line=1,
            end_line=max(1, len(report.lines)),
            page_hint=1,
        )
        return [ParsedPage(report.report_id, 1, report.raw_text, source)]

    pages: list[ParsedPage] = []
    for index, marker in enumerate(markers):
        start = marker.end()
        end = markers[index + 1].start() if index + 1 < len(markers) else len(report.raw_text)
        page_number = int(marker.group(1))
        page_text = report.raw_text[start:end]
        leading_newlines = len(page_text) - len(page_text.lstrip("\r\n"))
        content_start = start + leading_newlines
        start_line = _line_number(report.raw_text, content_start)
        pages.append(
            ParsedPage(
                report_id=report.report_id,
                page_number=page_number,
                text=report.raw_text[content_start:end].rstrip("\r\n"),
                source=SourceSpan(
                    report_id=report.report_id,
                    file_name=report.file_name,
                    start_line=start_line,
                    end_line=max(start_line, _line_number(report.raw_text, end) - 1),
                    page_hint=page_number,
                    start_char=content_start,
                    end_char=end,
                ),
            )
        )
    return pages


def parse_inline_tables(report: RawReport) -> list[ExtractedTable]:
    """Convert every complete inline HTML table to a provenance-aware DataFrame."""
    pages = parse_pages(report)
    tables: list[ExtractedTable] = []
    source_ordinal = 0
    for page in pages:
        for match in TABLE_PATTERN.finditer(page.text):
            identity = TableIdentity(report.report_id, source_ordinal)
            source_ordinal += 1
            parser = _TableHTMLParser()
            parser.feed(match.group())
            matrix = _expand_cells(parser.rows)
            if not matrix:
                continue
            dataframe = pd.DataFrame(matrix, columns=[f"column_{i}" for i in range(len(matrix[0]))])
            raw_matrix = _expand_attribute(parser.rows, "raw_text", "")
            header_flags = _expand_attribute(parser.rows, "header", False)
            column_paths, column_labels_flat, header_row_count = build_column_paths(
                dataframe, header_flags
            )
            label_column = infer_row_label_column(
                ExtractedTable(identity.canonical, report.report_id, dataframe)
            )
            row_paths, row_group_flags = build_row_paths(
                dataframe, label_column=label_column, header_row_count=header_row_count
            )
            absolute_start = (page.source.start_char or 0) + match.start()
            absolute_end = (page.source.start_char or 0) + match.end()
            title = _context_title(page.text, match.start())
            context_lines = _context_lines(page.text, match.start())
            unit = _context_unit(page.text, match.start())
            unit_metadata = normalize_unit(
                next(
                    (line for line in reversed(context_lines[-100:]) if detect_unit(line)),
                    None,
                ),
                source="preceding_source_context",
                confidence=1.0,
            )
            statement_type = detect_statement_type(title, context_lines)
            source = SourceSpan(
                report_id=report.report_id,
                file_name=report.file_name,
                start_line=_line_number(report.raw_text, absolute_start),
                end_line=_line_number(report.raw_text, absolute_end),
                page_hint=page.page_number,
                section_title=title,
                start_char=absolute_start,
                end_char=absolute_end,
            )
            tables.append(
                ExtractedTable(
                    table_id=identity.canonical,
                    report_id=report.report_id,
                    dataframe=dataframe,
                    table_ordinal=identity.ordinal,
                    title=title,
                    table_type=statement_type,
                    unit=unit,
                    row_names=[row[label_column] for row in matrix],
                    column_names=column_labels_flat,
                    source=source,
                    raw_lines=match.group().splitlines(),
                    extraction_confidence=1.0,
                    metadata={
                        "page": page.page_number,
                        "source_table_ordinal": identity.ordinal,
                        "context_lines": context_lines,
                        "contains_header_cells": any(
                            cell.header for row in parser.rows for cell in row
                        ),
                        "repaired_span_count": parser.repaired_span_count,
                        "raw_cell_matrix": raw_matrix,
                        "header_flags": header_flags,
                        "header_row_count": header_row_count,
                        "column_paths": column_paths,
                        "column_labels_flat": column_labels_flat,
                        "row_label_column": label_column,
                        "row_paths": row_paths,
                        "row_group_flags": row_group_flags,
                        "statement_type": statement_type.value,
                        "unit_metadata": unit_metadata.to_dict(),
                    },
                )
            )
    return tables


def table_search_text(table: ExtractedTable) -> str:
    """Build a compact text view suitable for lexical or dense retrieval."""
    values: list[str] = []
    if table.title:
        values.append(table.title)
    frame: Any = table.dataframe
    values.extend(str(value) for value in frame.to_numpy().ravel() if str(value).strip())
    return " | ".join(values)
