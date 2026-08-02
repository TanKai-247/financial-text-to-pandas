from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest

from finpandas.domain.questions import Question
from finpandas.domain.retrieval import RetrievalCandidate
from finpandas.evaluation import (
    AnnotationSet,
    create_annotation_set,
    evaluate_hierarchical_retrieval,
    load_annotation_set,
    write_annotation_set,
)
from finpandas.retrieval import HierarchicalBM25Retriever
from finpandas.retrieval.corpus_bm25 import HierarchicalSearchResult, RowCandidate

QUESTIONS = [
    Question(1, "Doanh thu của ACB năm 2022 là bao nhiêu?"),
    Question(2, "ROE của ACB năm 2022 là bao nhiêu?"),
    Question(3, "So sánh lợi nhuận ACB năm 2021 và 2022."),
]
COMPANIES = {"ACB": "Ngân hàng Á Châu"}


def _annotated_file(tmp_path: Path) -> tuple[Path, AnnotationSet]:
    annotation_set = create_annotation_set(QUESTIONS, COMPANIES, sample_size=3, seed=9)
    path = write_annotation_set(annotation_set, tmp_path / "annotations.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    target = next(item for item in payload["annotations"] if item["question_id"] == 1)
    target.update(
        {
            "status": "annotated",
            "relevant_report_ids": ["report-1"],
            "relevant_table_ids": ["report-1|table_2"],
            "relevant_rows": [{"table_id": "report-1|table_2", "row_index": 4}],
        }
    )
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path, annotation_set


def test_annotation_sample_is_deterministic_and_stratified(tmp_path: Path) -> None:
    first = create_annotation_set(QUESTIONS, COMPANIES, sample_size=2, seed=7)
    second = create_annotation_set(QUESTIONS, COMPANIES, sample_size=2, seed=7)
    assert first == second
    assert len(first.annotations) == 2
    assert all(item.status == "pending" for item in first.annotations)
    path = write_annotation_set(first, tmp_path / "dev.json")
    assert load_annotation_set(path, questions=QUESTIONS) == first


def test_annotation_loader_rejects_incomplete_annotated_item(tmp_path: Path) -> None:
    annotation_set = create_annotation_set(QUESTIONS, COMPANIES, sample_size=1)
    path = write_annotation_set(annotation_set, tmp_path / "dev.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["annotations"][0]["status"] = "annotated"
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="requires relevant report and table"):
        load_annotation_set(path, questions=QUESTIONS)


def test_evaluator_rejects_template_without_judgments() -> None:
    annotation_set = create_annotation_set(QUESTIONS, COMPANIES, sample_size=2)
    with pytest.raises(ValueError, match="no annotated questions"):
        evaluate_hierarchical_retrieval(
            annotation_set,
            QUESTIONS,
            COMPANIES,
            cast(HierarchicalBM25Retriever, _FakeRetriever()),
        )


class _FakeRetriever:
    def search(self, query: str, **_: object) -> HierarchicalSearchResult:
        assert "doanh thu" in query.lower()
        return HierarchicalSearchResult(
            reports_considered=2,
            tables_considered=2,
            report_ids=("wrong-report", "report-1"),
            table_candidates=(
                RetrievalCandidate("wrong|table_1", "wrong-report", 1.0, 1),
                RetrievalCandidate("report-1|table_2", "report-1", 0.8, 2),
            ),
            row_candidates=(
                RowCandidate("wrong|table_1", "wrong-report", 1, "Khác", 1.0),
                RowCandidate("report-1|table_2", "report-1", 4, "Doanh thu", 0.9),
            ),
        )


def test_evaluator_computes_stage_recall_and_mrr(tmp_path: Path) -> None:
    path, _ = _annotated_file(tmp_path)
    annotation_set = load_annotation_set(path, questions=QUESTIONS)
    result = evaluate_hierarchical_retrieval(
        annotation_set,
        QUESTIONS,
        COMPANIES,
        cast(HierarchicalBM25Retriever, _FakeRetriever()),
    )
    assert result.evaluated_questions == 1
    assert result.skipped_questions == 0
    assert result.pending_questions == 2
    assert result.report.recall_at_k == {1: 0.0, 3: 1.0, 5: 1.0}
    assert result.report.mrr == 0.5
    assert result.table.recall_at_k[1] == 0.0
    assert result.table.recall_at_k[5] == 1.0
    assert result.row.evaluated == 1
    assert result.row.mrr == 0.5
