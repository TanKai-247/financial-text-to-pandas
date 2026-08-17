from __future__ import annotations

import json
import sqlite3
import zlib
from pathlib import Path

from finpandas.document_parsing import parse_inline_tables
from finpandas.domain.reports import RawReport
from finpandas.ingestion import ViFinQADataset
from finpandas.normalization import normalize_table_cells, normalize_unit, parse_vietnamese_number
from finpandas.preprocessing import build_cell_catalog


def _table(html: str, context: str = "Đơn vị tính: triệu đồng"):
    text = f"===== PAGE 1 =====\n{context}\nBẢNG CÂN ĐỐI KẾ TOÁN\n{html}"
    report = RawReport("AAA_2024", "AAA.txt", text, text.splitlines())
    return parse_inline_tables(report)[0]


def test_rowspan_colspan_combination_is_rectangular_and_deterministic() -> None:
    table = _table(
        """<table>
        <tr><th rowspan="2">Chỉ tiêu</th><th colspan="2">Tổng cộng</th></tr>
        <tr><th>2024</th><th>2023</th></tr>
        <tr><td>Doanh thu</td><td>15.230.000</td><td>12.000.000</td></tr>
        </table>"""
    )
    assert table.dataframe.shape == (3, 3)
    assert all(len(row) == 3 for row in table.dataframe.itertuples(index=False, name=None))
    assert table.metadata["header_row_count"] == 2
    assert table.metadata["column_paths"][1] == ["Tổng cộng", "2024"]
    assert table.metadata["column_labels_flat"][1] == "Tổng cộng | 2024"
    assert table.dataframe.iat[2, 1] == "15.230.000"


def test_irregular_rows_are_aligned_without_shifting_values() -> None:
    table = _table(
        "<table><tr><td>A</td><td>B</td><td>C</td></tr>"
        "<tr><td>Doanh thu</td><td>100</td></tr></table>"
    )
    assert table.dataframe.shape == (2, 3)
    assert table.dataframe.iat[1, 1] == "100"
    assert table.dataframe.iat[1, 2] == ""


def test_html_entities_whitespace_and_raw_value_are_preserved() -> None:
    table = _table(
        "<table><tr><td>Chỉ&nbsp;tiêu</td><td>2024</td></tr>"
        "<tr><td>Tiền mặt</td><td>  15.230.000  </td></tr></table>"
    )
    cells = normalize_table_cells(table)
    value = next(cell for cell in cells if cell.row_index == 1 and cell.column_index == 1)
    assert table.dataframe.iat[0, 0] == "Chỉ tiêu"
    assert value.raw_value == "  15.230.000  "
    assert value.normalized_value == 15_230_000


def test_row_hierarchy_propagates_context_without_rewriting_label() -> None:
    table = _table(
        """<table><tr><th>Chỉ tiêu</th><th>2024</th></tr>
        <tr><td>TÀI SẢN NGẮN HẠN</td><td></td></tr>
        <tr><td>I. Tiền</td><td></td></tr>
        <tr><td>Tiền mặt</td><td>500.000</td></tr></table>"""
    )
    assert table.metadata["row_paths"][3] == ["TÀI SẢN NGẮN HẠN", "I. Tiền", "Tiền mặt"]
    assert table.dataframe.iat[3, 0] == "Tiền mặt"
    cell = next(
        cell
        for cell in normalize_table_cells(table)
        if cell.row_index == 3 and cell.column_index == 1
    )
    assert cell.row_label == "Tiền mặt"
    assert cell.row_path[-1] == "Tiền mặt"


def test_authoritative_vietnamese_numeric_cases() -> None:
    assert parse_vietnamese_number("15.230.000") == 15_230_000
    assert parse_vietnamese_number("12,5") == 12.5
    assert parse_vietnamese_number("(500.000)") == -500_000
    assert parse_vietnamese_number("-") is None
    assert parse_vietnamese_number("") is None


def test_unit_contract_preserves_raw_canonical_currency_and_scale() -> None:
    million = normalize_unit("Đơn vị tính: Triệu VNĐ", source="table_context")
    assert million.raw_unit == "Triệu VNĐ"
    assert million.canonical_unit == "triệu đồng"
    assert million.currency == "VND"
    assert million.scale == 1e6
    assert normalize_unit("Currency: USD").currency == "USD"
    assert normalize_unit("Đơn vị: %").canonical_unit == "%"
    assert normalize_unit("không ghi đơn vị").canonical_unit is None


def _mini_dataset(tmp_path: Path) -> ViFinQADataset:
    root = tmp_path / "vifinqa"
    report_id = "AAA_financial_statements_2024_consolidated"
    report = root / "financial_statements/AAA/2024" / report_id / f"{report_id}_extracted.txt"
    report.parent.mkdir(parents=True)
    report.write_text(
        "===== PAGE 1 =====\nĐơn vị tính: triệu đồng\nBẢNG CÂN ĐỐI KẾ TOÁN\n"
        "<table><tr><th>Chỉ tiêu</th><th>2024</th></tr>"
        "<tr><td>Doanh thu</td><td>1.234</td></tr></table>",
        encoding="utf-8",
    )
    (root / "questions").mkdir()
    (root / "questions/questions.jsonl").write_text(
        '{"id":1,"question":"Doanh thu AAA năm 2024?"}\n', encoding="utf-8"
    )
    (root / "code_stock.csv").write_text("Mã CK,Tên công ty\nAAA,CTCP An Phát\n", encoding="utf-8")
    return ViFinQADataset(root)


def test_cell_catalog_ids_source_links_and_retrieval_text_are_synchronized(tmp_path: Path) -> None:
    result = build_cell_catalog(_mini_dataset(tmp_path), tmp_path / "catalog")
    assert result.documents == 1
    assert result.tables == 1
    with sqlite3.connect(result.database_path) as connection:
        table = connection.execute(
            "SELECT table_id, source_path, retrieval_text_zlib FROM table_catalog"
        ).fetchone()
        cells = connection.execute(
            "SELECT cell_id, table_id, raw_value, numeric_value FROM cell_catalog ORDER BY cell_id"
        ).fetchall()
        assert (
            connection.execute("SELECT COUNT(DISTINCT table_id) FROM table_catalog").fetchone()[0]
            == 1
        )
        assert connection.execute("SELECT COUNT(DISTINCT cell_id) FROM cell_catalog").fetchone()[
            0
        ] == len(cells)
    assert table is not None and Path(table[1]).is_file()
    assert "Rows:" in zlib.decompress(table[2]).decode("utf-8")
    assert any(row[2] == "1.234" and row[3] == 1234.0 for row in cells)
    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    assert manifest["numeric_cells"] == len(cells)
