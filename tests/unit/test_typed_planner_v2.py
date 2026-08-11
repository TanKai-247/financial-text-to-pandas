from __future__ import annotations

from pathlib import Path

import pandas as pd

from finpandas.codegen.typed_compiler import compile_typed_ir
from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import QueryIntent, Question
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
    expand_period_range,
)
from finpandas.planning.typed_planner import build_typed_calculation_ir
from finpandas.query_understanding import MetricRequirement
from finpandas.retrieval.coverage import EvidenceSlot
from finpandas.schema_linking import LinkCandidate, MultiTableLinkResult, SlotLinkResult
from finpandas.submission import execute_pandas_query


def _reference(table: str, value: float, *, period: int = 2022, unit: str = "VND") -> CellReference:
    return CellReference(
        table_id=table,
        row_label="metric",
        column_label=str(period),
        raw_value=str(value),
        normalized_value=value,
        row_index=0,
        column_index=0,
        unit=unit,
        period=str(period),
    )


def _operand(
    role: OperandRole,
    value: float,
    *,
    table: str,
    period: int = 2022,
    ticker: str | None = "AAA",
    dimension: Dimension = Dimension.MONEY,
) -> TypedOperand:
    reference = _reference(table, value, period=period)
    return TypedOperand(
        key=f"{role}:{ticker}:{period}",
        role=role,
        metric=role.value,
        reference=reference,
        ticker=ticker,
        period=PeriodSemantics(PeriodKind.EXACT, year=period),
        unit=reference.unit,
        dimension=dimension,
        confidence=0.9,
    )


def test_ratio_cannot_have_monetary_output_dimension() -> None:
    ir = TypedCalculationIR(
        TypedOperation.RATIO,
        (
            _operand(OperandRole.NUMERATOR, 50, table="num"),
            _operand(OperandRole.DENOMINATOR, 200, table="den"),
        ),
        Dimension.MONEY,
        "VND",
        0.9,
    )

    result = PlanValidator().validate(ir)

    assert result.valid is False
    assert "ratio_output_must_be_dimensionless" in result.errors


def test_difference_preserves_monetary_dimension() -> None:
    ir = TypedCalculationIR(
        TypedOperation.DIFFERENCE,
        (
            _operand(OperandRole.LHS, 200, table="left"),
            _operand(OperandRole.RHS, 50, table="right"),
        ),
        Dimension.MONEY,
        "VND",
        0.9,
    )

    assert PlanValidator().validate(ir).valid is True


def test_percent_conversion_and_numerator_denominator_order() -> None:
    numerator = _operand(OperandRole.NUMERATOR, 50, table="num")
    denominator = _operand(OperandRole.DENOMINATOR, 200, table="den")
    ir = TypedCalculationIR(
        TypedOperation.RATIO,
        (numerator, denominator),
        Dimension.PERCENT,
        "%",
        0.9,
    )
    program = compile_typed_ir(ir, {"num": "df1", "den": "df2"})

    answer = execute_pandas_query(
        program.code,
        {"df1": pd.DataFrame([[50]]), "df2": pd.DataFrame([[200]])},
    )

    assert answer == 25.0


def test_selector_and_target_are_separate_and_selected_period_flows_to_target() -> None:
    operands = (
        _operand(OperandRole.SELECTOR, 10, table="s1", period=2021),
        _operand(OperandRole.TARGET, 100, table="t1", period=2021),
        _operand(OperandRole.SELECTOR, 20, table="s2", period=2022),
        _operand(OperandRole.TARGET, 300, table="t2", period=2022),
    )
    dependencies = (
        DependencyStep(
            "select",
            TypedOperation.ARGMAX,
            (OperandRole.SELECTOR,),
            OperandRole.INTERMEDIATE,
        ),
        DependencyStep(
            "target",
            TypedOperation.LOOKUP,
            (OperandRole.TARGET,),
            OperandRole.FINAL,
            depends_on=("select",),
        ),
    )
    ir = TypedCalculationIR(
        TypedOperation.COMPOUND,
        operands,
        Dimension.MONEY,
        "VND",
        0.9,
        dependencies=dependencies,
        parameters={"selection_axis": "year", "selection_direction": "argmax"},
    )
    bindings = {
        operand.reference.table_id: f"df{index}" for index, operand in enumerate(operands, 1)
    }
    frames = {
        variable: pd.DataFrame([[operand.reference.normalized_value]])
        for operand, variable in zip(operands, bindings.values(), strict=True)
    }

    program = compile_typed_ir(ir, bindings)
    answer = execute_pandas_query(program.code, frames)

    assert {operand.role for operand in ir.operands} >= {
        OperandRole.SELECTOR,
        OperandRole.TARGET,
    }
    assert ir.dependencies[1].depends_on == ("select",)
    assert answer == 300.0


def test_year_range_expands_every_period() -> None:
    assert expand_period_range("Trong giai doan 2016-2020", (2016, 2020)) == (
        2016,
        2017,
        2018,
        2019,
        2020,
    )


def test_invalid_typed_plan_falls_back_to_champion() -> None:
    question = Question(1, "Ty le loi nhuan tren doanh thu nam 2022 la bao nhieu?")
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2022"],
        operation=OperationType.RATIO,
        output_unit="%",
    )
    slot = EvidenceSlot(
        "numerator",
        "AAA",
        2022,
        ReportScope.UNKNOWN,
        MetricRequirement("numerator", "loi nhuan"),
    )
    candidate = LinkCandidate(_reference("table", 50), 0.9, 0.9, 0.9, 0.9)
    links = MultiTableLinkResult((SlotLinkResult(slot, (candidate,)),))

    decision = build_typed_calculation_ir(question, intent, links)

    assert decision.activated is False
    assert decision.fallback_used is True
    assert decision.validation.valid is False


def test_production_typed_planner_does_not_read_gold_or_evaluation_data() -> None:
    paths = (
        Path("src/finpandas/planning/typed_ir.py"),
        Path("src/finpandas/planning/typed_planner.py"),
        Path("src/finpandas/codegen/typed_compiler.py"),
    )
    source = "\n".join(path.read_text(encoding="utf-8") for path in paths).casefold()

    assert "finpandas.evaluation" not in source
    assert "gold_answer" not in source
    assert "question.id" not in source
    assert "qid" not in source
