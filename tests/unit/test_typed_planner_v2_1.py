from __future__ import annotations

from dataclasses import replace

import pandas as pd

from finpandas.codegen.typed_compiler import compile_typed_ir
from finpandas.domain.retrieval import CellReference
from finpandas.planning.typed_ir import (
    DependencyStep,
    Dimension,
    OperandRole,
    PeriodKind,
    PeriodSemantics,
    PlanValidator,
    TypedCalculationIR,
    TypedOperand,
    TypedOperation,
)
from finpandas.planning.typed_planner import _aggregate_operands_complete
from finpandas.submission import execute_pandas_query


def _operand(ticker: str, role: OperandRole, value: float, table: str) -> TypedOperand:
    reference = CellReference(
        table_id=table,
        row_label="Revenue",
        column_label="2022",
        raw_value=str(value),
        normalized_value=value,
        row_index=0,
        column_index=0,
        unit="VND",
        period="2022",
    )
    return TypedOperand(
        key=f"{ticker}:{role.value}",
        role=role,
        metric=reference.row_label,
        reference=reference,
        ticker=ticker,
        period=PeriodSemantics(PeriodKind.EXACT, year=2022),
        unit=reference.unit,
        dimension=Dimension.MONEY,
        confidence=0.9,
    )


def test_filter_ratio_then_sum_requires_complete_components() -> None:
    dependencies = (
        DependencyStep(
            "ratio",
            TypedOperation.RATIO,
            (OperandRole.NUMERATOR, OperandRole.DENOMINATOR),
            OperandRole.INTERMEDIATE,
        ),
    )
    ir = TypedCalculationIR(
        TypedOperation.FINANCIAL_FORMULA,
        (_operand("AAA", OperandRole.NUMERATOR, 20, "n"),),
        Dimension.MONEY,
        "VND",
        0.9,
        dependencies=dependencies,
        parameters={"formula_operator": "filter_ratio_then_sum", "threshold": 0.1},
    )

    result = PlanValidator().validate(ir)

    assert result.valid is False
    assert "formula_components_incomplete:AAA" in result.errors


def test_filter_ratio_then_sum_compiles_dependency_calculation() -> None:
    operands = (
        _operand("AAA", OperandRole.NUMERATOR, 20, "aaa_num"),
        _operand("AAA", OperandRole.DENOMINATOR, 100, "aaa_den"),
        _operand("BBB", OperandRole.NUMERATOR, 5, "bbb_num"),
        _operand("BBB", OperandRole.DENOMINATOR, 100, "bbb_den"),
    )
    dependencies = (
        DependencyStep(
            "ratio",
            TypedOperation.RATIO,
            (OperandRole.NUMERATOR, OperandRole.DENOMINATOR),
            OperandRole.INTERMEDIATE,
        ),
    )
    ir = TypedCalculationIR(
        TypedOperation.FINANCIAL_FORMULA,
        operands,
        Dimension.MONEY,
        "VND",
        0.9,
        dependencies=dependencies,
        parameters={"formula_operator": "filter_ratio_then_sum", "threshold": 0.1},
    )
    bindings = {operand.reference.table_id: f"df{i}" for i, operand in enumerate(operands)}
    frames = {
        bindings[operand.reference.table_id]: pd.DataFrame([[operand.reference.normalized_value]])
        for operand in operands
    }

    program = compile_typed_ir(ir, bindings)
    result = execute_pandas_query(program.code, frames)

    assert result == 100.0


def test_sum_average_guard_rejects_mixed_generic_and_specific_rows() -> None:
    generic = _operand("AAA", OperandRole.VALUE, 10, "a")
    specific = _operand("BBB", OperandRole.VALUE, 20, "b")
    generic = replace(generic, reference=replace(generic.reference, row_label="cong"))

    assert _aggregate_operands_complete(
        [generic, specific],
        type("Intent", (), {"tickers": ["AAA", "BBB"]})(),
        (2022,),
    ) is False
