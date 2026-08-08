from __future__ import annotations

from typing import cast

import pandas as pd
import pytest

from finpandas.codegen import compile_plan
from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.planning import build_calculation_plan
from finpandas.query_understanding import extract_metric_requirements, parse_query_intent
from finpandas.retrieval import (
    CoverageAwareEvidencePlanner,
    CoverageSearchResult,
    EvidenceSlot,
    HierarchicalBM25Retriever,
    HierarchicalSearchResult,
    SlotEvidence,
    build_evidence_slots,
)
from finpandas.retrieval.report_years import resolve_report_year_map
from finpandas.schema_linking import link_coverage_slots
from finpandas.storage import CorpusStore
from finpandas.submission import execute_pandas_query


def _table(table_id: str, label: str, value: str, *, ordinal: int = 4) -> ExtractedTable:
    report_id = table_id.split("|", 1)[0]
    return ExtractedTable(
        table_id=table_id,
        report_id=report_id,
        dataframe=pd.DataFrame([["", "2022 VND"], [label, value]]),
        table_ordinal=ordinal,
        title=label,
        unit="đồng",
        metadata={
            "ticker": "AAA",
            "fiscal_year": 2022,
            "scope": "separate",
            "row_label_column": 0,
            "context_lines": [],
        },
    )


def test_cross_company_difference_does_not_create_prior_year_slots() -> None:
    question = Question(
        1,
        "So tien chenh lech tong thu lao giua (AAA) va (BBB) nam 2024",
    )
    intent = QueryIntent(
        tickers=["AAA", "BBB"],
        periods=["2024"],
        metrics=["tong thu lao thanh vien quan ly chu chot"],
        operation=OperationType.DIFFERENCE,
        scope=ReportScope.UNKNOWN,
    )

    slots = build_evidence_slots(question, intent)

    assert [(slot.ticker, slot.requested_year) for slot in slots] == [
        ("AAA", 2024),
        ("BBB", 2024),
    ]


def test_metric_requirements_split_ratio_and_normalize_aliases() -> None:
    question = Question(
        1,
        "Tỷ lệ đầu tư ngắn hạn trên tiền và tương đương tiền của AAA cuối năm 2022?",
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2022"],
        operation=OperationType.RATIO,
        scope=ReportScope.SEPARATE,
    )

    requirements = extract_metric_requirements(question, intent)

    assert [(item.name, item.query) for item in requirements] == [
        ("numerator", "dau tu tai chinh ngan han"),
        ("denominator", "tien va tuong duong tien"),
    ]
    assert len(build_evidence_slots(question, intent)) == 2


def test_report_year_resolver_maps_adjacent_years() -> None:
    assert resolve_report_year_map([2021, 2022]) == {
        2021: 2022,
        2022: 2022,
    }

    assert resolve_report_year_map(
        [2017, 2018, 2021, 2022]
    ) == {
        2017: 2018,
        2018: 2018,
        2021: 2022,
        2022: 2022,
    }

    assert resolve_report_year_map([2020, 2023]) == {
        2020: 2020,
        2023: 2023,
    }


class _FakeRetriever:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[str, ...], tuple[int, ...], str]] = []

    def search(
        self,
        query: str,
        *,
        tickers: tuple[str, ...],
        years: tuple[int, ...],
        **_: object,
    ) -> HierarchicalSearchResult:
        self.calls.append((tickers, years, query))
        ticker = tickers[0]
        year = years[0]
        report_id = f"{ticker}_{year}"
        candidate = RetrievalCandidate(f"{report_id}|table_4", 1.0, report_id)
        return HierarchicalSearchResult(1, 1, (report_id,), (candidate,), ())


class _FakeCorpus:
    def load_extracted_table(self, table_id: str) -> ExtractedTable:
        return _table(table_id, "Doanh thu thuần", "100")

    def adjacent_table_ids(self, table_id: str, *, radius: int) -> tuple[str, ...]:
        assert radius == 1
        return (table_id.replace("table_4", "table_5"),)


def test_coverage_planner_allocates_quota_per_ticker_and_year() -> None:
    question = Question(1, "Tổng cộng doanh thu thuần AAA và BBB năm 2021 và 2022?")
    intent = QueryIntent(
        tickers=["AAA", "BBB"],
        periods=["2021", "2022"],
        metrics=["doanh thu thuan"],
        operation=OperationType.SUM,
    )
    fake_retriever = _FakeRetriever()
    planner = CoverageAwareEvidencePlanner(
        cast(HierarchicalBM25Retriever, fake_retriever),
        cast(CorpusStore, _FakeCorpus()),
        table_quota=1,
        candidate_pool=1,
    )

    result = planner.search(question, intent)

    assert len(result.slots) == 4
    assert {
        (
            item.slot.ticker,
            item.slot.requested_year,
            item.slot.report_year,
        )
        for item in result.slots
    } == {
        ("AAA", 2021, 2022),
        ("AAA", 2022, 2022),
        ("BBB", 2021, 2022),
        ("BBB", 2022, 2022),
    }
    assert result.covered_slot_count == 4
    assert len(fake_retriever.calls) == 4
    assert {(call[0][0], tuple(call[1])) for call in fake_retriever.calls} == {
        ("AAA", (2022, 2021)),
        ("AAA", (2022, 2023)),
        ("BBB", (2022, 2021)),
        ("BBB", (2022, 2023)),
    }
    assert any(candidate.table_id.endswith("table_5") for candidate in result.table_candidates)


def test_multi_table_linking_builds_and_executes_ratio_plan() -> None:
    question = Question(
        1,
        "Tỷ lệ chi phí trả trước ngắn hạn trên chi phí trả trước dài hạn AAA năm 2022?",
    )
    intent = parse_query_intent(question, {"AAA": "Công ty AAA"})
    short = _table("AAA_2022|table_4", "Chi phí trả trước ngắn hạn", "20")
    long = _table("AAA_2022|table_5", "Chi phí trả trước dài hạn", "10", ordinal=5)
    slots = build_evidence_slots(question, intent)
    coverage = CoverageSearchResult(
        slots=(
            SlotEvidence(
                slots[0],
                (short.report_id,),
                (RetrievalCandidate(short.table_id, 1.0, short.report_id, 1),),
            ),
            SlotEvidence(
                slots[1],
                (long.report_id,),
                (RetrievalCandidate(long.table_id, 1.0, long.report_id, 1),),
            ),
        ),
        report_ids=(short.report_id,),
        table_candidates=(),
    )
    tables = {short.table_id: short, long.table_id: long}

    linked = link_coverage_slots(question, intent, coverage, tables)
    calculation = build_calculation_plan(question, intent, linked, minimum_link_score=0.4)
    compiled = compile_plan(
        calculation.plan,
        {short.table_id: "df1", long.table_id: "df2"},
    )

    assert calculation.plan.operation == OperationType.RATIO
    assert execute_pandas_query(
        compiled.code, {"df1": short.dataframe, "df2": long.dataframe}
    ) == pytest.approx(200.0)


def test_compiler_replays_dash_as_financial_zero() -> None:
    question = Question(1, "Tổng cộng chi phí xây dựng cơ bản dở dang AAA năm 2022?")
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2022"],
        metrics=["chi phi xay dung co ban do dang"],
        operation=OperationType.SUM,
        output_unit="tỷ đồng",
    )
    table = _table("AAA_2022|table_4", "Chi phí xây dựng cơ bản dở dang", "-")
    slot = EvidenceSlot(
        "slot", "AAA", 2022, ReportScope.SEPARATE, extract_metric_requirements(question, intent)[0]
    )
    coverage = CoverageSearchResult(
        (SlotEvidence(slot, (table.report_id,), (RetrievalCandidate(table.table_id, 1.0),)),),
        (table.report_id,),
        (),
    )
    linked = link_coverage_slots(question, intent, coverage, {table.table_id: table})
    calculation = build_calculation_plan(question, intent, linked, minimum_link_score=0.4)
    compiled = compile_plan(calculation.plan, {table.table_id: "df1"})

    assert execute_pandas_query(compiled.code, {"df1": table.dataframe}) == 0.0


def test_q524_builds_selection_and_target_slots() -> None:
    question_524 = Question(
        id=524,
        text=(
            "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi "
            "của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế "
            "và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?"
        ),
    )
    intent_524 = QueryIntent(
        companies=["Ngân hàng TMCP Phương Đông"],
        tickers=["OCB"],
        periods=["2017", "2018", "2021", "2022"],
        metrics=["quy_khen_thuong_phuc_loi"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.UNKNOWN,
        output_unit="tỷ đồng",
    )
    slots = build_evidence_slots(question_524, intent_524)

    assert len(slots) == 8
    assert sum(slot.stage == "selection" for slot in slots) == 4
    assert sum(slot.stage == "target" for slot in slots) == 4
    assert {slot.group_key for slot in slots} == {
        "2017", "2018", "2021", "2022"
    }


def test_q476_builds_all_compound_slots() -> None:
    question_476 = Question(
        id=476,
        text=(
            "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, "
            "doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng "
            "và chi phí quản lý doanh nghiệp tăng bao nhiêu %?"
        ),
    )
    intent_476 = QueryIntent(
        companies=["BSR", "PLX", "PVT"],
        tickers=["BSR", "PLX", "PVT"],
        periods=["2021", "2022"],
        metrics=["chi_phi_ban_hang", "chi_phi_quan_ly_doanh_nghiep"],
        operation=OperationType.GROWTH_RATE,
        scope=ReportScope.UNKNOWN,
        output_unit="%",
    )
    slots = build_evidence_slots(question_476, intent_476)

    assert len(slots) == 18
    assert sum(slot.stage == "selection" for slot in slots) == 6
    assert sum(slot.stage == "target" for slot in slots) == 12
    assert {slot.group_key for slot in slots} == {
        "BSR", "PLX", "PVT"
    }
