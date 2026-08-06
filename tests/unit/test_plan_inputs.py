"""Unit tests for plan input flattening."""

from finpandas.domain.enums import OperationType
from finpandas.domain.planning import (
    CompoundProgramPlan,
    ProgramPlan,
    SelectionCandidate,
    SelectionStage,
    TargetStage,
    flatten_plan_inputs,
)
from finpandas.domain.retrieval import CellReference

direct_plan = ProgramPlan(
    operation=OperationType.LOOKUP,
    inputs={
        "value": CellReference(
            table_id="t1",
            row_index=1,
            column_index=1,
            row_label="row",
            period="2017",
            metadata={},
            column_label="col",
            raw_value="1",
            normalized_value=1.0,
        )
    },
)

compound_plan = CompoundProgramPlan(
    selection=SelectionStage(
        axis="year",
        operation="argmax",
        candidates=(
            SelectionCandidate(
                key="2017",
                inputs={
                    "value": CellReference(
                        table_id="t1",
                        row_index=1,
                        column_index=1,
                        row_label="row1",
                        period="2017",
                        metadata={},
                        column_label="col",
                        raw_value="1",
                        normalized_value=1.0,
                    )
                },
            ),
        ),
    ),
    target=TargetStage(
        operation="lookup",
        inputs_by_key={
            "2017": {
                "value": CellReference(
                    table_id="t1",
                    row_index=2,
                    column_index=1,
                    row_label="row2",
                    period="2017",
                    metadata={},
                    column_label="col",
                    raw_value="1",
                    normalized_value=1.0,
                )
            }
        },
    ),
)


def test_flatten_direct_plan_inputs() -> None:
    flattened = flatten_plan_inputs(direct_plan)
    assert list(flattened) == ["value"]


def test_flatten_compound_plan_inputs() -> None:
    flattened = flatten_plan_inputs(compound_plan)
    assert "selection__2017__value" in flattened
    assert "target__2017__value" in flattened


def test_flatten_compound_inputs_is_deterministic() -> None:
    first = list(flatten_plan_inputs(compound_plan))
    second = list(flatten_plan_inputs(compound_plan))
    assert first == second
