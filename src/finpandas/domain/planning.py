# src/finpandas/domain/planning.py

from dataclasses import dataclass, field
from typing import Any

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
        return {
            reference.table_id
            for reference in self.inputs.values()
        }