"""Contracts and metrics for the Phase-3 Qwen table-retrieval baseline.

The module intentionally has no dependency on torch/transformers so its data,
filtering, ranking, and metric contracts remain testable on a CPU-only host.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any

SERIALIZATION_VERSION = "qwen-table-document-v1"
QUERY_INSTRUCTION = (
    "Given a Vietnamese numerical financial question, retrieve every financial-statement "
    "table required to answer it."
)
MAX_DOCUMENT_ROWS = 80
MAX_ROW_CHARACTERS = 500


def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(char for char in normalized if not unicodedata.combining(char))


def _clean(text: Any) -> str:
    return re.sub(r"\s+", " ", "" if text is None else str(text)).strip()


def serialization_contract() -> dict[str, Any]:
    """Return the immutable, machine-hashable document/query contract."""
    return {
        "version": SERIALIZATION_VERSION,
        "source": "Step-0 table_catalog.retrieval_text_zlib",
        "document_projection": {
            "metadata_lines": "all leading lines through Rows:",
            "row_selection": "all rows if <=80; otherwise evenly spaced including endpoints",
            "max_rows": MAX_DOCUMENT_ROWS,
            "max_characters_per_row": MAX_ROW_CHARACTERS,
            "empty_lines": "removed",
        },
        "query_format": f"Instruct: {QUERY_INSTRUCTION}\nQuery: {{question}}",
        "document_format": "projected Step-0 retrieval representation; no opaque ID only",
        "normalization": "Unicode preserved; whitespace collapsed per line",
    }


def contract_hash() -> str:
    payload = json.dumps(
        serialization_contract(), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _even_positions(length: int, count: int) -> list[int]:
    if length <= count:
        return list(range(length))
    positions = {round(index * (length - 1) / (count - 1)) for index in range(count)}
    return sorted(positions)


def serialize_table_document(step0_retrieval_text: str) -> str:
    """Project the frozen Step-0 text into a bounded, deterministic document."""
    lines = [_clean(line) for line in step0_retrieval_text.splitlines() if _clean(line)]
    try:
        rows_marker = lines.index("Rows:")
    except ValueError:
        rows_marker = min(len(lines), 7)
    metadata = lines[: rows_marker + 1]
    rows = lines[rows_marker + 1 :]
    chosen = [
        rows[index][:MAX_ROW_CHARACTERS] for index in _even_positions(len(rows), MAX_DOCUMENT_ROWS)
    ]
    return "\n".join([*metadata, *chosen])


def serialize_query(question: str) -> str:
    return f"Instruct: {QUERY_INSTRUCTION}\nQuery: {_clean(question)}"


@dataclass(frozen=True)
class QueryMetadata:
    tickers: tuple[str, ...] = ()
    years: tuple[int, ...] = ()
    scope: str | None = None


@dataclass(frozen=True)
class TableMetadata:
    table_id: str
    ticker: str
    fiscal_year: int
    scope: str | None


def metadata_candidate_allowed(query: QueryMetadata, table: TableMetadata) -> bool:
    """Apply only the reliable ticker hard constraint; other metadata stay soft."""
    return not query.tickers or _fold(table.ticker) in {_fold(item) for item in query.tickers}


def metadata_soft_score(query: QueryMetadata, table: TableMetadata) -> float:
    """Small deterministic priors that cannot eliminate ambiguous candidates."""
    score = 0.0
    if query.years:
        distance = min(abs(table.fiscal_year - year) for year in query.years)
        if distance == 0:
            score += 0.020
        elif distance == 1:
            score += 0.008
    if query.scope and query.scope != "unknown" and table.scope == query.scope:
        score += 0.010
    return score


def stable_top_k(items: Iterable[tuple[str, float]], k: int) -> list[tuple[str, float]]:
    """Deduplicate IDs by best score and order ties by table ID."""
    best: dict[str, float] = {}
    for table_id, score in items:
        best[table_id] = max(float(score), best.get(table_id, float("-inf")))
    return sorted(best.items(), key=lambda item: (-item[1], item[0]))[:k]


def validate_ranking(ranking: Sequence[str], *, maximum: int | None = None) -> None:
    if maximum is not None and len(ranking) > maximum:
        raise ValueError(f"ranking has {len(ranking)} entries, maximum is {maximum}")
    if len(ranking) != len(set(ranking)):
        raise ValueError("candidate ranking contains duplicate table IDs")


def slot_hit(slot_alternatives: Sequence[str], ranking: Sequence[str], k: int) -> bool:
    return bool(set(slot_alternatives) & set(ranking[:k]))


def question_complete(
    required_table_groups: Sequence[Sequence[str]], ranking: Sequence[str], k: int
) -> bool:
    return bool(required_table_groups) and all(
        slot_hit(group, ranking, k) for group in required_table_groups
    )


def retrieval_metrics(
    records: Sequence[dict[str, Any]], ranking_key: str, cutoffs: Sequence[int]
) -> dict[str, Any]:
    """Compute slot-level Gold recall and all-required question coverage."""
    slots = [group for record in records for group in record["required_table_groups"]]
    if not records or not slots:
        raise ValueError("retrieval metrics require questions and Gold table groups")
    result: dict[str, Any] = {
        "questions": len(records),
        "required_gold_table_groups": len(slots),
    }
    for cutoff in cutoffs:
        slot_hits = sum(
            slot_hit(group, record[ranking_key], cutoff)
            for record in records
            for group in record["required_table_groups"]
        )
        complete = sum(
            question_complete(record["required_table_groups"], record[ranking_key], cutoff)
            for record in records
        )
        result[f"recall_at_{cutoff}"] = slot_hits / len(slots)
        result[f"gold_groups_inside_at_{cutoff}"] = slot_hits
        result[f"complete_coverage_at_{cutoff}"] = complete / len(records)
        result[f"complete_questions_at_{cutoff}"] = complete
    return result
