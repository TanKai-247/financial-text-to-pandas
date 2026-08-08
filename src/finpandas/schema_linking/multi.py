"""Slot-aware schema linking across multiple reports and tables."""

from __future__ import annotations

from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.normalization import detect_unit
from finpandas.retrieval.coverage import CoverageSearchResult, EvidenceSlot
from finpandas.schema_linking.linker import LinkCandidate, link_table_cells


@dataclass(frozen=True, slots=True)
class SlotLinkResult:
    slot: EvidenceSlot
    candidates: tuple[LinkCandidate, ...]


@dataclass(frozen=True, slots=True)
class MultiTableLinkResult:
    slots: tuple[SlotLinkResult, ...]

    @property
    def unresolved_slot_ids(self) -> tuple[str, ...]:
        return tuple(item.slot.slot_id for item in self.slots if not item.candidates)


def link_coverage_slots(
    question: Question,
    intent: QueryIntent,
    coverage: CoverageSearchResult,
    tables: dict[str, ExtractedTable],
    *,
    top_k_per_slot: int = 10,
    minimum_row_score: float = 0.25,
) -> MultiTableLinkResult:
    """Link cells independently inside every evidence slot's candidate tables."""
    if top_k_per_slot < 1:
        raise ValueError("top_k_per_slot must be positive.")
    if intent.operation == OperationType.AVERAGE_OF_RATIOS:
        top_k_per_slot = max(top_k_per_slot, 30)
    results: list[SlotLinkResult] = []
    for evidence in coverage.slots:
        slot = evidence.slot
        slot_tables = [
            tables[item.table_id] for item in evidence.table_candidates if item.table_id in tables
        ]
        table_scores = {item.table_id: item.score for item in evidence.table_candidates}
        units_by_report: dict[str, set[str]] = {}
        for table in slot_tables:
            detected = table.unit or detect_unit(
                " ".join([table.title or "", *table.metadata.get("context_lines", [])[-5:]])
            )
            if detected:
                units_by_report.setdefault(table.report_id, set()).add(detected)
        for table in slot_tables:
            report_units = units_by_report.get(table.report_id, set())
            if not table.unit and len(report_units) == 1:
                table.metadata["inherited_unit"] = next(iter(report_units))
        slot_intent = QueryIntent(
            companies=list(intent.companies),
            tickers=[slot.ticker] if slot.ticker else [],
            periods=[str(slot.requested_year)] if slot.requested_year is not None else [],
            metrics=[slot.requirement.query],
            # Preserve the top-level operation. A computational question can
            # request a percentage output without its evidence cells being
            # percentages (for example, growth between two VND values).
            operation=intent.operation,
            report_types=list(intent.report_types),
            scope=slot.scope,
            output_unit=(intent.output_unit if slot.requirement.name == "value" else None),
        )
        candidates = link_table_cells(
            question,
            slot_intent,
            slot_tables,
            top_k=top_k_per_slot,
            minimum_row_score=minimum_row_score,
            table_scores=table_scores,
        )
        results.append(SlotLinkResult(slot, tuple(candidates)))
    return MultiTableLinkResult(tuple(results))
