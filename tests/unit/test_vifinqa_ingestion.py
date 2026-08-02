import json
from pathlib import Path

import pytest

from finpandas.domain.enums import ReportScope
from finpandas.domain.exceptions import DataIngestionError
from finpandas.ingestion import ViFinQADataset


def _dataset(tmp_path: Path) -> ViFinQADataset:
    root = tmp_path / "data"
    report = (
        root
        / "financial_statements"
        / "AAA"
        / "2024"
        / "AAA_financial_statements_2024_consolidated"
        / "AAA_financial_statements_2024_consolidated_extracted.txt"
    )
    report.parent.mkdir(parents=True)
    report.write_text("===== PAGE 1 =====\nBáo cáo", encoding="utf-8")
    (root / "questions").mkdir()
    (root / "questions" / "questions.jsonl").write_text(
        json.dumps({"id": 1, "question": "Doanh thu AAA năm 2024?"}, ensure_ascii=False),
        encoding="utf-8",
    )
    (root / "code_stock.csv").write_text(
        "Mã CK,Tên công ty\nAAA,CTCP Nhựa An Phát Xanh\n", encoding="utf-8"
    )
    return ViFinQADataset(root)


def test_catalog_and_report_metadata(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    dataset.validate()
    descriptor = next(dataset.iter_descriptors())

    assert descriptor.ticker == "AAA"
    assert descriptor.fiscal_year == 2024
    assert descriptor.scope == ReportScope.CONSOLIDATED
    assert dataset.load_questions()[0].text.startswith("Doanh thu")
    assert dataset.load_companies()["AAA"] == "CTCP Nhựa An Phát Xanh"

    report, metadata = dataset.load_report(descriptor)
    assert report.checksum
    assert metadata.scope == ReportScope.CONSOLIDATED


def test_invalid_layout_is_reported(tmp_path: Path) -> None:
    with pytest.raises(DataIngestionError, match="missing"):
        ViFinQADataset(tmp_path).validate()
