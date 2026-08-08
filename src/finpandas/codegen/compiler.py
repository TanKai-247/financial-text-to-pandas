"""Compile validated financial plans into a small, auditable Pandas subset."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.exceptions import InvalidProgramPlanError
from finpandas.domain.planning import CompoundProgramPlan, ProgramPlan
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
    if "nghin ty" in folded or "ngan ty" in folded or "1000000000000" in folded or "1.000.000.000.000" in folded:
        return 1_000_000_000_000.0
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
        expression = f"{values['left']} - {values['right']}"
        if plan.parameters.get("absolute") is True:
            expression = f"abs({expression})"
        return expression, True
    if operation == OperationType.GROWTH_RATE:
        _required_inputs(plan, {"current", "prior"})
        expression = f"({values['current']} - {values['prior']}) / abs({values['prior']})"
        return expression, False
    if operation == OperationType.RATIO:
        _required_inputs(plan, {"numerator", "denominator"})
        return f"{values['numerator']} / {values['denominator']}", False
    if operation == OperationType.AVERAGE_OF_RATIOS:
        numerators = {
            name.removeprefix("numerator_"): expression
            for name, expression in values.items()
            if name.startswith("numerator_")
        }
        denominators = {
            name.removeprefix("denominator_"): expression
            for name, expression in values.items()
            if name.startswith("denominator_")
        }
        if not numerators or set(numerators) != set(denominators):
            raise InvalidProgramPlanError(
                "average_of_ratios requires paired ticker inputs."
            )
        ratios = [
            f"({numerators[key]} / {denominators[key]})"
            for key in numerators
        ]
        return f"({' + '.join(ratios)}) / {len(ratios)}", False
    if operation == OperationType.SUM:
        return " + ".join(values.values()), True
    if operation == OperationType.AVERAGE:
        return f"({' + '.join(values.values())}) / {len(values)}", True
    if operation == OperationType.MINIMUM:
        return f"min({', '.join(values.values())})", True
    if operation == OperationType.MAXIMUM:
        return f"max({', '.join(values.values())})", True
    if operation in {OperationType.ARGMAX_PERIOD, OperationType.ARGMIN_PERIOD}:
        periods = []
        for name in values:
            p = plan.inputs[name].period
            periods.append(p if p else "0")
        periods_arr = "[" + ", ".join(f"float('{p}')" if str(p).replace('.','',1).isdigit() else f"'{p}'" for p in periods) + "]"
        values_arr = "[" + ", ".join(values.values()) + "]"
        func = "idxmax" if operation == OperationType.ARGMAX_PERIOD else "idxmin"
        return f"float(pd.Series({values_arr}, index={periods_arr}).{func}())", False
    if operation in {OperationType.ROE, OperationType.ROA, OperationType.RETURN_ON_AVERAGE_EQUITY}:
        _required_inputs(plan, {"net_income"})
        denominator_name = "equity" if operation in {OperationType.ROE, OperationType.RETURN_ON_AVERAGE_EQUITY} else "assets"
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


def _emit_cell_load(
    lines: list[str],
    *,
    index: int,
    name: str,
    reference: CellReference,
    bindings: dict[str, str],
) -> tuple[str, str]:
    variable = _validate_reference(name, reference, bindings)

    local = f"value_{index}"
    text = f"text_{index}"
    sign = f"sign_{index}"
    clean = f"clean_{index}"

    coordinate = (
        f"{variable}.iloc["
        f"{reference.row_index}, {reference.column_index}"
        f"]"
    )

    lines.extend(
        [
            f"{text} = str({coordinate}).strip()",
            (
                f'{sign} = -1.0 if '
                f'{text}.startswith("(") and {text}.endswith(")") '
                f"else 1.0"
            ),
            (
                f'{clean} = {text}.strip("()")'
                f'.replace("%", "").replace(" ", "")'
            ),
            f'if "," in {clean} and "." in {clean}:',
            (
                f"    {clean} = "
                f'{clean}.replace(".", "").replace(",", ".") '
                f'if {clean}.rfind(",") > {clean}.rfind(".") '
                f'else {clean}.replace(",", "")'
            ),
            (
                f'elif {clean}.count(".") > 1 '
                f'or {clean}.count(",") > 1:'
            ),
            (
                f'    {clean} = {clean}'
                f'.replace(".", "").replace(",", "")'
            ),
            f'elif "." in {clean} or "," in {clean}:',
            f'    _mark = "." if "." in {clean} else ","',
            f"    _left, _right = {clean}.rsplit(_mark, 1)",
            (
                f"    {clean} = _left + _right "
                f'if len(_right) == 3 else _left + "." + _right'
            ),
            (
                f"{local} = 0.0 if not {clean} "
                f'or {text}.lower() in '
                f'("-", "\\u2013", "\\u2014", "nil", "", "n/a", "na") '
                f"else {sign} * float({clean}) "
                f"* {_unit_multiplier(reference.unit)!r}"
            ),
        ]
    )

    return local, variable


def _operation_name(operation: object) -> str:
    value = getattr(operation, "value", operation)
    return str(value)


def _named_group(
    values: dict[str, str],
    prefix: str,
) -> list[str]:
    return [
        expression
        for name, expression in values.items()
        if name == prefix or name.startswith(f"{prefix}_")
    ]


def _selection_expression(
    operation: str,
    values: dict[str, str],
) -> str:
    if operation in {"argmax", "argmin"}:
        if len(values) != 1:
            raise InvalidProgramPlanError(
                f"{operation} requires one input per candidate."
            )
        return next(iter(values.values()))

    if operation == "argmax_growth":
        current = _named_group(values, "current")
        prior = _named_group(values, "prior")

        if not current or not prior:
            raise InvalidProgramPlanError(
                "argmax_growth requires current and prior inputs."
            )

        current_expression = " + ".join(current)
        prior_expression = " + ".join(prior)

        return (
            f"(({current_expression}) - ({prior_expression})) "
            f"/ abs(({prior_expression}))"
        )

    raise InvalidProgramPlanError(
        f"Unsupported compound selection operation: {operation}"
    )


def _target_expression(
    operation: str,
    values: dict[str, str],
    combine: str | None,
) -> tuple[str, bool]:
    if operation == "lookup":
        if len(values) != 1:
            raise InvalidProgramPlanError(
                "Compound lookup requires exactly one input."
            )
        return next(iter(values.values())), True

    if operation == "sum":
        if not values:
            raise InvalidProgramPlanError(
                "Compound sum requires inputs."
            )
        return " + ".join(values.values()), True

    if operation == "average":
        if not values:
            raise InvalidProgramPlanError(
                "Compound average requires inputs."
            )
        expression = " + ".join(values.values())
        return f"({expression}) / {len(values)}", True

    if operation == "difference":
        left = _named_group(values, "left")
        right = _named_group(values, "right")

        if not left or not right:
            raise InvalidProgramPlanError(
                "Compound difference requires left and right."
            )

        return (
            f"({' + '.join(left)}) - ({' + '.join(right)})",
            True,
        )

    if operation == "growth_rate":
        current = _named_group(values, "current")
        prior = _named_group(values, "prior")

        if not current or not prior:
            raise InvalidProgramPlanError(
                "Compound growth requires current and prior."
            )

        if combine not in {None, "sum"}:
            raise InvalidProgramPlanError(
                f"Unsupported target combine: {combine}"
            )

        current_expression = " + ".join(current)
        prior_expression = " + ".join(prior)

        return (
            f"(({current_expression}) - ({prior_expression})) "
            f"/ abs(({prior_expression}))",
            False,
        )

    raise InvalidProgramPlanError(
        f"Unsupported compound target operation: {operation}"
    )


def _compile_compound_plan(
    plan: CompoundProgramPlan,
    bindings: dict[str, str],
) -> CompiledProgram:
    candidates = tuple(plan.selection.candidates)

    if not candidates:
        raise InvalidProgramPlanError(
            "Compound selection has no candidates."
        )

    candidate_keys = [candidate.key for candidate in candidates]

    if len(candidate_keys) != len(set(candidate_keys)):
        raise InvalidProgramPlanError(
            "Compound selection candidate keys must be unique."
        )

    target_keys = set(plan.target.inputs_by_key)

    if set(candidate_keys) != target_keys:
        raise InvalidProgramPlanError(
            "Selection and target keys do not match."
        )

    lines: list[str] = []
    selection_values: dict[str, dict[str, str]] = {}
    target_values: dict[str, dict[str, str]] = {}

    used_variables: list[str] = []
    used_tables: list[str] = []
    cell_index = 0

    for candidate in candidates:
        candidate_values: dict[str, str] = {}

        for input_name, reference in candidate.inputs.items():
            flat_name = (
                f"selection__{candidate.key}__{input_name}"
            )

            local, variable = _emit_cell_load(
                lines,
                index=cell_index,
                name=flat_name,
                reference=reference,
                bindings=bindings,
            )
            cell_index += 1
            candidate_values[input_name] = local

            if variable not in used_variables:
                used_variables.append(variable)

            if reference.table_id not in used_tables:
                used_tables.append(reference.table_id)

        selection_values[candidate.key] = candidate_values

    for group_key, inputs in plan.target.inputs_by_key.items():
        group_values: dict[str, str] = {}

        for input_name, reference in inputs.items():
            flat_name = f"target__{group_key}__{input_name}"

            local, variable = _emit_cell_load(
                lines,
                index=cell_index,
                name=flat_name,
                reference=reference,
                bindings=bindings,
            )
            cell_index += 1
            group_values[input_name] = local

            if variable not in used_variables:
                used_variables.append(variable)

            if reference.table_id not in used_tables:
                used_tables.append(reference.table_id)

        target_values[group_key] = group_values

    selection_operation = _operation_name(
        plan.selection.operation
    )

    score_names: list[tuple[str, str]] = []

    for index, candidate in enumerate(candidates):
        score_name = f"selection_score_{index}"

        expression = _selection_expression(
            selection_operation,
            selection_values[candidate.key],
        )

        lines.append(f"{score_name} = float({expression})")
        score_names.append((candidate.key, score_name))

    first_key, first_score = score_names[0]

    lines.extend(
        [
            f"selected_key = {first_key!r}",
            f"selected_score = {first_score}",
        ]
    )

    comparison = (
        "<" if selection_operation == "argmin" else ">"
    )

    for key, score_name in score_names[1:]:
        lines.extend(
            [
                f"if {score_name} {comparison} selected_score:",
                f"    selected_key = {key!r}",
                f"    selected_score = {score_name}",
            ]
        )

    target_operation = _operation_name(
        plan.target.operation
    )

    target_expressions: list[tuple[str, str, bool]] = []

    for key in candidate_keys:
        expression, monetary = _target_expression(
            target_operation,
            target_values[key],
            plan.target.combine,
        )

        target_expressions.append(
            (key, expression, monetary)
        )

    monetary_flags = {
        monetary
        for _, _, monetary in target_expressions
    }

    if len(monetary_flags) != 1:
        raise InvalidProgramPlanError(
            "Compound target branches have inconsistent units."
        )

    monetary = next(iter(monetary_flags))

    first_key, first_expression, _ = target_expressions[0]

    lines.append(
        f"target_value = float({first_expression})"
    )

    for key, expression, _ in target_expressions[1:]:
        lines.extend(
            [
                f"if selected_key == {key!r}:",
                f"    target_value = float({expression})",
            ]
        )

    result_expression = "target_value"

    if monetary:
        result_expression = (
            f"({result_expression}) "
            f"/ {_unit_multiplier(plan.output_unit)!r}"
        )
    elif plan.output_unit == "%":
        result_expression = (
            f"({result_expression}) * 100.0"
        )

    lines.append(
        f"result = float({result_expression})"
    )

    return CompiledProgram(
        code="\n".join(lines),
        variables=tuple(used_variables),
        table_ids=tuple(used_tables),
    )


def _compile_direct_plan(
    plan: ProgramPlan,
    bindings: dict[str, str],
) -> CompiledProgram:
    lines: list[str] = []
    values: dict[str, str] = {}
    used_variables: list[str] = []
    used_tables: list[str] = []
    
    cell_index = 0
    for name, reference in plan.inputs.items():
        local, variable = _emit_cell_load(
            lines,
            index=cell_index,
            name=name,
            reference=reference,
            bindings=bindings,
        )
        cell_index += 1
        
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


def compile_plan(
    plan: ProgramPlan | CompoundProgramPlan,
    bindings: dict[str, str],
) -> CompiledProgram:
    if isinstance(plan, CompoundProgramPlan):
        return _compile_compound_plan(plan, bindings)

    return _compile_direct_plan(plan, bindings)
