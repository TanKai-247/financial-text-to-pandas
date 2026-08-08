import pandas as pd

from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import QueryIntent, Question
from finpandas.domain.reports import ExtractedTable
from finpandas.schema_linking import link_table_cells


def test_schema_linker_selects_exact_metric_and_period() -> None:
    table = ExtractedTable(
        table_id="VJC_2018|table_4",
        report_id="VJC_2018",
        dataframe=pd.DataFrame(
            [
                ["", "2018VND", "2017VND"],
                ["Lãi tiền gửi và cho vay", "221.386.370.627", "70.603.613.358"],
                ["Lãi tiền gửi", "208.253.201.298", "69.917.578.051"],
            ],
            columns=["column_0", "column_1", "column_2"],
        ),
        table_ordinal=4,
    )
    intent = QueryIntent(
        tickers=["VJC"],
        periods=["2018"],
        metrics=["lai tien gui"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.SEPARATE,
        output_unit="triệu đồng",
    )

    candidates = link_table_cells(Question(1, "Lãi tiền gửi VJC năm 2018?"), intent, [table])

    best = candidates[0].reference
    assert best.row_label == "Lãi tiền gửi"
    assert best.row_index == 2
    assert best.column_index == 1
    assert best.period == "2018"
    assert best.unit == "đồng"
    assert best.normalized_value == 208_253_201_298


def test_schema_linker_rejects_concatenated_percentage_cell() -> None:
    table = ExtractedTable(
        table_id="AAA_2024|table_0",
        report_id="AAA_2024",
        dataframe=pd.DataFrame(
            [["", "2024"], ["Tỷ lệ sở hữu", "30%30%30%"]],
            columns=["column_0", "column_1"],
        ),
        table_ordinal=0,
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2024"],
        metrics=["ty le so huu"],
        operation=OperationType.LOOKUP,
        output_unit="%",
    )

    candidates = link_table_cells(Question(1, "Tỷ lệ sở hữu AAA năm 2024?"), intent, [table])

    assert candidates == []


def test_schema_linker_infers_label_after_sequence_column() -> None:
    table = ExtractedTable(
        table_id="AAA_2024|table_1",
        report_id="AAA_2024",
        dataframe=pd.DataFrame(
            [
                ["STT", "Loại chi phí", "2024"],
                ["1", "Chi phí lương", "1.250"],
                ["2", "Chi phí khác", "500"],
            ],
            columns=["column_0", "column_1", "column_2"],
        ),
        table_ordinal=1,
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2024"],
        metrics=["chi phi luong"],
        operation=OperationType.LOOKUP,
    )

    candidates = link_table_cells(Question(1, "Chi phí lương AAA năm 2024?"), intent, [table])

    assert candidates[0].reference.row_label == "Chi phí lương"
    assert candidates[0].reference.row_index == 1
    assert candidates[0].reference.column_index == 2


def test_schema_linker_uses_opening_balance_for_prior_year() -> None:
    table = ExtractedTable(
        table_id="AAA_2022|table_1",
        report_id="AAA_2022",
        dataframe=pd.DataFrame(
            [
                ["Chỉ tiêu", "31/12/2022 VND", "1/1/2022 VND"],
                ["Vốn chủ sở hữu", "120", "100"],
            ]
        ),
        table_ordinal=1,
        metadata={"fiscal_year": 2022, "scope": "separate"},
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2021"],
        metrics=["von chu so huu"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.SEPARATE,
    )

    candidates = link_table_cells(Question(1, "Vốn chủ sở hữu cuối năm 2021?"), intent, [table])

    assert candidates[0].reference.column_index == 2
    assert candidates[0].reference.normalized_value == 100


def test_schema_linker_prefers_percentage_cell_for_percentage_lookup() -> None:
    table = ExtractedTable(
        table_id="AAA_2022|table_2",
        report_id="AAA_2022",
        dataframe=pd.DataFrame(
            [
                ["Công ty", "% sở hữu", "Giá gốc VND"],
                ["Công ty con ABC", "60%", "1.000.000"],
            ]
        ),
        table_ordinal=2,
        title="Tại ngày 31/12/2022",
        metadata={"fiscal_year": 2022, "scope": "separate"},
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2022"],
        metrics=["ty le so huu abc"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.SEPARATE,
        output_unit="%",
    )

    candidates = link_table_cells(Question(1, "Tỷ lệ sở hữu ABC cuối năm 2022?"), intent, [table])

    assert candidates[0].reference.column_index == 1
    assert candidates[0].reference.unit == "%"


def test_schema_linker_falls_back_to_total_label_in_first_column() -> None:
    table = ExtractedTable(
        table_id="AAA_2025|table_3",
        report_id="AAA_2025",
        dataframe=pd.DataFrame(
            [
                ["", "Chuc danh", "Cong thu nhap"],
                ["Nam nay", "Nam nay", "Nam nay"],
                ["Ong A", "Tong giam doc", "100"],
                ["Nam truoc", "Nam truoc", "Nam truoc"],
                ["Ong A", "Tong giam doc", "90"],
                ["Cong", "", "90"],
            ]
        ),
        table_ordinal=3,
        title="Thu nhap thanh vien quan ly chu chot",
        metadata={"fiscal_year": 2025, "scope": "consolidated"},
    )
    intent = QueryIntent(
        tickers=["AAA"],
        periods=["2024"],
        metrics=["thu nhap thanh vien quan ly chu chot"],
        operation=OperationType.LOOKUP,
        scope=ReportScope.CONSOLIDATED,
    )

    candidates = link_table_cells(
        Question(1, "Tong thu nhap quan ly chu chot nam 2024?"),
        intent,
        [table],
    )

    best = candidates[0].reference
    assert best.row_label == "Cong"
    assert best.row_index == 5
    assert best.column_index == 2
    assert best.normalized_value == 90
