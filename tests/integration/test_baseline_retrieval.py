import json
from pathlib import Path

from finpandas.domain.questions import Question
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline import answer_lookup, retrieve_tables


def test_retrieval_pipeline_uses_next_year_comparison_report(tmp_path: Path) -> None:
    root = tmp_path / "data"
    report = (
        root
        / "financial_statements"
        / "AAA"
        / "2024"
        / "AAA_financial_statements_2024_separate"
        / "AAA_financial_statements_2024_separate_extracted.txt"
    )
    report.parent.mkdir(parents=True)
    report.write_text(
        """===== PAGE 1 =====
KẾT QUẢ HOẠT ĐỘNG KINH DOANH
<table><tr><td>Chỉ tiêu</td><td>2024</td><td>2023</td></tr>
<tr><td>Lợi nhuận sau thuế</td><td>120</td><td>100</td></tr></table>
""",
        encoding="utf-8",
    )
    (root / "questions").mkdir()
    (root / "questions" / "questions.jsonl").write_text(
        json.dumps({"id": 1, "question": "x"}), encoding="utf-8"
    )
    (root / "code_stock.csv").write_text("Mã CK,Tên công ty\nAAA,Công ty AAA\n", encoding="utf-8")

    run = retrieve_tables(
        ViFinQADataset(root),
        Question(1, "Lợi nhuận sau thuế công ty mẹ AAA năm 2023 là bao nhiêu?"),
    )

    assert run.report_count == 1
    assert run.table_count == 1
    assert run.candidates[0].table_id.endswith("table_0")
    assert "cong" not in run.candidates[0].matched_terms

    answer = answer_lookup(
        ViFinQADataset(root),
        Question(1, "Lợi nhuận sau thuế công ty mẹ AAA năm 2023 là bao nhiêu?"),
    )
    assert answer.answer == 100.0
    assert answer.link.reference.period == "2023"
