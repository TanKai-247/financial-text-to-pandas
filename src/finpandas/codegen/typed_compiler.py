"""Compile validated Typed Calculation IR through the constrained compiler."""

from __future__ import annotations

from collections import defaultdict

from finpandas.codegen.compiler import (
    CompiledProgram,
    _emit_cell_load,
    _unit_multiplier,
    compile_plan,
)
from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import (
    CompoundProgramPlan,
    ProgramPlan,
    SelectionCandidate,
    SelectionStage,
    TargetStage,
)
from finpandas.domain.retrieval import CellReference
from finpandas.planning.typed_ir import (
    OperandRole,
    PlanValidator,
    TypedCalculationIR,
    TypedOperation,
)


def _direct_plan(ir: TypedCalculationIR) -> ProgramPlan:
    operation_map = {
        TypedOperation.LOOKUP: OperationType.LOOKUP,
        TypedOperation.DIFFERENCE: OperationType.DIFFERENCE,
        TypedOperation.SUM: OperationType.SUM,
        TypedOperation.AVERAGE: OperationType.AVERAGE,
        TypedOperation.RATIO: OperationType.RATIO,
        TypedOperation.AVERAGE_OF_RATIOS: OperationType.AVERAGE_OF_RATIOS,
        TypedOperation.GROWTH: OperationType.GROWTH_RATE,
        TypedOperation.ARGMAX: OperationType.ARGMAX_PERIOD,
        TypedOperation.ARGMIN: OperationType.ARGMIN_PERIOD,
        TypedOperation.MAXIMUM: OperationType.MAXIMUM,
        TypedOperation.MINIMUM: OperationType.MINIMUM,
    }
    operation = operation_map.get(ir.operation)
    if operation is None and ir.operation == TypedOperation.FINANCIAL_FORMULA:
        formula = str(ir.parameters.get("formula_operator") or "")
        operation = {
            "division": OperationType.RATIO,
            "profit_margin": OperationType.PROFIT_MARGIN,
            "return_on_average_equity": OperationType.RETURN_ON_AVERAGE_EQUITY,
            "debt_to_equity": OperationType.DEBT_TO_EQUITY,
        }.get(formula)
    if operation is None:
        raise InvalidProgramPlanError(f"Typed operation is not scalar: {ir.operation}")

    inputs: dict[str, object] = {}
    role_names = {
        OperandRole.VALUE: "value",
        OperandRole.NUMERATOR: "numerator",
        OperandRole.DENOMINATOR: "denominator",
        OperandRole.CURRENT: "current",
        OperandRole.PREVIOUS: "prior",
        OperandRole.LHS: "left",
        OperandRole.RHS: "right",
        OperandRole.SELECTOR: "value",
        OperandRole.TARGET: "value",
        OperandRole.INTERMEDIATE: "intermediate",
        OperandRole.FINAL: "final",
    }
    repeated: defaultdict[str, int] = defaultdict(int)
    for operand in ir.operands:
        if ir.operation == TypedOperation.AVERAGE_OF_RATIOS:
            suffix = operand.ticker or str(operand.period.year or operand.key)
            name = f"{role_names[operand.role]}_{suffix}"
        elif ir.operation in {
            TypedOperation.SUM,
            TypedOperation.AVERAGE,
            TypedOperation.MAXIMUM,
            TypedOperation.MINIMUM,
            TypedOperation.ARGMAX,
            TypedOperation.ARGMIN,
        }:
            name = f"value_{len(inputs)}"
        else:
            base = role_names[operand.role]
            index = repeated[base]
            repeated[base] += 1
            name = base if index == 0 else f"{base}_{index}"
        inputs[name] = operand.reference
    return ProgramPlan(
        operation=operation,
        inputs=inputs,  # type: ignore[arg-type]
        output_unit=ir.output_unit,
        parameters=dict(ir.parameters),
        metadata={"typed_ir": True},
    )


def _compound_plan(ir: TypedCalculationIR) -> CompoundProgramPlan:
    selectors: defaultdict[str, dict[str, object]] = defaultdict(dict)
    targets: defaultdict[str, dict[str, object]] = defaultdict(dict)
    for operand in ir.operands:
        key = str(operand.period.year or operand.ticker or operand.key)
        if operand.role == OperandRole.SELECTOR:
            selectors[key]["value"] = operand.reference
        elif operand.role == OperandRole.TARGET:
            targets[key]["value"] = operand.reference
    if set(selectors) != set(targets):
        raise InvalidProgramPlanError("Typed compound selector/target keys differ.")
    direction = str(ir.parameters.get("selection_direction") or "argmax")
    axis = str(ir.parameters.get("selection_axis") or "year")
    return CompoundProgramPlan(
        selection=SelectionStage(
            axis=axis,  # type: ignore[arg-type]
            operation=direction,  # type: ignore[arg-type]
            candidates=tuple(
                SelectionCandidate(key=key, inputs=values)  # type: ignore[arg-type]
                for key, values in selectors.items()
            ),
        ),
        target=TargetStage(
            operation="lookup",
            inputs_by_key=dict(targets),  # type: ignore[arg-type]
        ),
        output_unit=ir.output_unit,
    )


def _filter_ratio_then_sum(
    ir: TypedCalculationIR, bindings: dict[str, str]
) -> CompiledProgram:
    """Compile an explicit per-entity ratio filter followed by a monetary sum."""
    grouped: defaultdict[str, dict[OperandRole, CellReference]] = defaultdict(dict)
    for operand in ir.operands:
        if not operand.ticker:
            raise InvalidProgramPlanError("Formula operand has no ticker.")
        if operand.role in grouped[operand.ticker]:
            raise InvalidProgramPlanError(
                f"Duplicate {operand.role.value} for ticker {operand.ticker}."
            )
        grouped[operand.ticker][operand.role] = operand.reference

    threshold = float(ir.parameters["threshold"])
    lines: list[str] = []
    used_variables: list[str] = []
    used_tables: list[str] = []
    included: list[str] = []
    index = 0
    for ticker in sorted(grouped):
        values = grouped[ticker]
        if set(values) != {OperandRole.NUMERATOR, OperandRole.DENOMINATOR}:
            raise InvalidProgramPlanError(f"Incomplete formula components for {ticker}.")
        numerator_reference = values[OperandRole.NUMERATOR]
        denominator_reference = values[OperandRole.DENOMINATOR]
        numerator, variable = _emit_cell_load(
            lines,
            index=index,
            name=f"numerator_{ticker}",
            reference=numerator_reference,
            bindings=bindings,
        )
        index += 1
        used_variables.append(variable)
        used_tables.append(numerator_reference.table_id)
        denominator, variable = _emit_cell_load(
            lines,
            index=index,
            name=f"denominator_{ticker}",
            reference=denominator_reference,
            bindings=bindings,
        )
        index += 1
        used_variables.append(variable)
        used_tables.append(denominator_reference.table_id)
        included.append(
            f"({denominator} if {denominator} != 0.0 "
            f"and ({numerator} / {denominator}) > {threshold!r} else 0.0)"
        )

    expression = " + ".join(included) if included else "0.0"
    if ir.output_unit:
        expression = f"({expression}) / {_unit_multiplier(ir.output_unit)!r}"
    lines.append(f"result = float({expression})")
    return CompiledProgram(
        code="\n".join(lines),
        variables=tuple(dict.fromkeys(used_variables)),
        table_ids=tuple(dict.fromkeys(used_tables)),
    )

def compile_typed_ir(ir: TypedCalculationIR, bindings: dict[str, str]) -> CompiledProgram:
    """Validate first, then lower Typed IR to the audited Pandas compiler."""
    validation = PlanValidator().validate(ir)
    if not validation.valid:
        raise InvalidProgramPlanError(f"Invalid Typed IR: {list(validation.errors)}")
    if (
        ir.operation == TypedOperation.FINANCIAL_FORMULA
        and ir.parameters.get("formula_operator") == "filter_ratio_then_sum"
    ):
        return _filter_ratio_then_sum(ir, bindings)
    plan = _compound_plan(ir) if ir.operation == TypedOperation.COMPOUND else _direct_plan(ir)
    return compile_plan(plan, bindings)


