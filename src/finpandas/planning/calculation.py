"""Build compiler-ready scalar plans from slot-aware schema links."""

from __future__ import annotations

from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import ProgramPlan
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.retrieval import CellReference
from finpandas.schema_linking import MultiTableLinkResult, SchemaLinkCandidate, SlotLinkResult


@dataclass(frozen=True, slots=True)
class CalculationPlanResult:
    plan: ProgramPlan
    selected_links: tuple[SchemaLinkCandidate, ...]
    minimum_confidence: float


def _best_links(
    linked: MultiTableLinkResult,
    intent: QueryIntent,
    minimum_link_score: float,
) -> list[tuple[SlotLinkResult, SchemaLinkCandidate]]:
    unresolved = linked.unresolved_slot_ids
    if unresolved:
        raise InvalidProgramPlanError(f"Unresolved evidence slots: {list(unresolved)}")
    scope_sets = [
        {
            str(candidate.reference.metadata.get("scope"))
            for candidate in item.candidates
            if candidate.reference.metadata.get("scope")
        }
        for item in linked.slots
    ]
    common_scopes = set.intersection(*scope_sets) if scope_sets and all(scope_sets) else set()
    preferred_scope: str | None = None
    if intent.scope.value in common_scopes and intent.scope.value != "unknown":
        preferred_scope = intent.scope.value
    elif intent.scope.value == "unknown" and len(linked.slots) > 1:
        preferred_scope = next(
            (
                scope
                for scope in ("separate", "consolidated", "aggregated", "unknown")
                if scope in common_scopes
            ),
            None,
        )
    selected = []
    for item in linked.slots:
        candidate = next(
            (
                value
                for value in item.candidates
                if preferred_scope is None
                or value.reference.metadata.get("scope") == preferred_scope
            ),
            item.candidates[0],
        )
        selected.append((item, candidate))
    weak = [item.slot.slot_id for item, link in selected if link.score < 0.15]
    if weak:
        raise InvalidProgramPlanError(
            f"Evidence slots below confidence 0.150: {weak}"
        )
    return selected


def _two_period_inputs(
    selected: list[tuple[SlotLinkResult, SchemaLinkCandidate]],
    *,
    current_name: str,
    prior_name: str,
) -> dict[str, CellReference]:
    if len(selected) < 2:
        raise InvalidProgramPlanError("Operation requires at least two evidence slots.")
    ordered = sorted(
        selected,
        key=lambda item: item[0].slot.requested_year or -1,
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
    del question  # Reserved for later conditional/ranking plan decomposition.
    if not 0 <= minimum_link_score <= 1:
        raise ValueError("minimum_link_score must be between zero and one.")
    selected = _best_links(linked, intent, minimum_link_score)
    operation = intent.operation
    inputs: dict[str, CellReference]
    if operation == OperationType.LOOKUP:
        if not selected:
            raise InvalidProgramPlanError("lookup requires at least one resolved slot.")
        inputs = {"value": selected[0][1].reference}
    elif operation == OperationType.RATIO:
        names = {item.slot.requirement.name for item, _ in selected}
        if names == {"value"} and len(selected) >= 1:
            operation = OperationType.LOOKUP
            inputs = {"value": selected[0][1].reference}
        elif {"numerator", "denominator"}.issubset(names):
            num = next(link.reference for item, link in selected if item.slot.requirement.name == "numerator")
            den = next(link.reference for item, link in selected if item.slot.requirement.name == "denominator")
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
        input_names = [item.slot.requirement.name for item, _ in selected]
        if len(input_names) != len(set(input_names)):
            raise InvalidProgramPlanError(
                f"Operation {operation.value} has ambiguous repeated inputs: {input_names}"
            )
        inputs = {item.slot.requirement.name: link.reference for item, link in selected}
    else:
        raise InvalidProgramPlanError(
            f"Operation {operation.value} is not a direct scalar calculation."
        )
    plan = ProgramPlan(
        operation=operation,
        inputs=inputs,
        output_unit=intent.output_unit,
        metadata={"evidence_slots": [item.slot.slot_id for item, _ in selected]},
    )
    confidence = min(link.score for _, link in selected)
    return CalculationPlanResult(plan, tuple(link for _, link in selected), confidence)
