"""Deterministic row, period-column, value, and unit linking."""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any

from finpandas.domain.enums import OperationType
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import CellReference
from finpandas.normalization import (
    detect_unit,
    infer_row_label_column,
    parse_vietnamese_number,
)
from finpandas.query_understanding import extract_metric_terms, fold_tokens
from finpandas.validation import cell_quality_flags

ZERO_MARKERS = {"-", "\u2013", "\u2014", "nil"}
START_DATE_PATTERN = re.compile(r"(?<!\d)1/1(?:/|\b)")


@dataclass(frozen=True, slots=True)
class LinkCandidate:
    reference: CellReference
    score: float
    metric_score: float
    year_score: float
    scope_score: float


def _row_similarity(metric_tokens: list[str], row_label: str) -> float:
    row_tokens = fold_tokens(row_label)
    while row_tokens and (row_tokens[0].isdigit() or re.match(r'^(i|v|x|l|c|d|m)+$', row_tokens[0])):
        row_tokens = row_tokens[1:]
        
    if not metric_tokens or not row_tokens:
        return 0.0
    if row_tokens == metric_tokens:
        return 1.0
    metric_phrase = " ".join(metric_tokens)
    row_phrase = " ".join(row_tokens)
    if metric_phrase in row_phrase:
        length_penalty = len(metric_tokens) / len(row_tokens)
        return 0.85 + 0.15 * length_penalty
        
    # Check if all tokens appear in order
    last_idx = -1
    in_order = True
    match_tokens = metric_tokens[1:] if metric_tokens and metric_tokens[0] == "tong" else metric_tokens
    for token in match_tokens:
        try:
            idx = row_tokens.index(token, last_idx + 1)
            last_idx = idx
        except ValueError:
            in_order = False
            break
            
    if in_order:
        length_penalty = len(metric_tokens) / len(row_tokens)
        return 0.7 + 0.1 * length_penalty
    overlap = len(set(metric_tokens) & set(row_tokens))
    precision = overlap / len(set(row_tokens))
    recall = overlap / len(set(metric_tokens))
    token_f1 = 2 * precision * recall / (precision + recall) if overlap else 0.0
    sequence = SequenceMatcher(None, metric_phrase, row_phrase).ratio()
    return 0.7 * token_f1 + 0.3 * sequence


def _column_context(frame: Any, row_index: int, column_index: int) -> str:
    header_limit = min(row_index, 6)
    values = [str(frame.columns[column_index])]
    for header_row in range(header_limit):
        value = str(frame.iat[header_row, column_index]).strip()
        if value and value not in values:
            values.append(value)
    # Some notes contain consecutive current/prior-year blocks in one table.
    # Carry the nearest block marker down to its data rows so period matching
    # does not depend only on the first header rows.
    for section_row in range(row_index - 1, header_limit - 1, -1):
        row_values = " ".join(str(value) for value in frame.iloc[section_row])
        folded_row = " ".join(fold_tokens(row_values))
        if any(
            marker in folded_row
            for marker in ("nam nay", "nam truoc", "ky nay", "ky truoc")
        ):
            marker = str(frame.iat[section_row, column_index]).strip()
            if marker and marker not in values:
                values.append(marker)
            break
    return " | ".join(values)


def _is_semantic_non_value_column(column_context: str) -> bool:
    tokens = fold_tokens(column_context)
    folded = " ".join(tokens)
    non_value_labels = ("ma so", "thuyet minh", "stt", "chi tieu", "khoan muc")
    has_period = any(
        len(token) == 4 and token.isdigit() and token.startswith(("19", "20")) for token in tokens
    ) or any(marker in folded for marker in ("nam nay", "nam truoc", "cuoi nam", "dau nam"))
    return any(label in folded for label in non_value_labels) and not has_period


def _period_score(
    column_context: str,
    periods: list[str],
    *,
    question_text: str,
    fiscal_year: int | None = None,
    row_label: str = "",
    table_context: str = "",
) -> tuple[float, str | None]:
    if not periods:
        return 0.5, None
    folded_question = " ".join(fold_tokens(question_text))
    point_in_time = "cuoi nam" in folded_question or "tai ngay" in folded_question
    opening_balance = any(marker in folded_question for marker in ("dau nam", "1/1", "01/01", "dau ky", "so dau"))
    for period in periods:
        if period in column_context:
            if not opening_balance and (START_DATE_PATTERN.search(column_context) or "dau nam" in fold_tokens(column_context)):
                continue
            return 1.0, period
        folded_context = " ".join(fold_tokens(column_context))
        folded_row = " ".join(fold_tokens(row_label))
        requested_year = int(period)
        current_markers = ("cuoi nam", "nam nay", "cuoi ky")
        prior_markers = ("dau nam", "nam truoc", "dau ky")
        current_column = any(marker in folded_context for marker in current_markers)
        prior_column = any(marker in folded_context for marker in prior_markers) or bool(
            START_DATE_PATTERN.search(column_context)
        )
        if opening_balance:
            if fiscal_year == requested_year:
                if prior_column:
                    return 0.9, period
                if current_column:
                    continue
                if any(marker in folded_row for marker in prior_markers):
                    return 0.95, period
            if fiscal_year == requested_year - 1:
                if current_column:
                    return 0.9, period
                if prior_column:
                    continue
                if any(marker in folded_row for marker in current_markers):
                    return 0.9, period
        else:
            if fiscal_year == requested_year:
                if current_column:
                    return 0.9, period
                if prior_column:
                    continue
                if any(marker in folded_row for marker in current_markers):
                    return 0.95, period
            if fiscal_year == requested_year + 1:
                if prior_column:
                    return 0.9, period
                if current_column:
                    continue
                if any(marker in folded_row for marker in prior_markers):
                    return 0.9, period
        if (
            point_in_time
            and str(int(period) + 1) in column_context
            and START_DATE_PATTERN.search(column_context)
        ):
            return 0.85, period
        if fiscal_year == requested_year and period in table_context:
            return 0.8, period
    return 0.0, None


def _table_unit(table: ExtractedTable, frame: Any, row_index: int) -> str | None:
    # First: scan dataframe header rows for explicit unit declaration (e.g. 'triệu VND')
    # This is more reliable than the DB unit column which can have 'Hội đồng' false positives
    header_snippets: list[str] = []
    for header_row in range(min(row_index, 6)):
        for cell_val in frame.iloc[header_row].tolist():
            header_snippets.append(str(cell_val))
    if header_snippets:
        header_detected = detect_unit(" ".join(header_snippets))
        if header_detected:
            return header_detected

    # Fall back to DB-stored unit (may have false positives from 'Hội đồng')
    if table.unit:
        # Re-validate: only trust DB unit if it's a known scale word, not just 'đồng'
        # which might have been picked up from context like 'Hội đồng quản trị'
        db_unit_validated = detect_unit(table.unit)
        if db_unit_validated and db_unit_validated != "đồng":
            return db_unit_validated
        # If DB says 'đồng' but that could be false positive, try to confirm from title/context
        snippets = [table.title or ""]
        for context_item in table.metadata.get("context_lines", []):
            snippets.append(str(context_item))
        for context_item in table.metadata.get("context_json", []):
            snippets.append(str(context_item))
        context_detected = detect_unit(" ".join(snippets))
        if context_detected:
            return context_detected
        return table.unit

    inherited = table.metadata.get("inherited_unit")
    if inherited:
        return str(inherited)
    snippets = [table.title or ""]
    for context_item in table.metadata.get("context_lines", []):
        snippets.append(str(context_item))
    for context_item in table.metadata.get("context_json", []):
        snippets.append(str(context_item))
    detected = detect_unit(" ".join(snippets))
    if detected:
        return detected
    return None


def _hierarchical_row_context(frame: Any, row_index: int, label_column: int) -> str:
    """Carry nearby non-numeric section headings into generic row labels."""
    headings: list[str] = []
    for candidate_index in range(max(0, row_index - 6), row_index):
        row = frame.iloc[candidate_index].tolist()
        label = str(row[label_column]).strip()
        if not label:
            continue
        numeric_count = sum(
            parse_vietnamese_number(value) is not None
            for column, value in enumerate(row)
            if column != label_column
        )
        repeated = sum(str(value).strip() == label for value in row) >= 2
        if numeric_count == 0 or repeated:
            headings.append(label)
    return headings[-1] if headings else ""


def link_table_cells(
    question: Question,
    intent: QueryIntent,
    tables: list[ExtractedTable],
    *,
    top_k: int = 20,
    minimum_row_score: float = 0.25,
    table_scores: dict[str, float] | None = None,
) -> list[LinkCandidate]:
    """Rank numeric cells by row semantics and requested reporting period."""
    entities = [*intent.companies, *intent.tickers]
    metric_tokens = (
        fold_tokens(intent.metrics[0])
        if intent.metrics
        else extract_metric_terms(question.text, entities)
    )
    score_map = table_scores or {}
    maximum_table_score = max(score_map.values(), default=0.0)
    candidates: list[LinkCandidate] = []
    for table in tables:
        frame = table.dataframe
        if getattr(frame, "empty", True) or frame.shape[1] < 2:
            continue
        label_column = infer_row_label_column(table)
        for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
            row_label = str(row[label_column]).strip()
            effective_label_column = label_column
            if not row_label:
                for candidate_column, candidate_value in enumerate(row):
                    candidate_label = str(candidate_value).strip()
                    if (
                        candidate_column != label_column
                        and candidate_label
                        and parse_vietnamese_number(candidate_label) is None
                    ):
                        row_label = candidate_label
                        effective_label_column = candidate_column
                        break
            if not row_label:
                continue
            row_score = _row_similarity(metric_tokens, row_label)
            context = table.metadata.get("context_lines", [])
            context = [value for value in context if "<table" not in str(value).casefold()]
            hierarchy = _hierarchical_row_context(
                frame,
                row_index,
                effective_label_column,
            )
            context_text = " ".join(
                [table.title or "", *(str(value) for value in context), hierarchy]
            )
            contextual_label = f"{context_text} {row_label}".strip()
            contextual_score = 0.9 * _row_similarity(metric_tokens, contextual_label)
            hierarchical_score = 0.95 * _row_similarity(
                metric_tokens, f"{hierarchy} {row_label}".strip()
            )
            row_score = max(row_score, contextual_score, hierarchical_score)
            folded_row_label = " ".join(fold_tokens(row_label))
            if "tong cong" in folded_row_label or folded_row_label == "cong":
                title_score = _row_similarity(metric_tokens, table.title or "")
                hierarchy_score = _row_similarity(metric_tokens, hierarchy)
                parent_score = max(title_score, hierarchy_score)
                if parent_score >= 0.4:
                    row_score = min(1.0, max(row_score, parent_score + 0.1))
            folded_question = " ".join(fold_tokens(question.text))
            folded_label = " ".join(fold_tokens(row_label))
            folded_metric = " ".join(metric_tokens)
            short_term_metric = any(
                marker in folded_metric
                for marker in (
                    "duoi mot nam",
                    "duoi 1 nam",
                    "den mot nam",
                    "den 1 nam",
                    "tu 1 nam tro xuong",
                )
            )
            short_term_row = any(
                marker in folded_label
                for marker in (
                    "duoi mot nam",
                    "duoi 1 nam",
                    "den mot nam",
                    "den 1 nam",
                    "tu 1 nam tro xuong",
                )
            )
            aggregate_row = "tong cong" in folded_label or folded_label == "cong"
            if (
                intent.operation == OperationType.AVERAGE_OF_RATIOS
                and "tong" in metric_tokens
                and aggregate_row
            ):
                row_score = max(row_score, 0.75)
            if short_term_metric:
                if short_term_row:
                    row_score = min(1.0, row_score + 0.20)
                elif aggregate_row:
                    row_score = max(0.0, row_score - 0.25)
            if "cuoi nam" in folded_question or "tai ngay" in folded_question:
                if "cuoi nam" in folded_label or "cuoi ky" in folded_label:
                    row_score = min(1.0, row_score + 0.08)
                elif "dau nam" in folded_label or "dau ky" in folded_label:
                    row_score = max(0.0, row_score - 0.15)
            if row_score < minimum_row_score:
                continue
            unit = _table_unit(table, frame, row_index)
            table_period_context = " ".join([table.title or "", *(str(value) for value in context)])
            for column_index in range(1, len(row)):
                raw_value = row[column_index]
                normalized = parse_vietnamese_number(raw_value)
                zero_marker = str(raw_value).strip().casefold() in ZERO_MARKERS
                if normalized is None and zero_marker and row_score >= 0.65:
                    normalized = 0
                if normalized is None:
                    continue
                if not zero_marker and cell_quality_flags(raw_value, normalized):
                    continue
                column_context = _column_context(frame, row_index, column_index)
                if _is_semantic_non_value_column(column_context):
                    continue
                column_score, period = _period_score(
                    column_context,
                    intent.periods,
                    question_text=question.text,
                    fiscal_year=(
                        int(table.metadata["fiscal_year"])
                        if table.metadata.get("fiscal_year") is not None
                        else None
                    ),
                    row_label=row_label,
                    table_context=table_period_context,
                )
                if "tong cong" in " ".join(fold_tokens(column_context)):
                    column_score = min(1.0, column_score + 0.05)
                if intent.periods and column_score == 0:
                    continue
                retrieval_score = (
                    score_map.get(table.table_id, 0.0) / maximum_table_score
                    if maximum_table_score > 0
                    else 0.0
                )
                cell_row_score = max(
                    row_score,
                    0.95 * _row_similarity(metric_tokens, f"{row_label} {column_context}".strip()),
                )
                score = 0.6 * cell_row_score + 0.2 * column_score + 0.2 * retrieval_score
                folded_column = " ".join(fold_tokens(column_context))
                if (
                    "tong" in metric_tokens
                    and any(
                        marker in folded_column
                        for marker in ("tong", "cong thu nhap", "tong cong")
                    )
                ):
                    score += 0.08
                raw_is_percentage = "%" in str(raw_value)
                if intent.output_unit == "%" and intent.operation == OperationType.LOOKUP:
                    score += 0.18 if raw_is_percentage else -0.18
                score = min(1.0, max(0.0, score))
                reference = CellReference(
                    table_id=table.table_id,
                    row_label=row_label,
                    column_label=column_context,
                    raw_value=raw_value,
                    normalized_value=normalized,
                    row_index=row_index,
                    column_index=column_index,
                    unit="%" if raw_is_percentage else unit,
                    period=period,
                    metric_id=" ".join(metric_tokens),
                    source=table.source,
                    confidence=score,
                    metadata={
                        "ticker": table.metadata.get("ticker"),
                        "fiscal_year": table.metadata.get("fiscal_year"),
                        "scope": table.metadata.get("scope"),
                        "report_id": table.report_id,
                        "zero_marker": zero_marker,
                    },
                )
                candidates.append(
                    LinkCandidate(
                        reference=reference,
                        score=score,
                        metric_score=cell_row_score,
                        year_score=column_score,
                        scope_score=retrieval_score,
                    )
                )
    candidates.sort(
        key=lambda candidate: (
            -candidate.score,
            candidate.reference.table_id,
            candidate.reference.row_index or 0,
            candidate.reference.column_index or 0,
        )
    )
    return candidates[:top_k]
