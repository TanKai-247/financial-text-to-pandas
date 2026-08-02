"""Evidence CSV export and deterministic competition ZIP creation."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from finpandas.domain.exceptions import SubmissionValidationError
from finpandas.domain.questions import Question
from finpandas.domain.reports import ExtractedTable
from finpandas.submission.contract import (
    SubmissionEvidence,
    SubmissionRecord,
    validate_submission_records,
)

SAFE_NAME_PATTERN = re.compile(r"[^A-Za-z0-9_-]+")
ZIP_TIMESTAMP = (2020, 1, 1, 0, 0, 0)


def export_table_evidence(
    table: ExtractedTable,
    *,
    output_root: Path | str,
    question_id: int,
    variable: str,
) -> SubmissionEvidence:
    """Write one raw reconstructed table beneath output_root/data/."""
    ordinal = table.table_ordinal
    if ordinal is None:
        raise SubmissionValidationError("Cannot export a table without a source ordinal.")
    safe_variable = SAFE_NAME_PATTERN.sub("_", variable)
    evidence = SubmissionEvidence(
        variable=variable,
        csv_path=f"data/q{question_id:04d}_{safe_variable}_table_{ordinal}.csv",
    )
    destination = Path(output_root) / Path(*evidence.csv_path.split("/"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    table.dataframe.to_csv(destination, index=False, encoding="utf-8-sig")
    return evidence


def _zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    return info


def build_submission_archive(
    records: list[SubmissionRecord],
    *,
    evidence_root: Path | str,
    output_path: Path | str,
    expected_questions: list[Question] | None = None,
) -> Path:
    """Create a deterministic ZIP with submission.json and referenced CSVs only."""
    validate_submission_records(records, expected_questions)
    root = Path(evidence_root).resolve()
    archive = Path(output_path)
    archive.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(records, key=lambda record: record.id)
    json_bytes = json.dumps(
        [record.to_dict() for record in ordered],
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
    ).encode("utf-8")

    paths = sorted({item.csv_path for record in ordered for item in record.evidence})
    sources: list[tuple[str, Path]] = []
    for relative in paths:
        source = (root / Path(*relative.split("/"))).resolve()
        if root not in source.parents or not source.is_file():
            raise SubmissionValidationError(f"Missing or unsafe evidence file: {relative}")
        sources.append((relative, source))

    with zipfile.ZipFile(archive, "w") as package:
        package.writestr(_zip_info("submission.json"), json_bytes)
        for relative, source in sources:
            package.writestr(_zip_info(relative), source.read_bytes())
    return archive
