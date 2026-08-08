"""Tests for plan-level schema consistency."""

from finpandas.domain.enums import ReportScope
from finpandas.query_understanding import MetricRequirement
from finpandas.retrieval.coverage import EvidenceSlot
from finpandas.schema_linking.linker import LinkCandidate
from finpandas.domain.retrieval import CellReference
from finpandas.schema_linking.consistency import select_consistent_links

def test_no_scope_mixing() -> None:
    # Test 1: Không trộn scope
    # selection top-1 = consolidated, target top-1 = separate, target top-2 = consolidated
    # Phải chọn selection consolidated, target consolidated
    
    sel_slot = EvidenceSlot(
        slot_id="sel_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="selection", query="metric1"),
        group_key="2021"
    )
    tgt_slot = EvidenceSlot(
        slot_id="tgt_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="target", query="metric2"),
        group_key="2021"
    )
    
    c1 = LinkCandidate(CellReference("t1", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated"}), score=0.9, metric_score=0.9, year_score=0.9, scope_score=0.9)
    c2_1 = LinkCandidate(CellReference("t2", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "separate"}), score=0.95, metric_score=0.95, year_score=0.9, scope_score=0.9)
    c2_2 = LinkCandidate(CellReference("t3", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated"}), score=0.8, metric_score=0.8, year_score=0.9, scope_score=0.9)
    
    candidates_by_slot = {
        "sel_1": (c1,),
        "tgt_1": (c2_1, c2_2)
    }
    
    selected = select_consistent_links((sel_slot, tgt_slot), candidates_by_slot)
    
    assert selected["sel_1"] == c1.reference
    assert selected["tgt_1"] == c2_2.reference # Picks the consolidated one despite lower score


def test_direct_plan_no_regression() -> None:
    # Test 2: Direct plan không regression
    slot = EvidenceSlot(
        slot_id="dir_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="value", query="metric1"),
        group_key=None
    )
    
    c1 = LinkCandidate(CellReference("t1", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated", "ticker": "AAA", "fiscal_year": "2021"}), score=0.9, metric_score=0.9, year_score=0.9, scope_score=0.9)
    c2 = LinkCandidate(CellReference("t2", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated", "ticker": "AAA", "fiscal_year": "2021"}), score=0.7, metric_score=0.7, year_score=0.9, scope_score=0.9)
    
    candidates_by_slot = {"dir_1": (c1, c2)}
    selected = select_consistent_links((slot,), candidates_by_slot)
    
    assert selected["dir_1"] == c1.reference # Highest score


def test_stronger_evidence_overrides_default_consolidated_tiebreak() -> None:
    slot = EvidenceSlot(
        slot_id="dir_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="value", query="metric1"),
        group_key=None,
    )
    separate = LinkCandidate(
        CellReference(
            "separate_table",
            row_label="metric",
            column_label="value",
            raw_value="1",
            normalized_value=1.0,
            row_index=1,
            column_index=1,
            period="2021",
            metadata={
                "scope": "separate",
                "ticker": "AAA",
                "fiscal_year": "2021",
            },
        ),
        score=0.96,
        metric_score=0.96,
        year_score=0.9,
        scope_score=0.9,
    )
    consolidated = LinkCandidate(
        CellReference(
            "consolidated_table",
            row_label="metric",
            column_label="value",
            raw_value="1",
            normalized_value=1.0,
            row_index=1,
            column_index=1,
            period="2021",
            metadata={
                "scope": "consolidated",
                "ticker": "AAA",
                "fiscal_year": "2021",
            },
        ),
        score=0.90,
        metric_score=0.90,
        year_score=0.9,
        scope_score=0.9,
    )

    selected = select_consistent_links(
        (slot,),
        {"dir_1": (separate, consolidated)},
    )

    assert selected["dir_1"] == separate.reference


def test_no_ticker_change() -> None:
    # Test 3: Không đổi ticker
    slot = EvidenceSlot(
        slot_id="dir_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="value", query="metric1"),
        group_key=None
    )
    
    # Candidate with higher score but wrong ticker
    c1 = LinkCandidate(CellReference("t1", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated", "ticker": "BBB", "fiscal_year": "2021"}), score=0.95, metric_score=0.95, year_score=0.9, scope_score=0.9)
    # Candidate with lower score but correct ticker
    c2 = LinkCandidate(CellReference("t2", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated", "ticker": "AAA", "fiscal_year": "2021"}), score=0.8, metric_score=0.8, year_score=0.9, scope_score=0.9)
    
    candidates_by_slot = {"dir_1": (c1, c2)}
    selected = select_consistent_links((slot,), candidates_by_slot)
    
    assert selected["dir_1"] == c2.reference


def test_no_year_change() -> None:
    # Test 4: Không đổi năm
    slot = EvidenceSlot(
        slot_id="dir_1",
        ticker="AAA",
        requested_year=2021,
        scope=ReportScope.UNKNOWN,
        requirement=MetricRequirement(name="value", query="metric1"),
        group_key=None
    )
    
    # Candidate with higher score but wrong year
    c1 = LinkCandidate(CellReference("t1", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2020", metadata={"scope": "consolidated", "ticker": "AAA", "fiscal_year": "2020"}), score=0.95, metric_score=0.95, year_score=0.9, scope_score=0.9)
    # Candidate with lower score but correct year
    c2 = LinkCandidate(CellReference("t2", row_label="dummy", column_label="dummy", raw_value="", normalized_value=1.0, row_index=1, column_index=1, period="2021", metadata={"scope": "consolidated", "ticker": "AAA", "fiscal_year": "2021"}), score=0.8, metric_score=0.8, year_score=0.9, scope_score=0.9)
    
    candidates_by_slot = {"dir_1": (c1, c2)}
    selected = select_consistent_links((slot,), candidates_by_slot)
    
    assert selected["dir_1"] == c2.reference

