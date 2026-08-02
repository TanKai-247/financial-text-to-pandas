from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import cast

import pandas as pd

from finpandas.domain.questions import Question
from finpandas.domain.reports import ExtractedTable
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.domain.source import SourceSpan
from finpandas.evaluation import (
    apply_workbench_review,
    build_annotation_workbench,
    create_annotation_set,
    load_annotation_set,
)
from finpandas.retrieval import HierarchicalBM25Retriever
from finpandas.retrieval.corpus_bm25 import HierarchicalSearchResult, RowCandidate

QUESTION = Question(1, "Doanh thu của ACB năm 2022 là bao nhiêu?")
COMPANIES = {"ACB": "Ngân hàng Á Châu"}
TABLE_ID = "report-1|table_2"


class _FakeRetriever:
    def search(self, query: str, **_: object) -> HierarchicalSearchResult:
        assert "doanh thu" in query.lower()
        return HierarchicalSearchResult(
            reports_considered=1,
            tables_considered=1,
            report_ids=("report-1",),
            table_candidates=(RetrievalCandidate(TABLE_ID, 1.0, report_id="report-1", rank=1),),
            row_candidates=(RowCandidate(TABLE_ID, "report-1", 8, "Doanh thu", 1.0),),
        )


class _FakeStore:
    def __init__(self, _: object) -> None:
        pass

    def load_extracted_table(self, table_id: str) -> ExtractedTable:
        assert table_id == TABLE_ID
        return ExtractedTable(
            table_id=TABLE_ID,
            report_id="report-1",
            dataframe=pd.DataFrame(
                {"Chỉ tiêu": [f"Dòng {index}" for index in range(12)], "2022": range(12)}
            ),
            table_ordinal=2,
            title="Kết quả kinh doanh",
            source=SourceSpan("report-1", "report.txt", 1, 20, page_hint=3),
        )


def _corpus_database(path: Path) -> Path:
    with sqlite3.connect(path) as connection:
        connection.executescript(
            """
            CREATE TABLE reports(report_id TEXT PRIMARY KEY);
            CREATE TABLE tables(table_id TEXT PRIMARY KEY, report_id TEXT NOT NULL);
            CREATE TABLE cells(table_id TEXT NOT NULL, row_index INTEGER NOT NULL);
            INSERT INTO reports VALUES ('report-1');
            INSERT INTO tables VALUES ('report-1|table_2', 'report-1');
            INSERT INTO cells VALUES ('report-1|table_2', 8);
            """
        )
    return path


def test_workbench_exports_review_cards_and_focused_evidence(
    tmp_path: Path, monkeypatch: object
) -> None:
    monkeypatch.setattr(  # type: ignore[attr-defined]
        "finpandas.evaluation.workbench.CorpusStore", _FakeStore
    )
    annotation_set = create_annotation_set([QUESTION], COMPANIES, sample_size=1)
    result = build_annotation_workbench(
        annotation_set,
        [QUESTION],
        COMPANIES,
        cast(HierarchicalBM25Retriever, _FakeRetriever()),
        tmp_path / "unused.sqlite",
        tmp_path / "workbench",
    )
    assert result.question_count == 1
    assert result.candidate_count == 1
    with result.review_path.open(encoding="utf-8-sig", newline="") as file:
        row = next(csv.DictReader(file))
    assert row["table_id"] == TABLE_ID
    assert row["suggested_rows"] == "8"
    preview = pd.read_csv(result.output_root / row["evidence_csv"])
    assert 8 in set(preview["__source_row_index"])
    assert (result.output_root / "questions" / "q0001.md").is_file()


def test_review_import_requires_explicit_accept_and_validates_corpus(
    tmp_path: Path, monkeypatch: object
) -> None:
    monkeypatch.setattr(  # type: ignore[attr-defined]
        "finpandas.evaluation.workbench.CorpusStore", _FakeStore
    )
    annotation_set = create_annotation_set([QUESTION], COMPANIES, sample_size=1)
    bundle = build_annotation_workbench(
        annotation_set,
        [QUESTION],
        COMPANIES,
        cast(HierarchicalBM25Retriever, _FakeRetriever()),
        tmp_path / "unused.sqlite",
        tmp_path / "workbench",
    )
    with bundle.review_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames
        rows = list(reader)
    assert fields is not None
    rows[0]["decision"] = "accept"
    rows[0]["selected_rows"] = "8"
    with bundle.review_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    corpus = _corpus_database(tmp_path / "corpus.sqlite")
    result = apply_workbench_review(
        annotation_set,
        bundle.review_path,
        tmp_path / "reviewed.json",
        questions=[QUESTION],
        corpus_database=corpus,
    )
    assert result.annotated == 1
    reviewed = load_annotation_set(result.output_path, questions=[QUESTION], corpus_database=corpus)
    assert reviewed.annotations[0].relevant_table_ids == (TABLE_ID,)
    assert reviewed.annotations[0].relevant_rows[0].row_index == 8
