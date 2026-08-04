import json
import sqlite3
from pathlib import Path

import pytest

from finpandas.benchmark import audit_corpus, write_corpus_audit
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline import retrieve_tables_from_corpus
from finpandas.retrieval import CorpusBM25IndexBuilder, HierarchicalBM25Retriever
from finpandas.storage import CorpusBuilder, CorpusStore


def _dataset(tmp_path: Path) -> tuple[ViFinQADataset, Path, str]:
    root = tmp_path / "vifinqa"
    report_id = "AAA_financial_statements_2024_consolidated"
    report_path = (
        root / "financial_statements" / "AAA" / "2024" / report_id / f"{report_id}_extracted.txt"
    )
    report_path.parent.mkdir(parents=True)
    report_path.write_text(
        """===== PAGE 1 =====
Đơn vị tính: triệu đồng
BẢNG KẾT QUẢ
<table><tr><th>Chỉ tiêu</th><th>2024</th></tr>
<tr><td>Doanh thu</td><td>1.234</td></tr></table>
""",
        encoding="utf-8",
    )
    (root / "questions").mkdir()
    (root / "questions" / "questions.jsonl").write_text(
        '{"id": 1, "question": "Doanh thu AAA năm 2024?"}\n', encoding="utf-8"
    )
    (root / "code_stock.csv").write_text("Mã CK,Tên công ty\nAAA,CTCP An Phát\n", encoding="utf-8")
    return ViFinQADataset(root), report_path, report_id


def test_corpus_builder_persists_three_layers_and_resumes(tmp_path: Path) -> None:
    dataset, report_path, report_id = _dataset(tmp_path)
    output = tmp_path / "corpus"
    builder = CorpusBuilder(dataset, output)

    first = builder.build()
    assert first.built_reports == 1
    assert first.failed_reports == 0
    assert first.report_count == 1
    assert first.table_count == 1
    assert first.cell_count == 4

    store = CorpusStore(first.database_path)
    raw = store.load_raw_report(report_id)
    wide = store.load_wide_table(f"{report_id}|table_0")
    cells = store.load_long_cells(f"{report_id}|table_0")
    assert raw == report_path.read_text(encoding="utf-8")
    assert wide.shape == (2, 2)
    assert wide.iloc[1, 0] == "Doanh thu"
    assert cells.loc[3, "numeric_value"] == 1234.0
    assert cells.loc[3, "period"] == "2024"

    with sqlite3.connect(first.database_path) as connection:
        table = connection.execute(
            """
            SELECT dashboard_reference, internal_fingerprint, raw_html,
                   quality_flags_json, retrieval_eligible, quality_version
            FROM tables
            """
        ).fetchone()
    assert table is not None
    assert table[0] == f"{report_id}|table_0"
    assert len(table[1]) == 64
    assert table[2].startswith("<table>")
    assert "explicit_header_cells" in table[3]
    assert table[4] == 1
    assert table[5] == 1

    second = builder.build()
    assert second.built_reports == 0
    assert second.skipped_reports == 1
    assert second.table_count == first.table_count
    assert second.cell_count == first.cell_count
    manifest = json.loads(second.manifest_path.read_text(encoding="utf-8"))
    assert manifest["representations"] == {
        "long": "cells",
        "raw": "reports.raw_text_zlib + tables.raw_html",
        "wide": "tables.wide_json",
    }


def test_corpus_builder_rebuilds_a_changed_report(tmp_path: Path) -> None:
    dataset, report_path, _ = _dataset(tmp_path)
    builder = CorpusBuilder(dataset, tmp_path / "corpus")
    builder.build()
    report_path.write_text(
        report_path.read_text(encoding="utf-8").replace("1.234", "2.500"),
        encoding="utf-8",
    )

    rebuilt = builder.build()

    assert rebuilt.built_reports == 1
    assert rebuilt.skipped_reports == 0
    assert rebuilt.table_count == 1
    assert rebuilt.cell_count == 4


def test_corpus_builder_preserves_oversized_ocr_number(tmp_path: Path) -> None:
    dataset, report_path, report_id = _dataset(tmp_path)
    oversized = "9" * 400
    report_path.write_text(
        report_path.read_text(encoding="utf-8").replace("1.234", oversized),
        encoding="utf-8",
    )

    result = CorpusBuilder(dataset, tmp_path / "corpus").build()
    cells = CorpusStore(result.database_path).load_long_cells(f"{report_id}|table_0")

    assert result.failed_reports == 0
    assert cells.loc[3, "numeric_value"] != cells.loc[3, "numeric_value"]
    assert cells.loc[3, "numeric_text"] == oversized
    assert "oversized_numeric_value" in cells.loc[3, "quality_flags_json"]


def test_corpus_audit_reports_parser_and_value_quality(tmp_path: Path) -> None:
    dataset, _, _ = _dataset(tmp_path)
    result = CorpusBuilder(dataset, tmp_path / "corpus").build()

    audit = audit_corpus(result.database_path, reference_table_count=2, sample_limit=3)
    output = write_corpus_audit(audit, tmp_path / "audit.json")

    assert audit.corpus["integrity"] == "ok"
    assert audit.parsing["raw_complete_tables"] == 1
    assert audit.parsing["complete_but_not_persisted"] == 0
    assert audit.parsing["reference_delta"] == -1
    assert audit.structure["rows_per_table"]["p50"] == 2
    assert audit.values["numeric_cells"] == 2
    assert audit.values["tables_without_numeric_cells"] == 0
    assert audit.quality["retrieval_eligible_tables"] == 1
    assert json.loads(output.read_text(encoding="utf-8"))["schema_version"] == "1.1"


def test_persistent_bm25_index_searches_report_table_and_row_layers(tmp_path: Path) -> None:
    dataset, _, report_id = _dataset(tmp_path)
    corpus = CorpusBuilder(dataset, tmp_path / "corpus").build()
    index = CorpusBM25IndexBuilder(corpus.database_path, tmp_path / "index").build()

    assert index.report_documents == 1
    assert index.table_documents == 1
    assert index.row_documents == 2
    search = HierarchicalBM25Retriever(index.database_path, corpus.database_path).search(
        "doanh thu", tickers=("AAA",), years=(2024,)
    )
    assert search.report_ids == (report_id,)
    assert search.table_candidates[0].table_id == f"{report_id}|table_0"
    assert search.row_candidates[0].row_label == "Doanh thu"

    run = retrieve_tables_from_corpus(
        dataset,
        str(corpus.database_path),
        str(index.database_path),
        dataset.load_questions()[0],
    )
    assert run.table_count == 1
    assert run.tables[run.candidates[0].table_id].dataframe.shape == (2, 2)

    with sqlite3.connect(corpus.database_path) as connection:
        connection.execute("UPDATE corpus_meta SET value = '999' WHERE key = 'quality_version'")
    with pytest.raises(ValueError, match="quality_version"):
        HierarchicalBM25Retriever(index.database_path, corpus.database_path)
