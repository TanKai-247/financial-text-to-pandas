"""Build compiler-ready scalar plans from slot-aware schema links."""

from __future__ import annotations

from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import (
    CompoundProgramPlan,
    ProgramPlan,
    SelectionCandidate,
    SelectionStage,
    TargetStage,
)
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.retrieval import CellReference
from finpandas.query_understanding.compound import parse_compound_intent
from finpandas.schema_linking import MultiTableLinkResult, LinkCandidate, SlotLinkResult
from finpandas.schema_linking.consistency import select_consistent_links

@dataclass(frozen=True, slots=True)
class CalculationPlanResult:
    plan: ProgramPlan | CompoundProgramPlan
    selected_links: tuple[LinkCandidate, ...]
    minimum_confidence: float


def _resolve_links(
    linked: MultiTableLinkResult,
    minimum_link_score: float,
) -> list[tuple[EvidenceSlot, LinkCandidate]]:
    unresolved = linked.unresolved_slot_ids
    if unresolved:
        raise InvalidProgramPlanError(f"Unresolved evidence slots: {list(unresolved)}")
        
    slots = tuple(item.slot for item in linked.slots)
    candidates_by_slot = {item.slot.slot_id: item.candidates for item in linked.slots}
    
    selected_references = select_consistent_links(slots, candidates_by_slot)
    
    selected = []
    for item in linked.slots:
        slot_id = item.slot.slot_id
        if slot_id not in selected_references:
            raise InvalidProgramPlanError(f"Consistency scorer dropped slot: {slot_id}")
            
        ref = selected_references[slot_id]
        cand = next((c for c in item.candidates if c.reference == ref), item.candidates[0])
        selected.append((item.slot, cand))
        
    weak = [slot.slot_id for slot, cand in selected if cand.score < 0.15]
    if weak:
        raise InvalidProgramPlanError(f"Evidence slots below confidence 0.150: {weak}")
        
    return selected


def _two_period_inputs(
    selected: list[tuple[EvidenceSlot, LinkCandidate]],
    *,
    current_name: str,
    prior_name: str,
) -> dict[str, CellReference]:
    if len(selected) < 2:
        raise InvalidProgramPlanError("Operation requires at least two evidence slots.")
    ordered = sorted(
        selected,
        key=lambda item: item[0].requested_year or -1,
        reverse=True,
    )
    return {
        current_name: ordered[0][1].reference,
        prior_name: ordered[1][1].reference,
    }


def build_calculation_plan(
    question: Question,
    intent: QueryIntent,
    linked: MultiTableLinkResult,
    *,
    minimum_link_score: float = 0.55,
) -> CalculationPlanResult:
    """Map resolved evidence slots to the constrained compiler's named inputs."""
    if not 0 <= minimum_link_score <= 1:
        raise ValueError("minimum_link_score must be between zero and one.")
    
    compound = parse_compound_intent(question.text)
    if compound:
        selected = _resolve_links(linked, minimum_link_score)
        
        # Q524 Pattern
        if compound.selection.axis == "year" and compound.selection.operation == "argmax":
            candidates = []
            inputs_by_key = {}
            for year in compound.selection.years or []:
                key = str(year)
                # Find the linked cell for the selection metric
                sel_link = next((link for slot, link in selected if slot.requirement.name == "selection" and slot.requested_year == year), None)
                if not sel_link:
                    # fallback to any slot that matched selection metric (if requirement.name isn't used)
                    sel_link = next((link for slot, link in selected if slot.requirement.query == compound.selection.metric and slot.requested_year == year), None)
                    
                # Find the linked cell for the target metric
                tgt_link = next((link for slot, link in selected if slot.requirement.name == "target" and slot.requested_year == year), None)
                if not tgt_link:
                    tgt_link = next((link for slot, link in selected if slot.requirement.query == compound.target.metric and slot.requested_year == year), None)
                    
                if sel_link and tgt_link:
                    candidates.append(SelectionCandidate(key=key, inputs={"value": sel_link.reference}))
                    inputs_by_key[key] = {"value": tgt_link.reference}
                    
            plan = CompoundProgramPlan(
                selection=SelectionStage(
                    axis="year",
                    operation="argmax",
                    candidates=tuple(candidates),
                ),
                target=TargetStage(
                    operation="lookup",
                    inputs_by_key=inputs_by_key,
                ),
                output_unit=intent.output_unit,
            )
            confidence = min(link.score for _, link in selected) if selected else 0.0
            return CalculationPlanResult(plan, tuple(link for _, link in selected), confidence)
            
        # Q476 Pattern
        elif compound.selection.axis == "company" and compound.selection.operation == "argmax_growth":
            candidates = []
            inputs_by_key = {}
            years = sorted(compound.selection.years or [])
            if len(years) == 2:
                prior, current = years
                for company in compound.selection.companies or []:
                    # Find links for selection metric (revenue) for prior and current
                    sel_prior = next((link for slot, link in selected if slot.ticker == company and slot.requested_year == prior and slot.requirement.query == compound.selection.metric), None)
                    sel_curr = next((link for slot, link in selected if slot.ticker == company and slot.requested_year == current and slot.requirement.query == compound.selection.metric), None)
                    
                    if sel_prior and sel_curr:
                        candidates.append(SelectionCandidate(
                            key=company,
                            inputs={"prior": sel_prior.reference, "current": sel_curr.reference}
                        ))
                    
                    # Find links for target metrics (sum of selling and admin costs) for prior and current
                    tgt_prior_inputs = {}
                    tgt_curr_inputs = {}
                    for idx, metric in enumerate(compound.target.metrics or []):
                        t_prior = next((link for slot, link in selected if slot.ticker == company and slot.requested_year == prior and slot.requirement.query == metric), None)
                        t_curr = next((link for slot, link in selected if slot.ticker == company and slot.requested_year == current and slot.requirement.query == metric), None)
                        if t_prior and t_curr:
                            tgt_prior_inputs[f"prior_{idx}"] = t_prior.reference
                            tgt_curr_inputs[f"current_{idx}"] = t_curr.reference
                    
                    if tgt_prior_inputs and tgt_curr_inputs:
                        inputs_by_key[company] = {**tgt_prior_inputs, **tgt_curr_inputs}
                        
            plan = CompoundProgramPlan(
                selection=SelectionStage(
                    axis="company",
                    operation="argmax_growth",
                    candidates=tuple(candidates),
                ),
                target=TargetStage(
                    operation="growth_rate",
                    inputs_by_key=inputs_by_key,
                    combine=compound.target.combine,
                ),
                output_unit=intent.output_unit,
            )
            confidence = min(link.score for _, link in selected) if selected else 0.0
            return CalculationPlanResult(plan, tuple(link for _, link in selected), confidence)

    selected = _resolve_links(linked, minimum_link_score)
    operation = intent.operation
    inputs: dict[str, CellReference]
    if operation == OperationType.LOOKUP:
        if not selected:
            raise InvalidProgramPlanError("lookup requires at least one resolved slot.")
        inputs = {"value": selected[0][1].reference}
    elif operation == OperationType.RATIO:
        names = {slot.requirement.name for slot, _ in selected}
        if names == {"value"} and len(selected) >= 1:
            operation = OperationType.LOOKUP
            inputs = {"value": selected[0][1].reference}
        elif {"numerator", "denominator"}.issubset(names):
            num = next(link.reference for slot, link in selected if slot.requirement.name == "numerator")
            den = next(link.reference for slot, link in selected if slot.requirement.name == "denominator")
            inputs = {"numerator": num, "denominator": den}
        else:
            raise InvalidProgramPlanError("ratio requires one numerator and one denominator.")
    elif operation == OperationType.GROWTH_RATE:
        inputs = _two_period_inputs(selected, current_name="current", prior_name="prior")
    elif operation == OperationType.DIFFERENCE:
        inputs = _two_period_inputs(selected, current_name="left", prior_name="right")
    elif operation in {
        OperationType.SUM,
        OperationType.AVERAGE,
        OperationType.MINIMUM,
        OperationType.MAXIMUM,
    }:
        inputs = {f"value_{index}": link.reference for index, (_, link) in enumerate(selected)}
    elif operation in {
        OperationType.ROE,
        OperationType.ROA,
        OperationType.DEBT_TO_EQUITY,
        OperationType.PROFIT_MARGIN,
    }:
        input_names = [slot.requirement.name for slot, _ in selected]
        if len(input_names) != len(set(input_names)):
            raise InvalidProgramPlanError(
                f"Operation {operation.value} has ambiguous repeated inputs: {input_names}"
            )
        inputs = {slot.requirement.name: link.reference for slot, link in selected}
    else:
        raise InvalidProgramPlanError(
            f"Operation {operation.value} is not a direct scalar calculation."
        )
    plan = ProgramPlan(
        operation=operation,
        inputs=inputs,
        output_unit=intent.output_unit,
        metadata={"evidence_slots": [slot.slot_id for slot, _ in selected]},
    )
    confidence = min(link.score for _, link in selected)
    return CalculationPlanResult(plan, tuple(link for _, link in selected), confidence)
