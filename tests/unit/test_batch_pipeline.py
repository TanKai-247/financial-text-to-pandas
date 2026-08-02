from pathlib import Path

import pandas as pd

from finpandas.domain.enums import ReportType
from finpandas.domain.questions import Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import CellReference
from finpandas.pipeline.batch import _atomic_json, _load_checkpoint, _record


def _table() -> ExtractedTable:
    return ExtractedTable(
        table_id="report.txt|table_3",
        report_id="report.txt",
        dataframe=pd.DataFrame({"Chỉ tiêu": ["Doanh thu"], "2023": ["1.234"]}),
        table_ordinal=3,
        table_type=ReportType.INCOME_STATEMENT,
        unit="triệu đồng",
    )


def test_record_exports_replayable_evidence(tmp_path: Path) -> None:
    question = Question(7, "Doanh thu năm 2023?")
    table = _table()
    code = 'result = float(str(df1.iloc[0, 1]).replace(".", ""))'
    record = _record(
        question,
        1234.0,
        code,
        {table.table_id: "df1"},
        {table.table_id: table},
        tmp_path,
    )
    assert record.relevant_docs == ("report.txt",)
    assert record.relevant_tables == ("report.txt|table_4",)
    assert (tmp_path / record.evidence[0].csv_path).is_file()


def test_checkpoint_requires_matching_evidence(tmp_path: Path) -> None:
    question = Question(7, "Doanh thu năm 2023?")
    table = _table()
    record = _record(
        question,
        1234.0,
        "result = float(1234)",
        {table.table_id: "df1"},
        {table.table_id: table},
        tmp_path,
    )
    checkpoint = tmp_path / "records" / "q0007.json"
    _atomic_json(checkpoint, record.to_dict())
    assert _load_checkpoint(checkpoint, question, tmp_path) == record
    (tmp_path / record.evidence[0].csv_path).unlink()
    assert _load_checkpoint(checkpoint, question, tmp_path) is None


def test_reference_fixture_is_numeric() -> None:
    reference = CellReference("report|table_0", "Doanh thu", "2023", "1", 1)
    assert reference.normalized_value == 1
