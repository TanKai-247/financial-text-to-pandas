import json
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from finpandas.domain.exceptions import SubmissionValidationError
from finpandas.domain.questions import Question
from finpandas.domain.reports import ExtractedTable
from finpandas.submission import (
    SubmissionEvidence,
    SubmissionRecord,
    build_submission_archive,
    export_table_evidence,
    grade_submission_archive,
)


def _build(tmp_path: Path, *, answer: float = 10.0, query: str | None = None) -> Path:
    root = tmp_path / "build"
    table = ExtractedTable(
        table_id="DOC|table_0",
        report_id="DOC",
        dataframe=pd.DataFrame([["Doanh thu", 10]], columns=["column_0", "column_1"]),
        table_ordinal=0,
    )
    evidence = export_table_evidence(table, output_root=root, question_id=1, variable="df1")
    default_query = 'result = float(df1.loc[df1["column_0"].eq("Doanh thu"), "column_1"].iloc[0])'
    record = SubmissionRecord(
        id=1,
        question="Doanh thu là bao nhiêu?",
        answer=answer,
        relevant_docs=("DOC",),
        relevant_tables=("DOC|table_1",),
        evidence=(evidence,),
        pandas_query=query or default_query,
    )
    return build_submission_archive(
        [record], evidence_root=root, output_path=tmp_path / "submission.zip"
    )


def test_submission_archive_is_self_contained_and_reproducible(tmp_path: Path) -> None:
    archive = _build(tmp_path)

    with zipfile.ZipFile(archive) as package:
        assert set(package.namelist()) == {
            "submission.json",
            "data/q0001_df1_table_0.csv",
        }
        payload = json.loads(package.read("submission.json"))
        assert payload[0]["relevant_tables"] == ["DOC|table_1"]

    report = grade_submission_archive(
        str(archive), expected_questions=[Question(1, "Doanh thu là bao nhiêu?")]
    )
    assert report.valid
    assert report.passed == 1


def test_local_grader_detects_answer_mismatch(tmp_path: Path) -> None:
    report = grade_submission_archive(str(_build(tmp_path, answer=11.0)))

    assert not report.valid
    assert "returned 10.0" in report.failures[0].message


def test_local_grader_rejects_unsafe_query(tmp_path: Path) -> None:
    archive = _build(tmp_path, query='result = pd.read_csv("secret.csv").shape[0]')
    report = grade_submission_archive(str(archive))

    assert not report.valid
    assert report.failures[0].code == "UnsafeCodeError"


def test_submission_contract_rejects_zero_based_table_reference() -> None:
    with pytest.raises(SubmissionValidationError, match=r"REPORT\|table_N"):
        SubmissionRecord(
            id=1,
            question="Doanh thu?",
            answer=10.0,
            relevant_docs=("DOC",),
            relevant_tables=("DOC|0",),
            evidence=(SubmissionEvidence("df1", "data/test.csv"),),
            pandas_query="result = float(10)",
        )
