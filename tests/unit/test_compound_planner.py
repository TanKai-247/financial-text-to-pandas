"""Unit tests for compound question planning."""

from __future__ import annotations

from unittest.mock import Mock

from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.planning import CompoundProgramPlan
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.retrieval import CellReference
from finpandas.planning.calculation import build_calculation_plan
from finpandas.query_understanding import MetricRequirement
from finpandas.retrieval.coverage import EvidenceSlot
from finpandas.schema_linking import MultiTableLinkResult, LinkCandidate, SlotLinkResult


def test_build_q524_compound_plan() -> None:
    question = Question(
        id=524,
        text=(
            "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi "
            "của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế "
            "và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?"
        ),
    )
    intent = QueryIntent(
        companies=["Ngân hàng TMCP Phương Đông"],
        tickers=["OCB"],
        periods=["2017", "2018", "2021", "2022"],
        metrics=["quy_khen_thuong_phuc_loi"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.UNKNOWN,
        output_unit="tỷ đồng",
    )
    
    slots = []
    for year in (2017, 2018, 2021, 2022):
        # Mock selection slot
        sel_slot = EvidenceSlot(
            slot_id=f"sel_{year}",
            ticker="OCB",
            requested_year=year,
            scope=ReportScope.UNKNOWN,
            requirement=MetricRequirement(
                name="selection",
                query="cho_vay_trong_nuoc",
            ),
            report_year=year,
        )
        sel_ref = CellReference(table_id=f't_{year}', row_index=1, column_index=1, row_label='cho vay', period=str(year), metadata={'scope': 'consolidated'}, column_label='2017', raw_value='100', normalized_value=100.0)
        sel_link = SlotLinkResult(sel_slot, (LinkCandidate(sel_ref, 0.9, metric_score=0.9, year_score=0.9, scope_score=0.9),))
        
        # Mock target slot
        tgt_slot = EvidenceSlot(
            slot_id=f"tgt_{year}",
            ticker="OCB",
            requested_year=year,
            scope=ReportScope.UNKNOWN,
            requirement=MetricRequirement(
                name="target",
                query="quy_khen_thuong_phuc_loi",
            ),
            report_year=year,
        )
        tgt_ref = CellReference(table_id=f't_{year}', row_index=2, column_index=1, row_label='quy khen thuong', period=str(year), metadata={'scope': 'consolidated'}, column_label='2017', raw_value='100', normalized_value=100.0)
        tgt_link = SlotLinkResult(tgt_slot, (LinkCandidate(tgt_ref, 0.9, metric_score=0.9, year_score=0.9, scope_score=0.9),))
        
        slots.extend([sel_link, tgt_link])
        
    linked = MultiTableLinkResult(tuple(slots))
    
    result = build_calculation_plan(question, intent, linked)
    
    assert isinstance(result.plan, CompoundProgramPlan)
    assert result.plan.selection.axis == "year"
    assert result.plan.selection.operation == "argmax"
    assert len(result.plan.selection.candidates) == 4
    
    keys = [c.key for c in result.plan.selection.candidates]
    assert keys == ["2017", "2018", "2021", "2022"]
    
    assert result.plan.target.operation == "lookup"
    assert set(result.plan.target.inputs_by_key.keys()) == {"2017", "2018", "2021", "2022"}
    assert result.plan.output_unit == "tỷ đồng"


def test_build_q476_compound_plan() -> None:
    question = Question(
        id=476,
        text=(
            "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, "
            "doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng "
            "và chi phí quản lý doanh nghiệp tăng bao nhiêu %?"
        ),
    )
    intent = QueryIntent(
        companies=["BSR", "PLX", "PVT"],
        tickers=["BSR", "PLX", "PVT"],
        periods=["2021", "2022"],
        metrics=["chi_phi_ban_hang", "chi_phi_quan_ly_doanh_nghiep"],
        operation=OperationType.GROWTH_RATE,
        scope=ReportScope.UNKNOWN,
        output_unit="%",
    )
    
    slots = []
    for company in ("BSR", "PLX", "PVT"):
        for year in (2021, 2022):
            # Selection metric slot (doanh_thu_thuan)
            sel_slot = EvidenceSlot(
                slot_id=f"sel_{company}_{year}",
                ticker=company,
                requested_year=year,
                scope=ReportScope.UNKNOWN,
                requirement=MetricRequirement(
                    name="selection",
                    query="doanh_thu_thuan",
                ),
                report_year=2022,
            )
            sel_ref = CellReference(table_id=f't_{company}', row_index=1, column_index=1, row_label='doanh thu', period=str(year), metadata={'scope': 'consolidated'}, column_label='2017', raw_value='100', normalized_value=100.0)
            slots.append(SlotLinkResult(sel_slot, (LinkCandidate(sel_ref, 0.9, metric_score=0.9, year_score=0.9, scope_score=0.9),)))
            
            # Target metrics slots
            for metric in ("chi_phi_ban_hang", "chi_phi_quan_ly_doanh_nghiep"):
                tgt_slot = EvidenceSlot(
                    slot_id=f"tgt_{company}_{year}_{metric}",
                    ticker=company,
                    requested_year=year,
                    scope=ReportScope.UNKNOWN,
                    requirement=MetricRequirement(
                        name="target",
                        query=metric,
                    ),
                    report_year=2022,
                )
                tgt_ref = CellReference(table_id=f't_{company}', row_index=2, column_index=1, row_label=metric, period=str(year), metadata={'scope': 'consolidated'}, column_label='2017', raw_value='100', normalized_value=100.0)
                slots.append(SlotLinkResult(tgt_slot, (LinkCandidate(tgt_ref, 0.9, metric_score=0.9, year_score=0.9, scope_score=0.9),)))
                
    linked = MultiTableLinkResult(tuple(slots))
    
    result = build_calculation_plan(question, intent, linked)
    
    assert isinstance(result.plan, CompoundProgramPlan)
    assert result.plan.selection.axis == "company"
    assert result.plan.selection.operation == "argmax_growth"
    assert len(result.plan.selection.candidates) == 3
    
    keys = sorted([c.key for c in result.plan.selection.candidates])
    assert keys == ["BSR", "PLX", "PVT"]
    
    assert result.plan.target.operation == "growth_rate"
    assert result.plan.target.combine == "sum"
    assert set(result.plan.target.inputs_by_key.keys()) == {"BSR", "PLX", "PVT"}
    
    bsr_inputs = result.plan.target.inputs_by_key["BSR"]
    assert "prior_0" in bsr_inputs
    assert "current_0" in bsr_inputs
    assert "prior_1" in bsr_inputs
    assert "current_1" in bsr_inputs
