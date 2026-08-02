from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import Question
from finpandas.normalization import parse_vietnamese_number
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import BM25TableIndex, TableDocument


def test_vietnamese_number_normalization() -> None:
    assert parse_vietnamese_number("1.234.567") == 1_234_567
    assert parse_vietnamese_number("(1.234)") == -1234
    assert parse_vietnamese_number("12,5%") == 12.5
    assert parse_vietnamese_number("Không áp dụng") is None


def test_query_intent_uses_company_year_scope_and_operation() -> None:
    question = Question(
        1,
        "Lợi nhuận trung bình của công ty mẹ CTCP Nhựa An Phát Xanh (AAA) "
        "trong năm 2023 và 2024 là bao nhiêu tỷ đồng?",
    )
    intent = parse_query_intent(question, {"AAA": "CTCP Nhựa An Phát Xanh"})

    assert intent.tickers == ["AAA"]
    assert intent.periods == ["2023", "2024"]
    assert intent.scope == ReportScope.SEPARATE
    assert intent.operation == OperationType.AVERAGE
    assert intent.output_unit == "tỷ đồng"


def test_bm25_search_supports_metadata_filters() -> None:
    index = BM25TableIndex(
        [
            TableDocument("a", "aaa-2024", "Doanh thu thuần 1.000", "AAA", 2024),
            TableDocument("b", "bbb-2023", "Doanh thu thuần 900", "BBB", 2023),
        ]
    )

    results = index.search("doanh thu", tickers={"AAA"}, years={2024})

    assert [result.table_id for result in results] == ["a"]
    assert results[0].rank == 1
