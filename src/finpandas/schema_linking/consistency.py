"""Plan-level consistency scorer for schema linking."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from finpandas.domain.retrieval import CellReference
from finpandas.retrieval.coverage import EvidenceSlot
from finpandas.schema_linking.linker import LinkCandidate


@dataclass
class GroupSelection:
    scope: str
    candidates: list[LinkCandidate]
    score: float


def _get_candidate_scope(candidate: LinkCandidate) -> str:
    return candidate.reference.metadata.get("scope") or "unknown"


def _score_candidate(
    candidate: LinkCandidate,
    expected_ticker: str | None,
    expected_year: int | None,
    expected_scope: str | None,
) -> float:
    score = candidate.score
    meta = candidate.reference.metadata
    
    ticker = meta.get("ticker")
    year = meta.get("fiscal_year")
    scope = meta.get("scope") or "unknown"

    # Thưởng tính nhất quán
    if expected_ticker and ticker == expected_ticker:
        score += 0.1
    if expected_year and year == str(expected_year):
        score += 0.1
    if expected_scope and expected_scope != "unknown" and scope == expected_scope:
        score += 0.1

    # Phạt mạnh
    if expected_ticker and ticker and ticker != expected_ticker:
        score -= 100.0
    if expected_year and year and year != str(expected_year):
        score -= 100.0

    return score


def select_consistent_links(
    slots: tuple[EvidenceSlot, ...],
    candidates_by_slot: dict[str, tuple[LinkCandidate, ...]],
) -> dict[str, CellReference]:
    """Select the most consistent candidate combinations across slots."""
    selected_references: dict[str, CellReference] = {}

    slots_by_group: dict[str | None, list[EvidenceSlot]] = defaultdict(list)
    for slot in slots:
        slots_by_group[slot.group_key].append(slot)

    for group_key, group_slots in slots_by_group.items():
        best_group: GroupSelection | None = None
        candidate_scopes = {"consolidated", "separate", "unknown"}

        for scope in candidate_scopes:
            selected_candidates: list[LinkCandidate] = []
            
            for slot in group_slots:
                slot_candidates = candidates_by_slot.get(slot.slot_id, ())
                if not slot_candidates:
                    break

                compatible = [
                    c for c in slot_candidates if _get_candidate_scope(c) == scope
                ]
                
                if not compatible:
                    break

                best_cand = max(
                    compatible,
                    key=lambda c: _score_candidate(c, slot.ticker, slot.requested_year, slot.scope.value)
                )
                selected_candidates.append(best_cand)

            if len(selected_candidates) == len(group_slots) and group_slots:
                group_score = sum(
                    _score_candidate(c, s.ticker, s.requested_year, s.scope.value)
                    for c, s in zip(selected_candidates, group_slots)
                )
                
                # Phạt trộn đơn vị % và tiền
                units = [c.reference.unit for c in selected_candidates if c.reference.unit]
                if "%" in units and any(u != "%" for u in units):
                    group_score -= 50.0
                    
                # Thưởng nếu đúng scope được yêu cầu
                requested_scopes = {s.scope.value for s in group_slots if s.scope.value != "unknown"}
                if requested_scopes and scope in requested_scopes:
                    group_score += 0.5
                    
                if best_group is None or group_score > best_group.score:
                    best_group = GroupSelection(
                        scope=scope,
                        candidates=selected_candidates,
                        score=group_score,
                    )

        if best_group is not None:
            for slot, cand in zip(group_slots, best_group.candidates):
                selected_references[slot.slot_id] = cand.reference
        else:
            # Fallback nếu không có scope chung cho toàn bộ group
            for slot in group_slots:
                slot_candidates = candidates_by_slot.get(slot.slot_id, ())
                if slot_candidates:
                    best_cand = max(
                        slot_candidates,
                        key=lambda c: _score_candidate(c, slot.ticker, slot.requested_year, slot.scope.value)
                    )
                    selected_references[slot.slot_id] = best_cand.reference

    return selected_references
