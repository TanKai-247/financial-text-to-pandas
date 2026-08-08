"""Coverage-aware retrieval over ticker, year, scope, and metric slots."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.query_understanding import (
    MetricRequirement,
    extract_metric_requirements,
    fold_text,
    fold_tokens,
)
from finpandas.query_understanding.compound import CompoundQueryIntent, parse_compound_intent
from finpandas.retrieval.corpus_bm25 import HierarchicalBM25Retriever
from finpandas.retrieval.report_years import resolve_report_year_map
from finpandas.storage import CorpusStore


@dataclass(frozen=True, slots=True)
class EvidenceSlot:
    """A required evidence partition that receives its own retrieval quota."""

    slot_id: str
    ticker: str | None
    requested_year: int | None
    scope: ReportScope
    requirement: MetricRequirement
    report_year: int | None = None

    stage: Literal["direct", "selection", "target"] = "direct"
    group_key: str | None = None
    input_name: str = "value"

    @property
    def useful_years(self) -> tuple[int, ...]:
        if self.requested_year is None:
            return ()

        preferred_year = self.report_year or self.requested_year

        candidates = (
            preferred_year,
            self.requested_year,
            self.requested_year + 1,
        )

        # Giữ thứ tự nhưng loại bỏ năm trùng.
        return tuple(dict.fromkeys(candidates))


@dataclass(frozen=True, slots=True)
class SlotEvidence:
    slot: EvidenceSlot
    report_ids: tuple[str, ...]
    table_candidates: tuple[RetrievalCandidate, ...]


@dataclass(frozen=True, slots=True)
class CoverageSearchResult:
    """Merged evidence while preserving the candidates assigned to every slot."""

    slots: tuple[SlotEvidence, ...]
    report_ids: tuple[str, ...]
    table_candidates: tuple[RetrievalCandidate, ...]

    @property
    def covered_slot_count(self) -> int:
        return sum(bool(item.table_candidates) for item in self.slots)


def build_compound_evidence_slots(
    question: Question,
    intent: QueryIntent,
    compound: CompoundQueryIntent,
) -> tuple[EvidenceSlot, ...]:
    """Build two-stage evidence slots for a compound program plan."""
    slots: list[EvidenceSlot] = []

    if compound.selection.axis == "year":
        # Q524 Pattern
        years = compound.selection.years or []
        tickers = intent.tickers or [None]
        ticker = tickers[0]
        
        report_years = [y for y in years if y is not None]
        report_year_map = resolve_report_year_map(report_years)
        
        for year in years:
            r_year = report_year_map.get(year) if year is not None else None
            
            # Selection slot
            slots.append(
                EvidenceSlot(
                    slot_id=f"stage=selection|key={year}|ticker={ticker}|year={year}|metric={compound.selection.metric}",
                    ticker=ticker,
                    requested_year=year,
                    scope=intent.scope,
                    requirement=MetricRequirement(
                        name="selection",
                        query=compound.selection.metric,
                    ),
                    report_year=r_year,
                    stage="selection",
                    group_key=str(year),
                    input_name="value",
                )
            )
            
            # Target slot
            slots.append(
                EvidenceSlot(
                    slot_id=f"stage=target|key={year}|ticker={ticker}|year={year}|metric={compound.target.metric}",
                    ticker=ticker,
                    requested_year=year,
                    scope=intent.scope,
                    requirement=MetricRequirement(
                        name="target",
                        query=compound.target.metric or "target",
                    ),
                    report_year=r_year,
                    stage="target",
                    group_key=str(year),
                    input_name="value",
                )
            )

    elif compound.selection.axis == "company":
        # Q476 Pattern
        years = compound.selection.years or []
        companies = compound.selection.companies or []
        target_metrics = compound.target.metrics or []
        
        report_years = [y for y in years if y is not None]
        report_year_map = resolve_report_year_map(report_years)
        
        for company in companies:
            for year in years:
                r_year = report_year_map.get(year) if year is not None else None
                
                # Selection slot
                slots.append(
                    EvidenceSlot(
                        slot_id=f"stage=selection|key={company}|ticker={company}|year={year}|metric={compound.selection.metric}",
                        ticker=company,
                        requested_year=year,
                        scope=intent.scope,
                        requirement=MetricRequirement(
                            name="selection",
                            query=compound.selection.metric,
                        ),
                        report_year=r_year,
                        stage="selection",
                        group_key=company,
                        input_name="value",
                    )
                )
                
                # Target slots
                for idx, metric in enumerate(target_metrics):
                    slots.append(
                        EvidenceSlot(
                            slot_id=f"stage=target|key={company}|ticker={company}|year={year}|metric={metric}",
                            ticker=company,
                            requested_year=year,
                            scope=intent.scope,
                            requirement=MetricRequirement(
                                name="target",
                                query=metric,
                            ),
                            report_year=r_year,
                            stage="target",
                            group_key=company,
                            input_name=f"value_{idx}",
                        )
                    )
                    
    return tuple(slots)


def build_evidence_slots(question: Question, intent: QueryIntent) -> tuple[EvidenceSlot, ...]:
    """Build the Cartesian evidence obligations for direct scalar calculations."""
    compound = parse_compound_intent(question.text)
    if compound is not None:
        return build_compound_evidence_slots(
            question=question,
            intent=intent,
            compound=compound,
        )

    tickers: tuple[str | None, ...] = tuple(intent.tickers) or (None,)
    years: tuple[int | None, ...] = tuple(int(value) for value in intent.periods) or (None,)
    requirements = extract_metric_requirements(question, intent)
    slots: list[EvidenceSlot] = []
    for ticker in tickers:
        for requirement in requirements:
            requirement_years: tuple[tuple[int | None, MetricRequirement], ...]
            if (
                (
                    intent.operation in {OperationType.ROE, OperationType.ROA, OperationType.RETURN_ON_AVERAGE_EQUITY}
                    and requirement.name in {"equity", "assets"}
                )
                or (
                    intent.operation
                    in {OperationType.GROWTH_RATE, OperationType.DIFFERENCE}
                    and (
                        intent.operation != OperationType.DIFFERENCE
                        or len(tickers) <= 1
                    )
                )
            ) and len(years) == 1 and years[0] is not None:
                current_year = years[0]
                requirement_years = (
                    (
                        current_year,
                        MetricRequirement(f"{requirement.name}_current", requirement.query),
                    ),
                    (
                        current_year - 1,
                        MetricRequirement(f"{requirement.name}_prior", requirement.query),
                    ),
                )
            else:
                requirement_years = tuple(
                    (year, requirement)
                    for year in years
                )

            report_year_map = resolve_report_year_map(
                year
                for year, _ in requirement_years
                if year is not None
            )

            for slot_year, effective_requirement in requirement_years:
                slot_id = (
                    f"ticker={ticker or '*'}|"
                    f"year={slot_year or '*'}|"
                    f"scope={intent.scope.value}|"
                    f"metric={effective_requirement.name}"
                )

                slots.append(
                    EvidenceSlot(
                        slot_id=slot_id,
                        ticker=ticker,
                        requested_year=slot_year,
                        scope=intent.scope,
                        requirement=effective_requirement,
                        report_year=(
                            report_year_map.get(slot_year)
                            if slot_year is not None
                            else None
                        ),
                    )
                )
    return tuple(slots)


def _table_text(table: ExtractedTable) -> str:
    frame = table.dataframe
    context = [
        value
        for value in table.metadata.get("context_lines", [])[-8:]
        if "<table" not in str(value).casefold()
    ]
    snippets = [table.title or "", *context]
    if not getattr(frame, "empty", True):
        label_column = int(table.metadata.get("row_label_column", 0))
        label_column = min(max(label_column, 0), frame.shape[1] - 1)
        snippets.extend(str(value) for value in frame.iloc[:120, label_column].tolist())
    return fold_text(" ".join(snippets))


def _statement_prior(query: str, table_text: str) -> float:
    tokens = set(fold_tokens(query))
    if not tokens:
        return 0.0
    table_tokens = set(fold_tokens(table_text))
    overlap = len(tokens & table_tokens) / len(tokens)
    phrase_bonus = 0.35 if fold_text(query) in table_text else 0.0
    anchor_groups = (
        (
            {"tai", "san", "von", "no", "phai", "tra"},
            ("tong tai san", "tai san ngan han", "von chu so huu", "nguon von"),
        ),
        (
            {"doanh", "thu", "loi", "nhuan", "gia", "von"},
            ("doanh thu thuan", "loi nhuan gop", "loi nhuan sau thue"),
        ),
        (
            {"luu", "chuyen", "tien", "co", "tuc"},
            ("luu chuyen tien", "hoat dong dau tu", "hoat dong kinh doanh"),
        ),
    )
    anchor_bonus = 0.0
    for query_terms, anchors in anchor_groups:
        if tokens & query_terms and any(anchor in table_text for anchor in anchors):
            anchor_bonus = 0.15
            break
    return min(1.0, 0.65 * overlap + phrase_bonus + anchor_bonus)


def _lease_role_prior(query: str, table_text: str, title_text: str = "") -> float:
    """Separate lease receivables (lessor) from lease payables (lessee)."""
    folded_query = fold_text(query)
    if not any(anchor in folded_query for anchor in ("thu duoc", "phai thu")):
        return 0.0
    lessor_anchors = (
        "ben cho thue",
        "dang cho thue",
        "cho thue hoat dong",
        "tien thue thu duoc",
        "tuong lai thu duoc",
    )
    lessee_anchors = (
        "ben di thue",
        "dang thue tai san",
        "tien thue phai tra",
        "tuong lai phai tra",
    )
    title_has_lessor = any(anchor in title_text for anchor in lessor_anchors)
    title_has_lessee = any(anchor in title_text for anchor in lessee_anchors)
    if title_has_lessor:
        return 1.0
    if title_has_lessee:
        return -1.0
    has_lessor = any(anchor in table_text for anchor in lessor_anchors)
    has_lessee = any(anchor in table_text for anchor in lessee_anchors)
    if has_lessor:
        return 1.0
    if has_lessee:
        return -1.0
    return 0.0


def _primary_statement_prior(query: str, table: ExtractedTable) -> float:
    """Favor early primary statements for statement-level metrics."""
    folded_query = fold_text(query)
    table_text = _table_text(table)
    ordinal = table.table_ordinal if table.table_ordinal is not None else 10_000
    balance_metrics = (
        "tong tai san",
        "von chu so huu",
        "tai san ngan han",
        "no ngan han",
        "no phai tra",
        "dau tu tai chinh ngan han",
        "tien va tuong duong tien",
    )
    income_metrics = (
        "doanh thu thuan",
        "loi nhuan gop",
        "loi nhuan thuan tu hoat dong kinh doanh",
        "loi nhuan sau thue",
    )
    cash_metrics = ("luu chuyen tien", "tien thu co tuc")
    balance_anchors = ("tong tai san", "tai san ngan han", "nguon von")
    income_anchors = ("doanh thu thuan", "loi nhuan ke toan truoc thue")
    cash_anchors = ("luu chuyen tien thuan", "hoat dong dau tu")
    if (
        any(metric in folded_query for metric in balance_metrics)
        and any(anchor in table_text for anchor in balance_anchors)
        and ordinal <= 10
    ):
        return 1.0
    if (
        any(metric in folded_query for metric in income_metrics)
        and any(anchor in table_text for anchor in income_anchors)
        and ordinal <= 12
    ):
        return 1.0
    if (
        any(metric in folded_query for metric in cash_metrics)
        and any(anchor in table_text for anchor in cash_anchors)
        and ordinal <= 15
    ):
        return 1.0
    return 0.0


class CoverageAwareEvidencePlanner:
    """Retrieve each evidence obligation independently, then fuse without starvation."""

    def __init__(
        self,
        retriever: HierarchicalBM25Retriever,
        corpus: CorpusStore,
        *,
        report_quota: int = 4,
        table_quota: int = 15,
        candidate_pool: int = 50,
        adjacent_radius: int = 1,
    ) -> None:
        if min(report_quota, table_quota, candidate_pool) < 1:
            raise ValueError("Coverage quotas must be positive.")
        if candidate_pool < table_quota:
            raise ValueError("candidate_pool must be at least table_quota.")
        if adjacent_radius < 0:
            raise ValueError("adjacent_radius must be non-negative.")
        self.retriever = retriever
        self.corpus = corpus
        self.report_quota = report_quota
        self.table_quota = table_quota
        self.candidate_pool = candidate_pool
        self.adjacent_radius = adjacent_radius

    def _rank_slot(self, slot: EvidenceSlot) -> SlotEvidence:
        folded_query = fold_text(slot.requirement.query)
        lease_receivable_query = any(
            anchor in folded_query for anchor in ("thu duoc", "phai thu")
        ) and "thue" in folded_query
        candidate_pool = (
            max(self.candidate_pool, 120)
            if lease_receivable_query
            else self.candidate_pool
        )
        search = self.retriever.search(
            slot.requirement.query,
            tickers=(slot.ticker,) if slot.ticker else (),
            years=slot.useful_years,
            scope=slot.scope,
            report_top_k=self.report_quota,
            table_top_k=max(candidate_pool, 20),
            row_top_k=max(candidate_pool, 30),
            final_top_k=candidate_pool,
        )
        rescored: list[tuple[float, RetrievalCandidate]] = []
        for candidate in search.table_candidates:
            table = self.corpus.load_extracted_table(candidate.table_id)
            semantic = _statement_prior(slot.requirement.query, _table_text(table))
            fiscal_year = int(table.metadata.get("fiscal_year", 0))
            year_prior = 0.0

            if (
                slot.report_year is not None
                and fiscal_year == slot.report_year
            ):
                year_prior = 1.0
            elif (
                slot.requested_year is not None
                and fiscal_year
                in {
                    slot.requested_year,
                    slot.requested_year + 1,
                }
            ):
                year_prior = 0.65
            primary = _primary_statement_prior(slot.requirement.query, table)
            score = 0.45 * candidate.score + 0.30 * semantic + 0.10 * year_prior + 0.15 * primary
            if lease_receivable_query:
                score += 0.25 * _lease_role_prior(
                    slot.requirement.query,
                    _table_text(table),
                    fold_text(table.title or ""),
                )
            rescored.append((score, candidate))
        rescored.sort(key=lambda item: (-item[0], item[1].table_id))

        selected: list[RetrievalCandidate] = []
        seen: set[str] = set()
        for score, candidate in rescored[: self.table_quota]:
            selected.append(
                RetrievalCandidate(
                    table_id=candidate.table_id,
                    report_id=candidate.report_id,
                    score=score,
                    score_details={
                        **candidate.score_details,
                        "coverage_score": score,
                    },
                    matched_terms=fold_tokens(slot.requirement.query),
                )
            )
            seen.add(candidate.table_id)
        if self.adjacent_radius:
            for parent in tuple(selected):
                for table_id in self.corpus.adjacent_table_ids(
                    parent.table_id, radius=self.adjacent_radius
                ):
                    if table_id in seen:
                        continue
                    table = self.corpus.load_extracted_table(table_id)
                    semantic = _statement_prior(slot.requirement.query, _table_text(table))
                    adjacent_score = 0.70 * parent.score + 0.30 * semantic
                    if lease_receivable_query:
                        adjacent_score += 0.25 * _lease_role_prior(
                            slot.requirement.query,
                            _table_text(table),
                            fold_text(table.title or ""),
                        )
                    selected.append(
                        RetrievalCandidate(
                            table_id=table_id,
                            report_id=table.report_id,
                            score=adjacent_score,
                            score_details={
                                "coverage_score": adjacent_score,
                                "adjacent_expansion": 1.0,
                            },
                            matched_terms=fold_tokens(slot.requirement.query),
                        )
                    )
                    seen.add(table_id)
        selected.sort(key=lambda item: (-item.score, item.table_id))
        ranked = tuple(
            RetrievalCandidate(
                table_id=item.table_id,
                report_id=item.report_id,
                score=item.score,
                rank=rank,
                score_details=item.score_details,
                matched_terms=item.matched_terms,
            )
            for rank, item in enumerate(selected, 1)
        )
        return SlotEvidence(slot, search.report_ids, ranked)

    def search(self, question: Question, intent: QueryIntent) -> CoverageSearchResult:
        """Plan and retrieve all evidence slots for one question."""
        slot_results = tuple(
            self._rank_slot(slot) for slot in build_evidence_slots(question, intent)
        )
        reports = tuple(
            dict.fromkeys(report for result in slot_results for report in result.report_ids)
        )
        best_by_table: dict[str, RetrievalCandidate] = {}
        for result in slot_results:
            for candidate in result.table_candidates:
                current = best_by_table.get(candidate.table_id)
                if current is None or candidate.score > current.score:
                    best_by_table[candidate.table_id] = candidate
        merged = sorted(best_by_table.values(), key=lambda item: (-item.score, item.table_id))
        ranked = tuple(
            RetrievalCandidate(
                table_id=item.table_id,
                report_id=item.report_id,
                score=item.score,
                rank=rank,
                score_details=item.score_details,
                matched_terms=item.matched_terms,
            )
            for rank, item in enumerate(merged, 1)
        )
        return CoverageSearchResult(slot_results, reports, ranked)
