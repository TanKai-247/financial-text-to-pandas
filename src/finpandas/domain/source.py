# src/finpandas/domain/source.py

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SourceSpan:
    report_id: str
    file_name: str

    start_line: int
    end_line: int

    page_hint: int | None = None
    section_title: str | None = None

    start_char: int | None = None
    end_char: int | None = None

    def __post_init__(self) -> None:
        if not self.report_id.strip():
            raise ValueError("report_id must not be empty.")

        if not self.file_name.strip():
            raise ValueError("file_name must not be empty.")

        if self.start_line < 1:
            raise ValueError("start_line must be at least 1.")

        if self.end_line < self.start_line:
            raise ValueError(
                "end_line must be greater than or equal to start_line."
            )