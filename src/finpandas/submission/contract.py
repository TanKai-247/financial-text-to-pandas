"""Competition submission schema and structural validation."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any

from finpandas.domain.exceptions import SubmissionValidationError
from finpandas.domain.questions import Question
from finpandas.domain.table_identity import TableIdentity

VARIABLE_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RECORD_FIELDS = {
    "id",
    "question",
    "answer",
    "relevant_docs",
    "relevant_tables",
    "evidence",
    "pandas_query",
}


@dataclass(frozen=True, slots=True)
class SubmissionEvidence:
    variable: str
    csv_path: str

    def __post_init__(self) -> None:
        if not VARIABLE_PATTERN.fullmatch(self.variable):
            raise SubmissionValidationError(f"Invalid evidence variable name: {self.variable!r}")
        path = PurePosixPath(self.csv_path)
        if (
            not self.csv_path.startswith("data/")
            or path.is_absolute()
            or ".." in path.parts
            or path.suffix.lower() != ".csv"
        ):
            raise SubmissionValidationError(
                f"Evidence path must be a relative data/*.csv path: {self.csv_path!r}"
            )

    def to_dict(self) -> dict[str, str]:
        return {"variable": self.variable, "csv_path": self.csv_path}

    @classmethod
    def from_dict(cls, value: Any) -> SubmissionEvidence:
        if not isinstance(value, dict) or set(value) != {"variable", "csv_path"}:
            raise SubmissionValidationError("Each evidence item needs variable and csv_path.")
        return cls(variable=str(value["variable"]), csv_path=str(value["csv_path"]))


@dataclass(frozen=True, slots=True)
class SubmissionRecord:
    id: int
    question: str
    answer: float
    relevant_docs: tuple[str, ...]
    relevant_tables: tuple[str, ...]
    evidence: tuple[SubmissionEvidence, ...]
    pandas_query: str

    def __post_init__(self) -> None:
        if isinstance(self.id, bool) or self.id < 0:
            raise SubmissionValidationError("Submission id must be a non-negative integer.")
        if not self.question.strip():
            raise SubmissionValidationError(f"Question {self.id} must not be empty.")
        if isinstance(self.answer, bool) or not math.isfinite(float(self.answer)):
            raise SubmissionValidationError(f"Question {self.id} answer must be finite.")
        if not self.relevant_docs or len(set(self.relevant_docs)) != len(self.relevant_docs):
            raise SubmissionValidationError(
                f"Question {self.id} needs unique, non-empty relevant_docs."
            )
        if not self.relevant_tables or len(set(self.relevant_tables)) != len(self.relevant_tables):
            raise SubmissionValidationError(
                f"Question {self.id} needs unique, non-empty relevant_tables."
            )
        if len(self.evidence) != len(self.relevant_tables):
            raise SubmissionValidationError(
                f"Question {self.id} evidence count must equal relevant_tables count."
            )
        variables = [item.variable for item in self.evidence]
        paths = [item.csv_path for item in self.evidence]
        if len(set(variables)) != len(variables) or len(set(paths)) != len(paths):
            raise SubmissionValidationError(
                f"Question {self.id} evidence variables and paths must be unique."
            )
        for reference in self.relevant_tables:
            try:
                identity = TableIdentity.parse_benchmark(reference)
            except ValueError as error:
                raise SubmissionValidationError(
                    f"Table {reference!r} must use evaluator form REPORT|table_N with N >= 1."
                ) from error
            if identity.report_id not in self.relevant_docs:
                raise SubmissionValidationError(
                    f"Table {reference!r} is not covered by relevant_docs."
                )
        if not self.pandas_query.strip():
            raise SubmissionValidationError(f"Question {self.id} pandas_query is empty.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "question": self.question,
            "answer": float(self.answer),
            "relevant_docs": list(self.relevant_docs),
            "relevant_tables": list(self.relevant_tables),
            "evidence": [item.to_dict() for item in self.evidence],
            "pandas_query": self.pandas_query,
        }

    @classmethod
    def from_dict(cls, value: Any) -> SubmissionRecord:
        if not isinstance(value, dict):
            raise SubmissionValidationError("Every submission record must be a JSON object.")
        missing = RECORD_FIELDS - set(value)
        unknown = set(value) - RECORD_FIELDS
        if missing or unknown:
            raise SubmissionValidationError(
                f"Invalid submission fields; missing={sorted(missing)}, unknown={sorted(unknown)}"
            )
        if isinstance(value["id"], bool) or not isinstance(value["id"], int):
            raise SubmissionValidationError("Submission id must be an integer.")
        if isinstance(value["answer"], bool) or not isinstance(value["answer"], (int, float)):
            raise SubmissionValidationError(f"Question {value['id']} answer must be numeric.")
        for field_name in ("relevant_docs", "relevant_tables", "evidence"):
            if not isinstance(value[field_name], list):
                raise SubmissionValidationError(f"{field_name} must be a JSON array.")
        return cls(
            id=value["id"],
            question=str(value["question"]),
            answer=float(value["answer"]),
            relevant_docs=tuple(str(item) for item in value["relevant_docs"]),
            relevant_tables=tuple(str(item) for item in value["relevant_tables"]),
            evidence=tuple(SubmissionEvidence.from_dict(item) for item in value["evidence"]),
            pandas_query=str(value["pandas_query"]),
        )


def validate_submission_records(
    records: list[SubmissionRecord], expected_questions: list[Question] | None = None
) -> None:
    ids = [record.id for record in records]
    if len(set(ids)) != len(ids):
        raise SubmissionValidationError("Submission contains duplicate question IDs.")
    if expected_questions is None:
        return
    expected = {question.id: question.text for question in expected_questions}
    actual = {record.id: record.question for record in records}
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mismatched = sorted(
        identifier
        for identifier in expected.keys() & actual
        if expected[identifier] != actual[identifier]
    )
    if missing or extra or mismatched:
        raise SubmissionValidationError(
            "Question coverage mismatch: "
            f"missing={missing[:10]}, extra={extra[:10]}, text_mismatch={mismatched[:10]}"
        )
