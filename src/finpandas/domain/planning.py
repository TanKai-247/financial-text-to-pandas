from dataclasses import dataclass, field
from typing import Any, Literal

from finpandas.domain.enums import OperationType
from finpandas.domain.retrieval import CellReference


@dataclass(slots=True)
class ProgramPlan:
    operation: OperationType
    inputs: dict[str, CellReference]

    output_type: str = "scalar"
    output_unit: str | None = None

    parameters: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.operation == OperationType.UNKNOWN:
            raise ValueError("operation must be known.")

        if not self.inputs:
            raise ValueError("inputs must contain at least one item.")

    @property
    def referenced_table_ids(self) -> set[str]:
        return {reference.table_id for reference in self.inputs.values()}


@dataclass(slots=True)
class SelectionCandidate:
    key: str
    inputs: dict[str, CellReference]


@dataclass(slots=True)
class SelectionStage:
    axis: Literal["company", "year"]
    operation: Literal["argmax", "argmin", "argmax_growth"]
    candidates: tuple[SelectionCandidate, ...]


@dataclass(slots=True)
class TargetStage:
    operation: Literal[
        "lookup",
        "growth_rate",
        "difference",
        "sum",
        "average",
    ]
    inputs_by_key: dict[str, dict[str, CellReference]]
    combine: str | None = None


@dataclass(slots=True)
class CompoundProgramPlan:
    selection: SelectionStage
    target: TargetStage
    output_unit: str | None = None

    @property
    def referenced_table_ids(self) -> set[str]:
        table_ids: set[str] = set()

        for candidate in self.selection.candidates:
            table_ids.update(
                reference.table_id
                for reference in candidate.inputs.values()
            )

        for inputs in self.target.inputs_by_key.values():
            table_ids.update(
                reference.table_id
                for reference in inputs.values()
            )

        return table_ids


PlanType = ProgramPlan | CompoundProgramPlan


def flatten_plan_inputs(
    plan: PlanType,
) -> dict[str, CellReference]:
    """Return every evidence cell in deterministic order."""

    if isinstance(plan, ProgramPlan):
        return dict(plan.inputs)

    flattened: dict[str, CellReference] = {}

    for candidate in plan.selection.candidates:
        for input_name, reference in candidate.inputs.items():
            key = f"selection__{candidate.key}__{input_name}"
            flattened[key] = reference

    for group_key, inputs in plan.target.inputs_by_key.items():
        for input_name, reference in inputs.items():
            key = f"target__{group_key}__{input_name}"
            flattened[key] = reference

    return flattened
