"""Unit tests for Financial Metric Ontology (A4)."""

from finpandas.domain.ontology import evaluate_ontology_match


def test_borrowings_not_penalized():
    assert (
        evaluate_ontology_match(
            "Tổng vay và nợ thuê tài chính",
            "Tổng vay và nợ thuê tài chính",
        )
        > 0
    )


def test_debt_equity_question_accepts_liabilities():
    assert (
        evaluate_ontology_match(
            "Tỷ lệ nợ phải trả trên vốn chủ sở hữu",
            "Tổng nợ phải trả",
        )
        > 0
    )


def test_multi_revenue_question_accepts_financial_revenue():
    assert (
        evaluate_ontology_match(
            "Chênh lệch doanh thu thuần và doanh thu tài chính",
            "Doanh thu hoạt động tài chính",
        )
        > 0
    )


def test_parent_equity_not_equal_total_equity():
    parent_score = evaluate_ontology_match(
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
    )

    total_score = evaluate_ontology_match(
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
        "Tổng vốn chủ sở hữu",
    )

    assert parent_score > total_score


def test_net_revenue_rejects_financial_revenue():
    assert (
        evaluate_ontology_match(
            "Doanh thu thuần",
            "Doanh thu hoạt động tài chính",
        )
        < 0
    )
