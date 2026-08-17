"""Offline preflight grader for submission structure and reproducibility."""

from __future__ import annotations

import ast
import json
import math
import numbers
import zipfile
from dataclasses import dataclass
from io import BytesIO
from pathlib import PurePosixPath
from typing import Any

import pandas as pd  # type: ignore[import-untyped]

from finpandas.domain.exceptions import SubmissionValidationError, UnsafeCodeError
from finpandas.domain.questions import Question
from finpandas.submission.contract import SubmissionRecord, validate_submission_records

MAX_ARCHIVE_ENTRIES = 10_000
MAX_ARCHIVE_BYTES = 1_000_000_000
MAX_CSV_BYTES = 50_000_000
MAX_QUERY_CHARS = 20_000
SAFE_BUILTINS: dict[str, Any] = {
    "abs": abs,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "round": round,
    "str": str,
    "sum": sum,
}
SAFE_METHODS = {
    "abs",
    "agg",
    "astype",
    "between",
    "dropna",
    "eq",
    "fillna",
    "groupby",
    "idxmax",
    "idxmin",
    "isin",
    "item",
    "max",
    "mean",
    "median",
    "min",
    "nlargest",
    "nsmallest",
    "replace",
    "reset_index",
    "round",
    "sort_values",
    "squeeze",
    "startswith",
    "endswith",
    "find",
    "rfind",
    "split",
    "rsplit",
    "count",
    "lower",
    "strip",
    "sum",
    "to_numpy",
}
SAFE_PROPERTIES = {"at", "columns", "iat", "iloc", "index", "loc", "shape", "str", "values"}
SAFE_PANDAS_CALLS = {"isna", "notna", "Series", "to_numeric"}
FORBIDDEN_NODES = (
    ast.AsyncFor,
    ast.AsyncFunctionDef,
    ast.AsyncWith,
    ast.Await,
    ast.ClassDef,
    ast.Delete,
    ast.For,
    ast.FunctionDef,
    ast.Global,
    ast.Import,
    ast.ImportFrom,
    ast.Lambda,
    ast.Nonlocal,
    ast.Raise,
    ast.Try,
    ast.While,
    ast.With,
    ast.Yield,
    ast.YieldFrom,
)


@dataclass(frozen=True, slots=True)
class GradeFailure:
    question_id: int | None
    code: str
    message: str


@dataclass(frozen=True, slots=True)
class LocalGradeReport:
    total: int
    passed: int
    failures: tuple[GradeFailure, ...]

    @property
    def valid(self) -> bool:
        return not self.failures and self.total == self.passed


class _SafetyVisitor(ast.NodeVisitor):
    def __init__(self, variables: set[str]) -> None:
        self.variables = variables
        self.assigned: set[str] = set()

    def visit(self, node: ast.AST) -> Any:
        if isinstance(node, FORBIDDEN_NODES):
            raise UnsafeCodeError(f"Forbidden syntax: {type(node).__name__}")
        return super().visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id.startswith("__"):
            raise UnsafeCodeError(f"Forbidden name: {node.id}")
        if isinstance(node.ctx, ast.Store):
            if node.id in self.variables or node.id == "pd":
                raise UnsafeCodeError(f"Cannot overwrite protected name: {node.id}")
            self.assigned.add(node.id)
            return
        allowed = self.variables | self.assigned | set(SAFE_BUILTINS) | {"pd"}
        if node.id not in allowed:
            raise UnsafeCodeError(f"Unknown name: {node.id}")

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr.startswith("_"):
            raise UnsafeCodeError(f"Forbidden attribute: {node.attr}")
        allowed = SAFE_METHODS | SAFE_PROPERTIES | SAFE_PANDAS_CALLS
        if node.attr not in allowed:
            raise UnsafeCodeError(f"Forbidden attribute: {node.attr}")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        function = node.func
        if isinstance(function, ast.Name):
            if function.id not in SAFE_BUILTINS:
                raise UnsafeCodeError(f"Forbidden function: {function.id}")
        elif isinstance(function, ast.Attribute):
            if isinstance(function.value, ast.Name) and function.value.id == "pd":
                if function.attr not in SAFE_PANDAS_CALLS:
                    raise UnsafeCodeError(f"Forbidden pandas function: pd.{function.attr}")
            elif function.attr not in SAFE_METHODS:
                raise UnsafeCodeError(f"Forbidden method: {function.attr}")
        else:
            raise UnsafeCodeError("Only direct safe function and method calls are allowed.")
        self.generic_visit(node)


def validate_pandas_query(code: str, variables: set[str]) -> ast.Module:
    if not code.strip() or len(code) > MAX_QUERY_CHARS:
        raise UnsafeCodeError("Pandas query is empty or too large.")
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as error:
        raise UnsafeCodeError(f"Invalid Python syntax: {error.msg}") from error
    visitor = _SafetyVisitor(variables)
    visitor.visit(tree)
    if "result" not in visitor.assigned:
        raise UnsafeCodeError("Pandas query must assign its scalar output to `result`.")
    return tree


def execute_pandas_query(code: str, frames: dict[str, Any]) -> float:
    tree = validate_pandas_query(code, set(frames))
    namespace: dict[str, Any] = {
        "__builtins__": SAFE_BUILTINS,
        "pd": pd,
        **frames,
    }
    exec(compile(tree, "<submission-pandas-query>", "exec"), namespace)
    result = namespace.get("result")
    if isinstance(result, bool) or not isinstance(result, numbers.Real):
        raise SubmissionValidationError("Pandas query result must be a numeric scalar.")
    numeric = float(result)
    if not math.isfinite(numeric):
        raise SubmissionValidationError("Pandas query result must be finite.")
    return numeric


def _validate_archive_members(package: zipfile.ZipFile) -> None:
    members = package.infolist()
    names = [member.filename for member in members if not member.is_dir()]
    total_size = sum(item.file_size for item in members)
    if len(members) > MAX_ARCHIVE_ENTRIES or total_size > MAX_ARCHIVE_BYTES:
        raise SubmissionValidationError("Submission archive exceeds safety limits.")
    if len(names) != len(set(names)):
        raise SubmissionValidationError("Submission archive contains duplicate paths.")
    if names.count("submission.json") != 1:
        raise SubmissionValidationError("ZIP must contain exactly one root submission.json.")
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts:
            raise SubmissionValidationError(f"Unsafe ZIP path: {name}")
        if name != "submission.json" and not (
            name.startswith("data/") and path.suffix.lower() == ".csv"
        ):
            raise SubmissionValidationError(f"Unexpected ZIP member: {name}")


def grade_submission_archive(
    archive_path: str,
    *,
    expected_questions: list[Question] | None = None,
    tolerance: float = 0.01,
) -> LocalGradeReport:
    """Check format and query reproducibility; this does not measure gold accuracy."""
    failures: list[GradeFailure] = []
    try:
        with zipfile.ZipFile(archive_path) as package:
            _validate_archive_members(package)
            raw = json.loads(package.read("submission.json").decode("utf-8-sig"))
            if not isinstance(raw, list):
                raise SubmissionValidationError("submission.json root must be an array.")
            records = [SubmissionRecord.from_dict(item) for item in raw]
            validate_submission_records(records, expected_questions)
            declared_paths = {
                evidence.csv_path for record in records for evidence in record.evidence
            }
            packaged_paths = {
                name
                for name in package.namelist()
                if name.startswith("data/") and not name.endswith("/")
            }
            if declared_paths != packaged_paths:
                missing = sorted(declared_paths - packaged_paths)
                extra = sorted(packaged_paths - declared_paths)
                raise SubmissionValidationError(
                    f"Evidence membership mismatch: missing={missing}, extra={extra}"
                )

            for record in records:
                try:
                    frames: dict[str, Any] = {}
                    for evidence in record.evidence:
                        info = package.getinfo(evidence.csv_path)
                        if info.file_size > MAX_CSV_BYTES:
                            raise SubmissionValidationError(
                                f"Evidence CSV exceeds {MAX_CSV_BYTES} bytes."
                            )
                        frames[evidence.variable] = pd.read_csv(
                            BytesIO(package.read(evidence.csv_path))
                        )
                    actual = execute_pandas_query(record.pandas_query, frames)
                    if not math.isclose(actual, record.answer, rel_tol=0.0, abs_tol=tolerance):
                        raise SubmissionValidationError(
                            f"answer={record.answer} but pandas_query returned {actual}"
                        )
                except Exception as error:  # individual records should all be audited
                    failures.append(GradeFailure(record.id, type(error).__name__, str(error)))
            return LocalGradeReport(
                total=len(records), passed=len(records) - len(failures), failures=tuple(failures)
            )
    except Exception as error:
        return LocalGradeReport(
            total=0,
            passed=0,
            failures=(GradeFailure(None, type(error).__name__, str(error)),),
        )
