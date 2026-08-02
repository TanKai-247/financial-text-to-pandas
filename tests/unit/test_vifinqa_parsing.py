from finpandas.document_parsing import parse_inline_tables, parse_pages
from finpandas.domain.reports import RawReport


def test_pages_and_html_tables_retain_provenance() -> None:
    text = """===== PAGE 1 =====
Đơn vị tính: triệu đồng
BẢNG CÂN ĐỐI
<table><tr><th>Chỉ tiêu</th><th colspan="2">Năm</th></tr>
<tr><td rowspan="2">Doanh thu</td><td>2024</td><td>1.234</td></tr>
<tr><td>2023</td><td>(900)</td></tr></table>
===== PAGE 2 =====
[Non-Text]
"""
    report = RawReport("AAA_2024", "AAA.txt", text, text.splitlines())

    pages = parse_pages(report)
    tables = parse_inline_tables(report)

    assert [page.page_number for page in pages] == [1, 2]
    assert len(tables) == 1
    assert tables[0].source is not None
    assert tables[0].source.page_hint == 1
    assert tables[0].title == "BẢNG CÂN ĐỐI"
    assert tables[0].dataframe.shape == (3, 3)
    assert tables[0].dataframe.iloc[2, 0] == "Doanh thu"
    assert tables[0].table_ordinal == 0
    assert tables[0].table_id == "AAA_2024|table_0"


def test_skipped_table_does_not_shift_source_ordinal() -> None:
    text = "<table></table>\n<table><tr><td>valid</td></tr></table>"
    report = RawReport("DOC", "DOC.txt", text, text.splitlines())

    tables = parse_inline_tables(report)

    assert len(tables) == 1
    assert tables[0].table_ordinal == 1
    assert tables[0].table_id == "DOC|table_1"


def test_empty_page_retains_a_valid_source_span() -> None:
    text = "===== PAGE 1 =====\n===== PAGE 2 =====\ncontent"
    report = RawReport("DOC", "DOC.txt", text, text.splitlines())

    pages = parse_pages(report)

    assert len(pages) == 2
    assert pages[0].source.end_line >= pages[0].source.start_line


def test_implausible_html_span_is_neutralized_and_flagged() -> None:
    text = "<table><tr><td rowspan='927'>Doanh thu</td><td>100</td></tr></table>"
    report = RawReport("DOC", "DOC.txt", text, text.splitlines())

    table = parse_inline_tables(report)[0]

    assert table.dataframe.shape == (1, 2)
    assert table.metadata["repaired_span_count"] == 1
