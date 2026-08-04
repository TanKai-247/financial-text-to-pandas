"""Compile validated financial plans into a small, auditable Pandas subset."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import ProgramPlan
from finpandas.domain.retrieval import CellReference

VARIABLE_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True, slots=True)
class CompiledProgram:
    code: str
    variables: tuple[str, ...]
    table_ids: tuple[str, ...]


def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(character for character in normalized if not unicodedata.combining(character))


def _unit_multiplier(unit: str | None) -> float:
    if unit is None:
        return 1.0
    folded = _fold(unit)
    if "%" in unit or "phan tram" in folded:
        return 1.0
    if "tram ty" in folded or "100.000.000.000" in folded or "100000000000" in folded:
        return 100_000_000_000.0
    if "ty" in folded or "1000000000" in folded or "1.000.000.000" in folded:
        return 1_000_000_000.0
    if "trieu" in folded or "1000000" in folded or "1.000.000" in folded:
        return 1_000_000.0
    if "nghin" in folded or "ngan" in folded or "1000" in folded or "1.000" in folded:
        return 1_000.0
    return 1.0


def _is_monetary(unit: str | None) -> bool:
    if unit is None:
        return False
    folded = _fold(unit)
    return "dong" in folded or "vnd" in folded


def _validate_reference(name: str, reference: CellReference, bindings: dict[str, str]) -> str:
    variable = bindings.get(reference.table_id)
    if variable is None:
        raise InvalidProgramPlanError(
            f"Input {name!r} references unbound table {reference.table_id!r}."
        )
    if not VARIABLE_PATTERN.fullmatch(variable):
        raise InvalidProgramPlanError(f"Invalid DataFrame variable: {variable!r}")
    if reference.row_index is None or reference.column_index is None:
        raise InvalidProgramPlanError(f"Input {name!r} has no cell coordinates.")
    if not isinstance(reference.normalized_value, (int, float)):
        raise InvalidProgramPlanError(f"Input {name!r} is not numeric.")
    return variable


def _required_inputs(plan: ProgramPlan, names: set[str]) -> None:
    missing = names - set(plan.inputs)
    if missing:
        raise InvalidProgramPlanError(
            f"Operation {plan.operation.value} is missing inputs: {sorted(missing)}"
        )


def _calculation(plan: ProgramPlan, values: dict[str, str]) -> tuple[str, bool]:
    operation = plan.operation
    if operation == OperationType.LOOKUP:
        if len(values) != 1:
            raise InvalidProgramPlanError("lookup requires exactly one input.")
        return next(iter(values.values())), True
    if operation == OperationType.DIFFERENCE:
        _required_inputs(plan, {"left", "right"})
        return f"{values['left']} - {values['right']}", True
    if operation == OperationType.GROWTH_RATE:
        _required_inputs(plan, {"current", "prior"})
        expression = f"({values['current']} - {values['prior']}) / abs({values['prior']})"
        return expression, False
    if operation == OperationType.RATIO:
        _required_inputs(plan, {"numerator", "denominator"})
        return f"{values['numerator']} / {values['denominator']}", False
    if operation == OperationType.SUM:
        return " + ".join(values.values()), True
    if operation == OperationType.AVERAGE:
        return f"({' + '.join(values.values())}) / {len(values)}", True
    if operation == OperationType.MINIMUM:
        return f"min({', '.join(values.values())})", True
    if operation == OperationType.MAXIMUM:
        return f"max({', '.join(values.values())})", True
    if operation in {OperationType.ROE, OperationType.ROA}:
        _required_inputs(plan, {"net_income"})
        denominator_name = "equity" if operation == OperationType.ROE else "assets"
        current_name = f"{denominator_name}_current"
        prior_name = f"{denominator_name}_prior"
        if denominator_name in values:
            denominator = values[denominator_name]
        elif current_name in values and prior_name in values:
            denominator = f"({values[current_name]} + {values[prior_name]}) / 2"
        else:
            raise InvalidProgramPlanError(
                f"{operation.value} requires {denominator_name} or current/prior inputs."
            )
        return f"{values['net_income']} / ({denominator})", False
    if operation == OperationType.DEBT_TO_EQUITY:
        _required_inputs(plan, {"debt", "equity"})
        return f"{values['debt']} / {values['equity']}", False
    if operation == OperationType.PROFIT_MARGIN:
        _required_inputs(plan, {"net_income", "revenue"})
        return f"{values['net_income']} / {values['revenue']}", False
    raise InvalidProgramPlanError(f"Unsupported scalar operation: {operation.value}")


def compile_plan(plan: ProgramPlan, bindings: dict[str, str]) -> CompiledProgram:
    """Compile a ProgramPlan; generated code can only read bound cells and do arithmetic."""
    lines: list[str] = []
    values: dict[str, str] = {}
    used_variables: list[str] = []
    used_tables: list[str] = []
    for index, (name, reference) in enumerate(plan.inputs.items()):
        variable = _validate_reference(name, reference, bindings)
        local = f"value_{index}"
        text = f"text_{index}"
        sign = f"sign_{index}"
        clean = f"clean_{index}"
        coordinate = f"{variable}.iloc[{reference.row_index}, {reference.column_index}]"
        lines.extend(
            [
                f"{text} = str({coordinate}).strip()",
                f'{sign} = -1.0 if {text}.startswith("(") and {text}.endswith(")") else 1.0',
                f'{clean} = {text}.strip("()").replace("%", "").replace(" ", "")',
                f'if "," in {clean} and "." in {clean}:',
                f'    {clean} = {clean}.replace(".", "").replace(",", ".") if {clean}.rfind(",") > {clean}.rfind(".") else {clean}.replace(",", "")',
                f'elif {clean}.count(".") > 1 or {clean}.count(",") > 1:',
                f'    {clean} = {clean}.replace(".", "").replace(",", "")',
                f'elif "." in {clean} or "," in {clean}:',
                f'    _mark = "." if "." in {clean} else ","',
                f'    _left, _right = {clean}.rsplit(_mark, 1)',
                f'    {clean} = _left + _right if len(_right) == 3 else _left + "." + _right',
                f'{local} = 0.0 if not {clean} or {text}.lower() in ("-", "\\u2013", "\\u2014", "nil", "", "n/a", "na") else '
                f"{sign} * float({clean}) * {_unit_multiplier(reference.unit)!r}",
            ]
        )
        values[name] = local
        if variable not in used_variables:
            used_variables.append(variable)
        if reference.table_id not in used_tables:
            used_tables.append(reference.table_id)

    expression, monetary = _calculation(plan, values)
    if monetary:
        expression = f"({expression}) / {_unit_multiplier(plan.output_unit)!r}"
    elif plan.output_unit == "%":
        expression = f"({expression}) * 100.0"
    lines.append(f"result = float({expression})")
    return CompiledProgram(
        code="\n".join(lines),
        variables=tuple(used_variables),
        table_ids=tuple(used_tables),
    )
