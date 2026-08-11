"""Conservative production planner that emits Typed Calculation IR."""

from __future__ import annotations

import re
from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.planning import CompoundProgramPlan, ProgramPlan
from finpandas.domain.questions import QueryIntent, Question
from finpandas.planning.calculation import CalculationPlanResult, build_calculation_plan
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
    ValidationResult,
    canonical_unit,
    expand_period_range,
)
from finpandas.query_understanding import fold_text, fold_tokens
from finpandas.query_understanding.compound import parse_compound_intent
from finpandas.schema_linking import MultiTableLinkResult


@dataclass(frozen=True, slots=True)
class TypedPlannerDecision:
    ir: TypedCalculationIR | None
    validation: ValidationResult
    activated: bool
    fallback_used: bool
    reason: str
    champion_plan: CalculationPlanResult | None


def _role(name: str) -> OperandRole:
    normalized = name.removesuffix("_current").removesuffix("_prior")
    if name.endswith("_current") or name == "current":
        return OperandRole.CURRENT
    if name.endswith("_prior") or name == "prior":
        return OperandRole.PREVIOUS
    return {
        "numerator": OperandRole.NUMERATOR,
        "denominator": OperandRole.DENOMINATOR,
        "left": OperandRole.LHS,
        "right": OperandRole.RHS,
        "selection": OperandRole.SELECTOR,
        "target": OperandRole.TARGET,
        "value": OperandRole.VALUE,
    }.get(normalized, OperandRole.VALUE)


def _semantic_operation(question: Question, intent: QueryIntent) -> TypedOperation:
    folded = fold_text(question.text)
    if "trung binh" in folded and any(
        marker in folded for marker in ("ty trong", "ty le", "ty so")
    ):
        return TypedOperation.AVERAGE_OF_RATIOS
    if intent.operation in {
        OperationType.ROE,
        OperationType.ROA,
        OperationType.DEBT_TO_EQUITY,
        OperationType.PROFIT_MARGIN,
        OperationType.RETURN_ON_AVERAGE_EQUITY,
    }:
        return TypedOperation.FINANCIAL_FORMULA
    if (
        len(intent.tickers) > 1
        and any(marker in folded for marker in ("tong gia tri", "tong cua"))
        and not any(marker in folded for marker in ("tru", "lon hon", "chenh lech giua"))
    ):
        return TypedOperation.SUM
    maximum = any(marker in folded for marker in ("lon nhat", "cao nhat"))
    minimum = any(marker in folded for marker in ("nho nhat", "thap nhat"))
    asks_period = any(marker in folded for marker in ("nam nao", "moc nao", "thoi diem nao"))
    if maximum:
        return TypedOperation.ARGMAX if asks_period else TypedOperation.MAXIMUM
    if minimum:
        return TypedOperation.ARGMIN if asks_period else TypedOperation.MINIMUM
    return {
        OperationType.LOOKUP: TypedOperation.LOOKUP,
        OperationType.DIFFERENCE: TypedOperation.DIFFERENCE,
        OperationType.SUM: TypedOperation.SUM,
        OperationType.AVERAGE: TypedOperation.AVERAGE,
        OperationType.RATIO: TypedOperation.RATIO,
        OperationType.AVERAGE_OF_RATIOS: TypedOperation.AVERAGE_OF_RATIOS,
        OperationType.GROWTH_RATE: TypedOperation.GROWTH,
        OperationType.ARGMAX_PERIOD: TypedOperation.ARGMAX,
        OperationType.ARGMIN_PERIOD: TypedOperation.ARGMIN,
        OperationType.MAXIMUM: TypedOperation.MAXIMUM,
        OperationType.MINIMUM: TypedOperation.MINIMUM,
    }.get(intent.operation, TypedOperation.LOOKUP)


def _output_dimension(operation: TypedOperation, output_unit: str | None) -> Dimension:
    if operation in {TypedOperation.ARGMAX, TypedOperation.ARGMIN}:
        return Dimension.PERIOD
    if operation in {
        TypedOperation.RATIO,
        TypedOperation.AVERAGE_OF_RATIOS,
        TypedOperation.GROWTH,
    }:
        return Dimension.PERCENT if output_unit == "%" else Dimension.RATIO
    requested, _scale = canonical_unit(output_unit)
    return requested if requested != Dimension.UNKNOWN else Dimension.MONEY


def _operand_role(operation: TypedOperation, requirement_name: str, stage: str) -> OperandRole:
    if stage == "selection":
        return OperandRole.SELECTOR
    if stage == "target":
        return OperandRole.TARGET
    if operation in {TypedOperation.ARGMAX, TypedOperation.ARGMIN}:
        return OperandRole.SELECTOR
    if operation == TypedOperation.FINANCIAL_FORMULA:
        if requirement_name in {"net_income", "debt"}:
            return OperandRole.NUMERATOR
        if requirement_name in {"revenue", "equity", "assets"}:
            return OperandRole.DENOMINATOR
    return _role(requirement_name)


def _formula_operator(operation: OperationType) -> str:
    return {
        OperationType.PROFIT_MARGIN: "profit_margin",
        OperationType.RETURN_ON_AVERAGE_EQUITY: "return_on_average_equity",
        OperationType.ROE: "return_on_average_equity",
        OperationType.DEBT_TO_EQUITY: "debt_to_equity",
        OperationType.RATIO: "division",
    }.get(operation, operation.value)


def _year(reference: object) -> int | None:
    period = str(getattr(reference, "period", "") or "")
    match = re.search(r"\b(?:19|20)\d{2}\b", period)
    return int(match.group()) if match else None


def _champion_operands(champion: CalculationPlanResult) -> list[TypedOperand]:
    if not isinstance(champion.plan, ProgramPlan):
        return []
    operands = []
    for key, reference in champion.plan.inputs.items():
        dimension, _scale = canonical_unit(reference.unit)
        operands.append(
            TypedOperand(
                key=f"champion:{key}",
                role=_role(key),
                metric=str(reference.metric_id or reference.row_label),
                reference=reference,
                ticker=str(reference.metadata.get("ticker") or "") or None,
                period=PeriodSemantics(PeriodKind.EXACT, year=_year(reference)),
                scope=str(reference.metadata.get("scope") or "unknown"),
                unit=reference.unit,
                dimension=dimension,
                confidence=float(reference.confidence or champion.minimum_confidence),
            )
        )
    return operands


def _simple_compound_target(metric: str | None) -> bool:
    folded = fold_text(metric or "")
    formula_markers = ("ty le", "thay doi", "bao nhieu %", " chia ", " tren ")
    return bool(folded) and not any(marker in f" {folded} " for marker in formula_markers)


def _compound_operands(champion: CalculationPlanResult) -> list[TypedOperand]:
    if not isinstance(champion.plan, CompoundProgramPlan):
        return []
    result: list[TypedOperand] = []
    for candidate in champion.plan.selection.candidates:
        for name, reference in candidate.inputs.items():
            dimension, _scale = canonical_unit(reference.unit)
            result.append(
                TypedOperand(
                    key=f"selection:{candidate.key}:{name}",
                    role=OperandRole.SELECTOR,
                    metric=str(reference.metric_id or reference.row_label),
                    reference=reference,
                    ticker=str(reference.metadata.get("ticker") or "") or None,
                    period=PeriodSemantics(PeriodKind.EXACT, year=_year(reference)),
                    scope=str(reference.metadata.get("scope") or "unknown"),
                    unit=reference.unit,
                    dimension=dimension,
                    confidence=float(reference.confidence or champion.minimum_confidence),
                )
            )
    for key, inputs in champion.plan.target.inputs_by_key.items():
        for name, reference in inputs.items():
            dimension, _scale = canonical_unit(reference.unit)
            result.append(
                TypedOperand(
                    key=f"target:{key}:{name}",
                    role=OperandRole.TARGET,
                    metric=str(reference.metric_id or reference.row_label),
                    reference=reference,
                    ticker=str(reference.metadata.get("ticker") or "") or None,
                    period=PeriodSemantics(PeriodKind.EXACT, year=_year(reference)),
                    scope=str(reference.metadata.get("scope") or "unknown"),
                    unit=reference.unit,
                    dimension=dimension,
                    confidence=float(reference.confidence or champion.minimum_confidence),
                )
            )
    return result


def _aggregate_operands_complete(
    operands: list[TypedOperand], intent: QueryIntent, years: tuple[int, ...]
) -> bool:
    expected_tickers = set(intent.tickers) or {None}
    expected_years = set(years) or {None}
    actual = {(operand.ticker, operand.period.year) for operand in operands}
    expected = {(ticker, year) for ticker in expected_tickers for year in expected_years}
    if actual != expected:
        return False
    dimensions = {operand.dimension for operand in operands} - {Dimension.UNKNOWN}
    if len(dimensions) > 1:
        return False
    generic = {"cong", "tong cong", "tong"}
    row_tokens = [set(fold_tokens(operand.reference.row_label)) for operand in operands]
    labels = {fold_text(operand.reference.row_label).strip() for operand in operands}
    if labels & generic and not labels <= generic:
        return False
    shared = set.intersection(*row_tokens) if row_tokens else set()
    return bool(shared) or len(labels) == 1


def _filter_ratio_sum_parameters(
    question: Question, intent: QueryIntent
) -> dict[str, object] | None:
    folded = fold_text(question.text)
    threshold = re.search(r"lon hon\s+(\d+(?:[.,]\d+)?)\s*%", folded)
    if (
        intent.operation == OperationType.PROFIT_MARGIN
        and threshold
        and "tong doanh thu" in folded
        and len(intent.tickers) > 1
    ):
        return {
            "formula_operator": "filter_ratio_then_sum",
            "threshold": float(threshold.group(1).replace(",", ".")) / 100.0,
        }
    return None


def build_typed_calculation_ir(
    question: Question,
    intent: QueryIntent,
    links: MultiTableLinkResult,
    *,
    minimum_confidence: float = 0.55,
) -> TypedPlannerDecision:
    """Build a typed plan and activate only complete, validated semantics."""
    try:
        champion = build_calculation_plan(question, intent, links, minimum_link_score=0.0)
    except Exception:
        champion = None

    operation = _semantic_operation(question, intent)
    explicit_years = tuple(int(value) for value in intent.periods if str(value).isdigit())
    expanded_years = expand_period_range(question.text, explicit_years)
    period_semantics = PeriodSemantics(
        PeriodKind.RANGE if len(expanded_years) > 1 else PeriodKind.EXACT,
        year=expanded_years[0] if len(expanded_years) == 1 else None,
        years=expanded_years,
    )

    operands: list[TypedOperand] = []
    seen_slots: set[str] = set()
    for item in links.slots:
        if item.slot.slot_id in seen_slots or not item.candidates:
            continue
        seen_slots.add(item.slot.slot_id)
        candidate = item.candidates[0]
        reference = candidate.reference
        dimension, _scale = canonical_unit(reference.unit)
        period_kind = PeriodKind.EXACT
        if item.slot.requirement.name.endswith("_current"):
            period_kind = PeriodKind.CURRENT
        elif item.slot.requirement.name.endswith("_prior"):
            period_kind = PeriodKind.PREVIOUS
        operands.append(
            TypedOperand(
                key=item.slot.slot_id,
                role=_operand_role(operation, item.slot.requirement.name, item.slot.stage),
                metric=item.slot.requirement.query,
                reference=reference,
                ticker=item.slot.ticker,
                period=PeriodSemantics(period_kind, year=item.slot.requested_year),
                scope=item.slot.scope.value,
                unit=reference.unit,
                dimension=dimension,
                confidence=candidate.score,
            )
        )

    folded = fold_text(question.text)
    parameters: dict[str, object] = {}
    dependencies: tuple[DependencyStep, ...] = ()
    activation_reason = "unsupported_operation"
    activate = False

    compound = parse_compound_intent(question.text)
    if compound is not None:
        operation = TypedOperation.COMPOUND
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
        parameters.update(
            selection_axis=compound.selection.axis,
            selection_direction=compound.selection.operation,
        )
        if (
            champion is not None
            and _simple_compound_target(compound.target.metric)
            and isinstance(champion.plan, CompoundProgramPlan)
        ):
            operands = _compound_operands(champion)
            activate = True
            activation_reason = "supported_selector_target_lookup"
        else:
            activation_reason = "incomplete_semantics"
    else:
        formula_parameters = _filter_ratio_sum_parameters(question, intent)
        if operation == TypedOperation.FINANCIAL_FORMULA and formula_parameters:
            parameters.update(formula_parameters)
            dependencies = (
                DependencyStep(
                    "ratio",
                    TypedOperation.RATIO,
                    (OperandRole.NUMERATOR, OperandRole.DENOMINATOR),
                    OperandRole.INTERMEDIATE,
                ),
                DependencyStep(
                    "filter",
                    TypedOperation.FINANCIAL_FORMULA,
                    (OperandRole.INTERMEDIATE,),
                    OperandRole.INTERMEDIATE,
                    depends_on=("ratio",),
                ),
                DependencyStep(
                    "aggregate",
                    TypedOperation.SUM,
                    (OperandRole.DENOMINATOR,),
                    OperandRole.FINAL,
                    depends_on=("filter",),
                ),
            )
            activate = True
            activation_reason = "explicit_filter_ratio_sum_formula"
        elif operation == TypedOperation.FINANCIAL_FORMULA:
            parameters["formula_operator"] = _formula_operator(intent.operation)
            activation_reason = "incomplete_semantics"
        elif operation == TypedOperation.AVERAGE_OF_RATIOS:
            tickers = {operand.ticker for operand in operands}
            complete = bool(tickers) and all(
                {operand.role for operand in operands if operand.ticker == ticker}
                == {OperandRole.NUMERATOR, OperandRole.DENOMINATOR}
                for ticker in tickers
            )
            activate = complete
            activation_reason = "explicit_ratio_roles" if complete else "missing_operands"
        elif operation in {TypedOperation.DIFFERENCE, TypedOperation.GROWTH, TypedOperation.RATIO}:
            if champion is not None and isinstance(champion.plan, ProgramPlan):
                operands = _champion_operands(champion)
                activate = True
                activation_reason = "typed_champion_equivalent"
            else:
                activation_reason = "missing_operands"
        elif operation in {TypedOperation.SUM, TypedOperation.AVERAGE}:
            activate = len(operands) >= 2 and _aggregate_operands_complete(
                operands, intent, expanded_years
            )
            activation_reason = (
                "complete_aggregate_operands" if activate else "incomplete_semantics"
            )
        elif operation in {
            TypedOperation.MAXIMUM,
            TypedOperation.MINIMUM,
            TypedOperation.ARGMAX,
            TypedOperation.ARGMIN,
        }:
            activate = len(operands) >= 2
            activation_reason = "explicit_multi_operand_semantics"
        elif operation == TypedOperation.LOOKUP and champion is not None and len(operands) == 1:
            legacy_reference = champion.selected_links[0].reference
            requested_dimension, requested_scale = canonical_unit(intent.output_unit)
            legacy_dimension, legacy_scale = canonical_unit(legacy_reference.unit)
            primary_dimension, primary_scale = canonical_unit(operands[0].unit)
            activate = (
                requested_dimension == Dimension.MONEY
                and primary_dimension == requested_dimension
                and primary_scale == requested_scale
                and (legacy_dimension != requested_dimension or legacy_scale != requested_scale)
                and operands[0].reference != legacy_reference
            )
            activation_reason = (
                "exact_requested_unit_repair" if activate else "unsupported_operation"
            )

    if (
        operation in {TypedOperation.ARGMAX, TypedOperation.ARGMIN}
        and any(marker in folded for marker in ("da nop", "da chi", "chi tra"))
        and any(float(item.reference.normalized_value or 0.0) < 0 for item in operands)
    ):
        parameters["selector_absolute"] = True

    output_dimension = _output_dimension(operation, intent.output_unit)
    if parameters.get("formula_operator") == "filter_ratio_then_sum":
        output_dimension = Dimension.MONEY
    confidence = min((operand.confidence for operand in operands), default=0.0)
    if champion is not None and activation_reason in {
        "typed_champion_equivalent",
        "supported_selector_target_lookup",
    }:
        confidence = champion.minimum_confidence
    ir = TypedCalculationIR(
        operation=operation,
        operands=tuple(operands),
        output_dimension=output_dimension,
        output_unit=intent.output_unit,
        confidence=confidence,
        period_semantics=period_semantics,
        dependencies=dependencies,
        parameters=parameters,
    )
    validation = PlanValidator().validate(ir)
    if not operands:
        return TypedPlannerDecision(ir, validation, False, True, "missing_operands", champion)
    if not validation.valid:
        return TypedPlannerDecision(ir, validation, False, True, "validator_rejected", champion)
    if confidence < minimum_confidence:
        return TypedPlannerDecision(ir, validation, False, True, "low_confidence", champion)
    if not activate:
        return TypedPlannerDecision(ir, validation, False, True, activation_reason, champion)
    return TypedPlannerDecision(ir, validation, True, False, activation_reason, champion)
