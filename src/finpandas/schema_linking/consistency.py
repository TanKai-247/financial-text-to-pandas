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
    slot: EvidenceSlot,
) -> float:
    score = candidate.score
    meta = candidate.reference.metadata
    
    ticker = meta.get("ticker")
    year = str(meta.get("fiscal_year")) if meta.get("fiscal_year") is not None else None
    scope = meta.get("scope") or "unknown"
    
    expected_ticker = slot.ticker
    report_year = slot.report_year
    requested_year = slot.requested_year
    expected_scope = slot.scope.value

    # Thưởng tính nhất quán
    if expected_ticker and ticker == expected_ticker:
        score += 0.1

    # Năm phù hợp: 
    # - Nếu report_year khác requested_year (ví dụ slot năm 2022 có report_year 2023)
    #   thì report_year là năm báo cáo chứa dữ liệu, ưu tiên match theo report_year
    # - Nếu report_year == requested_year thì chỉ cần match requested_year
    if report_year and requested_year and report_year != requested_year:
        # Slot yêu cầu dữ liệu năm prior từ báo cáo năm sau
        # Ví dụ: slot year=2022, report_year=2023 -> candidate nên từ report 2023
        if year == str(report_year):
            score += 0.15  # Bonus lớn hơn vì đây là đúng report
        elif year == str(requested_year):
            score += 0.05  # Bonus nhỏ nếu từ đúng requested year
    else:
        # report_year == requested_year: chỉ cần match 1 trong 2
        if report_year and year == str(report_year):
            score += 0.1
        elif requested_year and year == str(requested_year):
            score += 0.05
        
    if expected_scope and expected_scope != "unknown":
        if scope == expected_scope:
            score += 0.1
    # Unknown scope is deliberately neutral. Preferring consolidated here can
    # override a slightly stronger separate-report match.
        
    import re
    if re.search(r'table_[1-9]$', candidate.reference.table_id):
        score += 0.02

    # Phạt mạnh nếu sai ticker
    if expected_ticker and ticker and ticker != expected_ticker:
        score -= 100.0
        
    # Phạt mạnh nếu sai năm
    # Chỉ cho phép: requested_year, requested_year+1 hoặc report_year (nếu có)
    if year and requested_year:
        allowed_years = {str(requested_year), str(requested_year + 1)}
        if report_year:
            allowed_years.add(str(report_year))
            allowed_years.add(str(report_year + 1))
        if year not in allowed_years:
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
                    key=lambda c: _score_candidate(c, slot)
                )
                selected_candidates.append(best_cand)

            if len(selected_candidates) == len(group_slots) and group_slots:
                group_score = sum(
                    _score_candidate(c, s)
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
                elif not requested_scopes and scope == "consolidated":
                    # Use consolidated only as a small group-level tie-breaker.
                    # Applying this per slot makes the bias grow with the
                    # number of years and can override stronger evidence.
                    group_score += 0.05
                    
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
                        key=lambda c: _score_candidate(c, slot)
                    )
                    selected_references[slot.slot_id] = best_cand.reference

    return selected_references
