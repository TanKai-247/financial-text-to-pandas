import pandas as pd
import pytest

from finpandas.codegen import compile_plan
from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import ProgramPlan
from finpandas.domain.retrieval import CellReference
from finpandas.submission import execute_pandas_query


def _reference(
    table_id: str, row: int, column: int, raw: str, *, unit: str = "đồng"
) -> CellReference:
    return CellReference(
        table_id=table_id,
        row_label="metric",
        column_label="2024",
        raw_value=raw,
        normalized_value=1,
        row_index=row,
        column_index=column,
        unit=unit,
    )


def test_compile_lookup_with_unit_conversion() -> None:
    frame = pd.DataFrame([["Lãi tiền gửi", "208.253.201.298"]])
    plan = ProgramPlan(
        operation=OperationType.LOOKUP,
        inputs={"value": _reference("DOC|table_0", 0, 1, "208.253.201.298")},
        output_unit="triệu đồng",
    )

    compiled = compile_plan(plan, {"DOC|table_0": "df1"})
    result = execute_pandas_query(compiled.code, {"df1": frame})

    assert result == pytest.approx(208_253.201298)
    assert compiled.variables == ("df1",)


def test_compile_growth_rate() -> None:
    frame = pd.DataFrame([["metric", "120", "100"]])
    plan = ProgramPlan(
        operation=OperationType.GROWTH_RATE,
        inputs={
            "current": _reference("DOC|table_0", 0, 1, "120", unit="triệu đồng"),
            "prior": _reference("DOC|table_0", 0, 2, "100", unit="triệu đồng"),
        },
        output_unit="%",
    )

    compiled = compile_plan(plan, {"DOC|table_0": "df1"})

    assert execute_pandas_query(compiled.code, {"df1": frame}) == pytest.approx(20.0)


def test_compile_absolute_difference() -> None:
    frame = pd.DataFrame([[10, 20]])
    plan = ProgramPlan(
        operation=OperationType.DIFFERENCE,
        inputs={
            "left": _reference("DOC|table_0", 0, 0, "10"),
            "right": _reference("DOC|table_0", 0, 1, "20"),
        },
        parameters={"absolute": True},
    )

    compiled = compile_plan(plan, {"DOC|table_0": "df1"})

    assert execute_pandas_query(compiled.code, {"df1": frame}) == 10.0


def test_compile_average_of_ratios() -> None:
    frame = pd.DataFrame([[20, 100], [30, 60]])
    plan = ProgramPlan(
        operation=OperationType.AVERAGE_OF_RATIOS,
        inputs={
            "numerator_A": _reference("DOC|table_0", 0, 0, "20"),
            "denominator_A": _reference("DOC|table_0", 0, 1, "100"),
            "numerator_B": _reference("DOC|table_0", 1, 0, "30"),
            "denominator_B": _reference("DOC|table_0", 1, 1, "60"),
        },
        output_unit="%",
    )

    compiled = compile_plan(plan, {"DOC|table_0": "df1"})

    assert execute_pandas_query(compiled.code, {"df1": frame}) == 35.0


@pytest.mark.parametrize(
    ("operation", "names", "output_unit", "expected"),
    [
        (OperationType.DIFFERENCE, ("left", "right"), None, 10.0),
        (OperationType.SUM, ("first", "second"), None, 30.0),
        (OperationType.AVERAGE, ("first", "second"), None, 15.0),
        (OperationType.MINIMUM, ("first", "second"), None, 10.0),
        (OperationType.MAXIMUM, ("first", "second"), None, 20.0),
        (OperationType.RATIO, ("numerator", "denominator"), "%", 200.0),
        (OperationType.ROE, ("net_income", "equity"), "%", 200.0),
        (OperationType.ROA, ("net_income", "assets"), "%", 200.0),
        (OperationType.DEBT_TO_EQUITY, ("debt", "equity"), "%", 200.0),
        (OperationType.PROFIT_MARGIN, ("net_income", "revenue"), "%", 200.0),
    ],
)
def test_compile_supported_operations(
    operation: OperationType,
    names: tuple[str, str],
    output_unit: str | None,
    expected: float,
) -> None:
    frame = pd.DataFrame([[20, 10]])
    plan = ProgramPlan(
        operation=operation,
        inputs={
            names[0]: _reference("DOC|table_0", 0, 0, "20"),
            names[1]: _reference("DOC|table_0", 0, 1, "10"),
        },
        output_unit=output_unit,
    )
    compiled = compile_plan(plan, {"DOC|table_0": "df1"})

    assert execute_pandas_query(compiled.code, {"df1": frame}) == pytest.approx(expected)


def test_compile_rejects_unbound_table() -> None:
    plan = ProgramPlan(
        operation=OperationType.LOOKUP,
        inputs={"value": _reference("DOC|table_0", 0, 1, "10")},
    )

    with pytest.raises(InvalidProgramPlanError, match="unbound"):
        compile_plan(plan, {})
