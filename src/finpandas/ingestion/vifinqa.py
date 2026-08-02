"""Adapter for the public AIGuruTinix/ViFinQA directory layout."""

from __future__ import annotations

import csv
import hashlib
import json
from collections.abc import Iterator
from pathlib import Path

from finpandas.domain.enums import ReportingPeriod, ReportScope
from finpandas.domain.exceptions import DataIngestionError
from finpandas.domain.questions import Question
from finpandas.domain.reports import RawReport, ReportDescriptor, ReportMetadata


class ViFinQADataset:
    """Read ViFinQA without imposing assumptions on other datasets."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root)

    @property
    def reports_root(self) -> Path:
        return self.root / "financial_statements"

    @property
    def questions_path(self) -> Path:
        return self.root / "questions" / "questions.jsonl"

    @property
    def companies_path(self) -> Path:
        return self.root / "code_stock.csv"

    def validate(self) -> None:
        missing = [
            path
            for path in (self.reports_root, self.questions_path, self.companies_path)
            if not path.exists()
        ]
        if missing:
            names = ", ".join(str(path) for path in missing)
            raise DataIngestionError(f"Invalid ViFinQA directory; missing: {names}")

    def load_questions(self) -> list[Question]:
        questions: list[Question] = []
        current_line = 1
        try:
            with self.questions_path.open(encoding="utf-8-sig") as file:
                for line_number, line in enumerate(file, start=1):
                    current_line = line_number
                    if not line.strip():
                        continue
                    item = json.loads(line)
                    questions.append(Question(id=int(item["id"]), text=str(item["question"])))
        except (OSError, UnicodeError, json.JSONDecodeError, KeyError, ValueError) as error:
            raise DataIngestionError(
                f"Cannot load {self.questions_path} near line {current_line}"
            ) from error
        return questions

    def load_companies(self) -> dict[str, str]:
        try:
            with self.companies_path.open(encoding="utf-8-sig", newline="") as file:
                rows = csv.DictReader(file)
                return {
                    row["Mã CK"].strip().upper(): row["Tên công ty"].strip()
                    for row in rows
                    if row.get("Mã CK") and row.get("Tên công ty")
                }
        except (OSError, UnicodeError, KeyError) as error:
            raise DataIngestionError(f"Cannot load {self.companies_path}") from error

    def iter_report_paths(self) -> Iterator[Path]:
        yield from sorted(self.reports_root.glob("*/*/*/*.txt"))

    def iter_descriptors(self) -> Iterator[ReportDescriptor]:
        for path in self.iter_report_paths():
            yield self.describe(path)

    def describe(self, path: Path | str) -> ReportDescriptor:
        report_path = Path(path)
        try:
            relative = report_path.relative_to(self.reports_root)
            ticker, year_text, document, _ = relative.parts
            year = int(year_text)
        except (ValueError, TypeError) as error:
            raise DataIngestionError(f"Unexpected ViFinQA report path: {report_path}") from error

        lowered = document.lower()
        if "consolidated" in lowered:
            scope = ReportScope.CONSOLIDATED
        elif "separate" in lowered:
            scope = ReportScope.SEPARATE
        elif "aggregated" in lowered:
            scope = ReportScope.AGGREGATED
        else:
            scope = ReportScope.UNKNOWN
        return ReportDescriptor(
            report_id=document,
            ticker=ticker.upper(),
            fiscal_year=year,
            scope=scope,
            file_path=report_path,
        )

    def load_report(self, descriptor: ReportDescriptor) -> tuple[RawReport, ReportMetadata]:
        try:
            raw_text = descriptor.file_path.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            raise DataIngestionError(f"Cannot read {descriptor.file_path}") from error
        raw = RawReport(
            report_id=descriptor.report_id,
            file_name=descriptor.file_path.name,
            raw_text=raw_text,
            lines=raw_text.splitlines(),
            file_path=descriptor.file_path,
            checksum=hashlib.sha256(raw_text.encode("utf-8")).hexdigest(),
        )
        metadata = ReportMetadata(
            ticker=descriptor.ticker,
            fiscal_year=descriptor.fiscal_year,
            period=ReportingPeriod.ANNUAL,
            scope=descriptor.scope,
        )
        return raw, metadata
