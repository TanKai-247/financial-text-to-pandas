"""Human-review bundle for efficient retrieval relevance annotation."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import pandas as pd  # type: ignore[import-untyped]

from finpandas.domain.questions import Question
from finpandas.evaluation.retrieval import (
    AnnotationSet,
    RelevantRow,
    load_annotation_set,
    write_annotation_set,
)
from finpandas.query_understanding import parse_query_intent
from finpandas.retrieval import HierarchicalBM25Retriever
from finpandas.storage import CorpusStore

WORKBENCH_SCHEMA_VERSION = "1.0"
REVIEW_FIELDS = (
    "question_id",
    "question",
    "stratum",
    "operation",
    "tickers",
    "periods",
    "table_rank",
    "table_id",
    "report_id",
    "table_score",
    "page",
    "title",
    "suggested_rows",
    "evidence_csv",
    "decision",
    "selected_rows",
    "notes",
)
VALID_DECISIONS = {"", "accept", "reject", "skip"}


@dataclass(frozen=True, slots=True)
class WorkbenchBuildResult:
    """Locations and counts produced by a workbench build."""

    output_root: Path
    manifest_path: Path
    review_path: Path
    question_count: int
    candidate_count: int
    evidence_count: int


@dataclass(frozen=True, slots=True)
class ReviewImportResult:
    """Annotation status counts after importing reviewer decisions."""

    output_path: Path
    annotated: int
    skipped: int
    pending: int


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_cell(value: Any) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def _preview_rows(row_indices: set[int], row_count: int, maximum: int) -> list[int]:
    selected = {index for index in row_indices if 0 <= index < row_count}
    for index in range(min(6, row_count)):
        if len(selected) < maximum:
            selected.add(index)
    for index in sorted(row_indices):
        for neighbor in range(max(0, index - 2), min(row_count, index + 3)):
            if len(selected) < maximum:
                selected.add(neighbor)
    return sorted(selected)


def _write_table_preview(
    frame: pd.DataFrame,
    destination: Path,
    *,
    suggested_rows: set[int],
    maximum_rows: int,
    maximum_columns: int,
) -> None:
    row_indices = _preview_rows(suggested_rows, len(frame.index), maximum_rows)
    preview = frame.iloc[row_indices, :maximum_columns].copy()
    source_column = "__source_row_index"
    while source_column in preview.columns:
        source_column = f"_{source_column}"
    preview.insert(0, source_column, row_indices)
    destination.parent.mkdir(parents=True, exist_ok=True)
    preview.to_csv(destination, index=False, encoding="utf-8-sig")


def _question_markdown(question: Question, rows: list[dict[str, str]]) -> str:
    lines = [
        f"# Question {question.id}",
        "",
        question.text,
        "",
        "| Rank | Table | Report | Page | Suggested rows | Evidence |",
        "|---:|---|---|---:|---|---|",
    ]
    for row in rows:
        evidence = row["evidence_csv"].replace("\\", "/")
        title = _safe_cell(row["title"]).replace("|", "\\|")
        label = f"{row['table_id']} — {title}" if title else row["table_id"]
        lines.append(
            f"| {row['table_rank']} | {label} | {row['report_id']} | {row['page']} | "
            f"{row['suggested_rows']} | [{evidence}](../{evidence}) |"
        )
    if not rows:
        lines.append("| - | No candidates | - | - | - | - |")
    lines.extend(
        [
            "",
            "Edit `review.csv`: use `accept` for every relevant table, optionally set "
            "`selected_rows` such as `4;8`; use `skip` only when the question cannot be judged.",
            "",
        ]
    )
    return "\n".join(lines)


def build_annotation_workbench(
    annotation_set: AnnotationSet,
    questions: list[Question],
    companies: dict[str, str],
    retriever: HierarchicalBM25Retriever,
    corpus_database: Path | str,
    output_root: Path | str,
    *,
    candidate_top_k: int = 5,
    maximum_questions: int | None = None,
    maximum_preview_rows: int = 40,
    maximum_preview_columns: int = 20,
) -> WorkbenchBuildResult:
    """Build review CSV, Markdown question cards, and focused table previews."""
    if candidate_top_k < 1:
        raise ValueError("candidate_top_k must be positive.")
    if maximum_questions is not None and maximum_questions < 1:
        raise ValueError("maximum_questions must be positive when provided.")
    if maximum_preview_rows < 1 or maximum_preview_columns < 1:
        raise ValueError("Preview limits must be positive.")
    root = Path(output_root)
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"Workbench output directory is not empty: {root}")
    root.mkdir(parents=True, exist_ok=True)
    review_path = root / "review.csv"
    questions_root = root / "questions"
    tables_root = root / "tables"
    questions_root.mkdir()
    tables_root.mkdir()

    question_by_id = {question.id: question for question in questions}
    selected = [item for item in annotation_set.annotations if item.status == "pending"]
    if maximum_questions is not None:
        selected = selected[:maximum_questions]
    store = CorpusStore(corpus_database)
    review_rows: list[dict[str, str]] = []
    evidence_count = 0
    for annotation in selected:
        question = question_by_id.get(annotation.question_id)
        if question is None:
            raise ValueError(f"Question {annotation.question_id} is absent from the dataset.")
        intent = parse_query_intent(question, companies)
        requested_years = {int(year) for year in intent.periods}
        useful_years = tuple(sorted(requested_years | {year + 1 for year in requested_years}))
        query = intent.metrics[0] if intent.metrics else question.text
        search = retriever.search(
            query,
            tickers=tuple(intent.tickers),
            years=useful_years,
            scope=intent.scope,
            report_top_k=5,
            table_top_k=max(20, candidate_top_k),
            row_top_k=30,
            final_top_k=candidate_top_k,
        )
        rows_by_table: dict[str, set[int]] = defaultdict(set)
        for row_candidate in search.row_candidates:
            rows_by_table[row_candidate.table_id].add(row_candidate.row_index)
        question_rows: list[dict[str, str]] = []
        for table_candidate in search.table_candidates:
            if table_candidate.rank is None or table_candidate.report_id is None:
                raise ValueError(
                    f"Incomplete retrieval candidate for table {table_candidate.table_id}."
                )
            table = store.load_extracted_table(table_candidate.table_id)
            ordinal = (
                table.table_ordinal if table.table_ordinal is not None else table_candidate.rank
            )
            relative = Path("tables") / (
                f"q{question.id:04d}_rank{table_candidate.rank:02d}_table_{ordinal}.csv"
            )
            suggested = rows_by_table.get(table_candidate.table_id, set())
            _write_table_preview(
                table.dataframe,
                root / relative,
                suggested_rows=suggested,
                maximum_rows=maximum_preview_rows,
                maximum_columns=maximum_preview_columns,
            )
            row = {
                "question_id": str(question.id),
                "question": question.text,
                "stratum": annotation.stratum,
                "operation": annotation.operation,
                "tickers": ";".join(annotation.tickers),
                "periods": ";".join(annotation.periods),
                "table_rank": str(table_candidate.rank),
                "table_id": table_candidate.table_id,
                "report_id": table_candidate.report_id,
                "table_score": f"{table_candidate.score:.8f}",
                "page": str(table.source.page_hint or "") if table.source else "",
                "title": table.title or "",
                "suggested_rows": ";".join(str(value) for value in sorted(suggested)),
                "evidence_csv": relative.as_posix(),
                "decision": "",
                "selected_rows": "",
                "notes": "",
            }
            question_rows.append(row)
            review_rows.append(row)
            evidence_count += 1
        if not question_rows:
            review_rows.append(
                {
                    **{field: "" for field in REVIEW_FIELDS},
                    "question_id": str(question.id),
                    "question": question.text,
                    "stratum": annotation.stratum,
                    "operation": annotation.operation,
                    "tickers": ";".join(annotation.tickers),
                    "periods": ";".join(annotation.periods),
                }
            )
        (questions_root / f"q{question.id:04d}.md").write_text(
            _question_markdown(question, question_rows), encoding="utf-8"
        )

    with review_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=REVIEW_FIELDS)
        writer.writeheader()
        writer.writerows(review_rows)
    candidate_count = sum(bool(row["table_id"]) for row in review_rows)
    manifest = {
        "schema_version": WORKBENCH_SCHEMA_VERSION,
        "annotation_schema_version": annotation_set.schema_version,
        "source_question_digest": annotation_set.source_question_digest,
        "review_file": review_path.name,
        "question_count": len(selected),
        "candidate_count": candidate_count,
        "evidence_count": evidence_count,
        "candidate_top_k": candidate_top_k,
        "preview_limits": {
            "rows": maximum_preview_rows,
            "columns": maximum_preview_columns,
        },
    }
    manifest["review_sha256"] = _sha256(review_path)
    manifest_path = root / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return WorkbenchBuildResult(
        output_root=root.resolve(),
        manifest_path=manifest_path.resolve(),
        review_path=review_path.resolve(),
        question_count=len(selected),
        candidate_count=candidate_count,
        evidence_count=evidence_count,
    )


def _parse_selected_rows(value: str, *, question_id: int) -> tuple[int, ...]:
    if not value.strip():
        return ()
    try:
        rows = tuple(int(item.strip()) for item in value.split(";") if item.strip())
    except ValueError as error:
        raise ValueError(f"Question {question_id} has invalid selected_rows: {value!r}.") from error
    if any(row < 0 for row in rows) or len(rows) != len(set(rows)):
        raise ValueError(f"Question {question_id} has invalid or duplicate selected rows.")
    return rows


def apply_workbench_review(
    annotation_set: AnnotationSet,
    review_path: Path | str,
    output_path: Path | str,
    *,
    questions: list[Question],
    corpus_database: Path | str,
) -> ReviewImportResult:
    """Apply explicit human decisions and validate the resulting annotation set."""
    with Path(review_path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = set(REVIEW_FIELDS) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Review CSV is missing columns: {sorted(missing)}")
        grouped: dict[int, list[dict[str, str]]] = defaultdict(list)
        for row in reader:
            question_id = int(row["question_id"])
            decision = row["decision"].strip().casefold()
            if decision not in VALID_DECISIONS:
                raise ValueError(f"Question {question_id} has invalid decision {decision!r}.")
            row["decision"] = decision
            grouped[question_id].append(row)

    original_by_id = {item.question_id: item for item in annotation_set.annotations}
    unknown = set(grouped) - set(original_by_id)
    if unknown:
        raise ValueError(f"Review contains unknown question IDs: {sorted(unknown)}")
    updated = dict(original_by_id)
    for question_id, rows in grouped.items():
        if any(row["question"].strip() != original_by_id[question_id].question for row in rows):
            raise ValueError(f"Question text drift detected in review for question {question_id}.")
        accepted = [row for row in rows if row["decision"] == "accept"]
        skipped = [row for row in rows if row["decision"] == "skip"]
        if accepted and skipped:
            raise ValueError(f"Question {question_id} cannot be both accepted and skipped.")
        if len(skipped) > 1:
            raise ValueError(f"Question {question_id} has multiple skip decisions.")
        original = original_by_id[question_id]
        if skipped:
            updated[question_id] = replace(
                original,
                status="skipped",
                relevant_report_ids=(),
                relevant_table_ids=(),
                relevant_rows=(),
                notes=skipped[0]["notes"].strip(),
            )
        elif accepted:
            table_ids = tuple(dict.fromkeys(row["table_id"].strip() for row in accepted))
            report_ids = tuple(dict.fromkeys(row["report_id"].strip() for row in accepted))
            if any(not value for value in (*table_ids, *report_ids)):
                raise ValueError(f"Question {question_id} accepts a blank table or report ID.")
            relevant_rows = tuple(
                RelevantRow(table_id=row["table_id"].strip(), row_index=row_index)
                for row in accepted
                for row_index in _parse_selected_rows(row["selected_rows"], question_id=question_id)
            )
            notes = " | ".join(
                dict.fromkeys(row["notes"].strip() for row in accepted if row["notes"].strip())
            )
            updated[question_id] = replace(
                original,
                status="annotated",
                relevant_report_ids=report_ids,
                relevant_table_ids=table_ids,
                relevant_rows=relevant_rows,
                notes=notes,
            )

    result_set = replace(
        annotation_set,
        annotations=tuple(updated[item.question_id] for item in annotation_set.annotations),
    )
    destination_path = Path(output_path)
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        dir=destination_path.parent,
        prefix=".annotation-validation-",
        suffix=".json",
        delete=False,
    ) as temporary:
        temporary_path = Path(temporary.name)
    written = write_annotation_set(result_set, temporary_path)
    try:
        validated = load_annotation_set(
            written, questions=questions, corpus_database=corpus_database
        )
    finally:
        temporary_path.unlink(missing_ok=True)
    destination = write_annotation_set(validated, destination_path)
    counts: defaultdict[str, int] = defaultdict(int)
    for item in validated.annotations:
        counts[item.status] += 1
    return ReviewImportResult(
        output_path=destination,
        annotated=counts["annotated"],
        skipped=counts["skipped"],
        pending=counts["pending"],
    )
