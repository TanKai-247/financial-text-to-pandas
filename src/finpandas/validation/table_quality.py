"""Conservative quality flags for parsed financial tables and cells."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from finpandas.domain.reports import ExtractedTable, TableCell

MAX_RETRIEVAL_COLUMNS = 64
MAX_RETRIEVAL_ROWS = 250
LONG_CELL_THRESHOLD = 500


@dataclass(frozen=True, slots=True)
class TableQuality:
    flags: tuple[str, ...]
    retrieval_eligible: bool
    cell_flags: dict[tuple[int, int], tuple[str, ...]]


def cell_quality_flags(raw_value: Any, normalized_value: Any) -> tuple[str, ...]:
    text = "" if raw_value is None else str(raw_value).strip()
    flags: list[str] = []
    if text.count("%") > 1:
        flags.append("concatenated_percentages")
    if len(text) > LONG_CELL_THRESHOLD:
        flags.append("abnormally_long_cell")
    if isinstance(normalized_value, int) and len(str(abs(normalized_value))) > 100:
        flags.append("oversized_numeric_value")
    return tuple(flags)


def assess_table_quality(table: ExtractedTable, cells: list[TableCell]) -> TableQuality:
    rows, columns = table.dataframe.shape
    flags: list[str] = []
    if rows <= 1 or columns <= 1:
        flags.append("tiny_shape")
    if rows > MAX_RETRIEVAL_ROWS:
        flags.append("extreme_row_count")
    if columns > MAX_RETRIEVAL_COLUMNS:
        flags.append("extreme_column_count")
    if not table.unit:
        flags.append("missing_unit")
    if table.metadata.get("repaired_span_count", 0):
        flags.append("invalid_span_repaired")
    if table.metadata.get("contains_header_cells"):
        flags.append("explicit_header_cells")

    numeric_count = 0
    cell_flags: dict[tuple[int, int], tuple[str, ...]] = {}
    for cell in cells:
        detected = cell_quality_flags(cell.raw_value, cell.normalized_value)
        if detected:
            cell_flags[(cell.row_index, cell.column_index)] = detected
        if isinstance(cell.normalized_value, (int, float)) and not detected:
            numeric_count += 1
    if numeric_count == 0:
        flags.append("no_usable_numeric_cells")
    if cell_flags:
        flags.append("suspicious_cells")

    severe = {
        "extreme_row_count",
        "extreme_column_count",
        "invalid_span_repaired",
        "no_usable_numeric_cells",
    }
    return TableQuality(
        flags=tuple(sorted(set(flags))),
        retrieval_eligible=not bool(severe & set(flags)),
        cell_flags=cell_flags,
    )
