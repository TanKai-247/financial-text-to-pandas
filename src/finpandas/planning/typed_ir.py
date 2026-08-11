"""Typed calculation representation and semantic validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any

from finpandas.domain.retrieval import CellReference
from finpandas.query_understanding import fold_text


class TypedOperation(StrEnum):
    LOOKUP = "lookup"
    DIFFERENCE = "difference"
    SUM = "sum"
    AVERAGE = "average"
    RATIO = "ratio"
    AVERAGE_OF_RATIOS = "average_of_ratios"
    GROWTH = "growth"
    ARGMAX = "argmax"
    ARGMIN = "argmin"
    MAXIMUM = "maximum"
    MINIMUM = "minimum"
    FINANCIAL_FORMULA = "financial_formula"
    COMPOUND = "compound"


class OperandRole(StrEnum):
    VALUE = "value"
    NUMERATOR = "numerator"
    DENOMINATOR = "denominator"
    SELECTOR = "selector"
    TARGET = "target"
    CURRENT = "current"
    PREVIOUS = "previous"
    LHS = "lhs"
    RHS = "rhs"
    INTERMEDIATE = "intermediate"
    FINAL = "final"


class Dimension(StrEnum):
    MONEY = "money"
    PERCENT = "percent"
    RATIO = "ratio"
    COUNT = "count"
    PERIOD = "period"
    UNKNOWN = "unknown"


class PeriodKind(StrEnum):
    EXACT = "exact"
    CURRENT = "current"
    PREVIOUS = "previous"
    RANGE = "range"
    SELECTED = "selected"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class PeriodSemantics:
    kind: PeriodKind
    year: int | None = None
    years: tuple[int, ...] = ()
    selected_by: str | None = None


@dataclass(frozen=True, slots=True)
class TypedOperand:
    key: str
    role: OperandRole
    metric: str
    reference: CellReference
    ticker: str | None = None
    period: PeriodSemantics = PeriodSemantics(PeriodKind.UNKNOWN)
    scope: str = "unknown"
    unit: str | None = None
    dimension: Dimension = Dimension.UNKNOWN
    confidence: float = 0.0


@dataclass(frozen=True, slots=True)
class DependencyStep:
    step_id: str
    operation: TypedOperation
    input_roles: tuple[OperandRole, ...]
    output_role: OperandRole
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class TypedCalculationIR:
    operation: TypedOperation
    operands: tuple[TypedOperand, ...]
    output_dimension: Dimension
    output_unit: str | None
    confidence: float
    period_semantics: PeriodSemantics = PeriodSemantics(PeriodKind.UNKNOWN)
    dependencies: tuple[DependencyStep, ...] = ()
    parameters: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ValidationResult:
    valid: bool
    errors: tuple[str, ...]


def canonical_unit(unit: str | None) -> tuple[Dimension, float]:
    """Return semantic dimension and multiplier to the canonical base unit."""
    if not unit:
        return Dimension.UNKNOWN, 1.0
    folded = fold_text(unit)
    if "%" in unit or "phan tram" in folded:
        return Dimension.PERCENT, 0.01
    if any(token in folded for token in ("lan", "ratio")):
        return Dimension.RATIO, 1.0
    if any(token in folded for token in ("co phieu", "count", "so luong")):
        return Dimension.COUNT, 1.0
    if "nghin ty" in folded or "ngan ty" in folded:
        return Dimension.MONEY, 1_000_000_000_000.0
    if "tram ty" in folded:
        return Dimension.MONEY, 100_000_000_000.0
    if "ty" in folded:
        return Dimension.MONEY, 1_000_000_000.0
    if "trieu" in folded:
        return Dimension.MONEY, 1_000_000.0
    if "nghin" in folded or "ngan" in folded:
        return Dimension.MONEY, 1_000.0
    if "dong" in folded or "vnd" in folded:
        return Dimension.MONEY, 1.0
    return Dimension.UNKNOWN, 1.0


def expand_period_range(text: str, explicit_years: tuple[int, ...]) -> tuple[int, ...]:
    """Expand a true textual interval while preserving explicit year lists."""
    if len(explicit_years) != 2:
        return tuple(dict.fromkeys(explicit_years))
    folded = fold_text(text)
    start, end = explicit_years
    interval_markers = (f"tu {start} den {end}", f"giai doan {start}-{end}")
    if any(marker in folded for marker in interval_markers) and start <= end:
        return tuple(range(start, end + 1))
    return tuple(dict.fromkeys(explicit_years))


class PlanValidator:
    """Reject incomplete or dimensionally inconsistent typed plans."""

    def validate(self, plan: TypedCalculationIR) -> ValidationResult:
        errors: list[str] = []
        roles = [operand.role for operand in plan.operands]
        required: dict[TypedOperation, set[OperandRole]] = {
            TypedOperation.LOOKUP: {OperandRole.VALUE},
            TypedOperation.DIFFERENCE: {OperandRole.LHS, OperandRole.RHS},
            TypedOperation.RATIO: {OperandRole.NUMERATOR, OperandRole.DENOMINATOR},
            TypedOperation.GROWTH: {OperandRole.CURRENT, OperandRole.PREVIOUS},
        }
        missing = required.get(plan.operation, set()) - set(roles)
        if missing:
            errors.append(f"missing_roles:{','.join(sorted(role.value for role in missing))}")
        if not plan.operands:
            errors.append("missing_operands")

        if plan.operation in {TypedOperation.RATIO, TypedOperation.AVERAGE_OF_RATIOS}:
            monetary = {
                operand.dimension
                for operand in plan.operands
                if operand.role in {OperandRole.NUMERATOR, OperandRole.DENOMINATOR}
            }
            if monetary - {Dimension.MONEY, Dimension.UNKNOWN}:
                errors.append("ratio_operand_dimension_mismatch")
            if plan.output_dimension not in {Dimension.RATIO, Dimension.PERCENT}:
                errors.append("ratio_output_must_be_dimensionless")

        if plan.operation == TypedOperation.DIFFERENCE:
            dimensions = {operand.dimension for operand in plan.operands}
            known = dimensions - {Dimension.UNKNOWN}
            if len(known) > 1:
                errors.append("difference_operand_dimension_mismatch")
            if known and plan.output_dimension not in known:
                errors.append("difference_output_dimension_mismatch")

        if plan.operation in {TypedOperation.ARGMAX, TypedOperation.ARGMIN}:
            if OperandRole.SELECTOR not in roles:
                errors.append("selector_not_resolved")
            if plan.output_dimension == Dimension.PERIOD and not all(
                operand.period.year is not None for operand in plan.operands
            ):
                errors.append("selector_period_missing")

        if plan.operation == TypedOperation.COMPOUND:
            step_ids = {step.step_id for step in plan.dependencies}
            if not step_ids:
                errors.append("compound_dependencies_missing")
            for step in plan.dependencies:
                if not set(step.depends_on) <= step_ids:
                    errors.append(f"unknown_dependency:{step.step_id}")
            if OperandRole.SELECTOR not in roles or OperandRole.TARGET not in roles:
                errors.append("compound_selector_target_missing")

        if (
            plan.operation == TypedOperation.FINANCIAL_FORMULA
            and plan.parameters.get("formula_operator") == "filter_ratio_then_sum"
        ):
            tickers = {operand.ticker for operand in plan.operands if operand.ticker}
            if not tickers:
                errors.append("formula_tickers_missing")
            for ticker in sorted(tickers):
                ticker_roles = {
                    operand.role for operand in plan.operands if operand.ticker == ticker
                }
                if ticker_roles != {OperandRole.NUMERATOR, OperandRole.DENOMINATOR}:
                    errors.append(f"formula_components_incomplete:{ticker}")
            if plan.output_dimension != Dimension.MONEY:
                errors.append("formula_output_must_be_money")
            if not plan.dependencies:
                errors.append("formula_dependencies_missing")

        if plan.period_semantics.kind == PeriodKind.RANGE:
            operand_years = {operand.period.year for operand in plan.operands}
            missing_years = set(plan.period_semantics.years) - operand_years
            if missing_years:
                errors.append(f"range_periods_missing:{sorted(missing_years)}")

        if plan.output_unit == "%" and plan.output_dimension not in {
            Dimension.PERCENT,
            Dimension.RATIO,
        }:
            errors.append("percent_output_dimension_mismatch")
        if plan.output_dimension == Dimension.MONEY and canonical_unit(plan.output_unit)[0] in {
            Dimension.PERCENT,
            Dimension.RATIO,
        }:
            errors.append("monetary_output_unit_mismatch")
        return ValidationResult(not errors, tuple(errors))

