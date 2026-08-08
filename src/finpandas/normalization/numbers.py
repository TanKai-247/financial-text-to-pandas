"""Conservative parsing for numbers found in Vietnamese financial tables."""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal, InvalidOperation
from typing import Any

from finpandas.domain.reports import ExtractedTable, TableCell

EMPTY_VALUES = {"", "-", "\u2013", "\u2014", "n/a", "na", "nil"}
NUMBER_PATTERN = re.compile(r"^[+-]?[0-9][0-9.,\s]*$")
UNIT_PATTERN = re.compile(
    r"(?:(?:đơn\s+vị(?:\s+tính)?|don\s+vi(?:\s+tinh)?|đvt|dvt)\s*[:\-]?\s*)?"
    r"(nghìn|nghin|ngàn|ngan|triệu|trieu|tỷ|ty|1\.?000\.?000\.?000|1\.?000\.?000|1\.?000)?"
    r"\s*(?:đồng|dong|vnd|vnđ)\b",
    re.IGNORECASE,
)


def parse_vietnamese_number(value: Any) -> int | float | None:
    """Parse common OCR financial notation, returning None for non-numbers."""
    if value is None:
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return value

    text = str(value).strip().lower()
    if text in EMPTY_VALUES:
        return None
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1].strip()
    text = text.replace("%", "").replace(" ", "")
    if not NUMBER_PATTERN.fullmatch(text):
        return None

    if "," in text and "." in text:
        decimal_mark = "," if text.rfind(",") > text.rfind(".") else "."
        grouping_mark = "." if decimal_mark == "," else ","
        text = text.replace(grouping_mark, "").replace(decimal_mark, ".")
    elif text.count(".") > 1 or text.count(",") > 1:
        text = text.replace(".", "").replace(",", "")
    elif "." in text or "," in text:
        mark = "." if "." in text else ","
        left, right = text.rsplit(mark, 1)
        text = left + right if len(right) == 3 else left + "." + right

    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    if negative:
        number = -number
    return int(number) if number == number.to_integral() else float(number)


def detect_unit(text: str) -> str | None:
    clean_text = re.sub(r"(?i)\b(?:hội|hoi|hợp|hop)\s+đồng\b", " ", text)
    match = UNIT_PATTERN.search(clean_text)
    if not match:
        return None
    token = (match.group(1) or "").lower().replace(".", "")
    if token in {"tỷ", "ty", "1000000000"}:
        return "tỷ đồng"
    if token in {"triệu", "trieu", "1000000"}:
        return "triệu đồng"
    if token in {"nghìn", "nghin", "ngàn", "ngan", "1000"}:
        return "nghìn đồng"
    return "đồng"


def infer_row_label_column(table: ExtractedTable) -> int:
    """Choose the most text-rich semantic label column, avoiding STT/code columns."""
    frame = table.dataframe
    if getattr(frame, "empty", True) or frame.shape[1] == 0:
        return 0
    best_column = 0
    best_score = float("-inf")
    label_hints = ("chi tieu", "noi dung", "khoan muc", "loai", "dien giai", "ten")
    for column_index in range(min(int(frame.shape[1]), 6)):
        values = [str(value).strip() for value in frame.iloc[:, column_index].tolist()]
        nonempty = [value for value in values if value]
        if not nonempty:
            continue
        text_values = [value for value in nonempty if parse_vietnamese_number(value) is None]
        if not text_values:
            continue
        text_ratio = len(text_values) / len(nonempty)
        average_length = sum(len(value) for value in text_values) / len(text_values)
        folded = " ".join(
            "".join(
                character
                for character in unicodedata.normalize("NFD", value.lower().replace("đ", "d"))
                if not unicodedata.combining(character)
            )
            for value in text_values[:3]
        )
        hint_bonus = 0.5 if any(hint in folded for hint in label_hints) else 0.0
        score = text_ratio + min(average_length / 80.0, 0.75) + hint_bonus
        if score > best_score:
            best_score = score
            best_column = column_index
    return best_column


def normalize_table_cells(table: ExtractedTable) -> list[TableCell]:
    """Create cell-level values while preserving the table source reference."""
    frame = table.dataframe
    cells: list[TableCell] = []
    label_column = infer_row_label_column(table)
    for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
        row_label = str(row[label_column]).strip() if row else ""
        for column_index, raw_value in enumerate(row):
            cells.append(
                TableCell(
                    cell_id=f"{table.table_id}:r{row_index}:c{column_index}",
                    table_id=table.table_id,
                    row_index=row_index,
                    column_index=column_index,
                    row_label=row_label,
                    column_label=str(frame.columns[column_index]),
                    raw_value=raw_value,
                    normalized_value=parse_vietnamese_number(raw_value),
                    unit=table.unit,
                    source=table.source,
                )
            )
    return cells
