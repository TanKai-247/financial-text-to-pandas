"""Build document-retrieval requirements from query analysis."""

from __future__ import annotations

import sys
from dataclasses import asdict, dataclass

from .query_analyzer import QueryAnalysis


@dataclass(frozen=True)
class ReportRequirement:
    ticker: str
    year: int
    scope_candidates: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


class ReportYearResolver:
    """
    Xác định các năm báo cáo cần tìm (report_years) từ các năm dữ liệu (data_years).

    Báo cáo tài chính năm Y luôn công bố kèm số liệu so sánh của năm Y - 1.
    Do đó:
    - Nếu cần [2021, 2022], chỉ cần tìm báo cáo năm 2022.
    - Với nhiều năm, tối ưu hóa theo nguyên tắc báo cáo Y phủ được {Y, Y-1}.
    """

    @staticmethod
    def resolve(data_years: list[int]) -> list[int]:
        if not data_years:
            return []

        sorted_years = sorted(set(data_years))

        if len(sorted_years) == 1:
            return sorted_years

        if len(sorted_years) == 2 and sorted_years[1] - sorted_years[0] == 1:
            return [sorted_years[1]]

        report_years: set[int] = set()
        covered: set[int] = set()

        for y in reversed(sorted_years):
            if y not in covered:
                report_years.add(y)
                covered.add(y)
                covered.add(y - 1)

        return sorted(report_years)


def build_report_requirements(
    analysis: QueryAnalysis,
) -> list[ReportRequirement]:
    """
    Chuyển kết quả Query Analyzer thành các mục tiêu retrieval.

    Khi scope chưa rõ:
    - tìm cả consolidated và separate;
    - chưa tự chọn một scope duy nhất.
    """
    if analysis.scope == "unknown":
        scope_candidates = ["consolidated", "separate"]
    else:
        scope_candidates = [analysis.scope]

    report_years = ReportYearResolver.resolve(analysis.years)
    requirements: list[ReportRequirement] = []

    for ticker in analysis.companies:
        for year in report_years:
            requirements.append(
                ReportRequirement(
                    ticker=ticker,
                    year=year,
                    scope_candidates=scope_candidates.copy(),
                )
            )

    return requirements


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    from .query_analyzer import analyze_query

    question_multi_year = (
        "Từ năm 2021 đến 2022, trong ba mã cổ phiếu "
        "BSR, PLX và PVT, doanh nghiệp nào tăng trưởng cao nhất?"
    )

    analysis_my = analyze_query(question_multi_year)
    requirements_my = build_report_requirements(analysis_my)

    print(f"=== Câu hỏi: {question_multi_year} ===")
    print(f"Data years từ Analyzer: {analysis_my.years}")
    print(f"Report years từ Resolver: {ReportYearResolver.resolve(analysis_my.years)}")
    print(f"Số requirements tạo ra: {len(requirements_my)}")
    for req in requirements_my:
        print(req.to_dict())

    assert len(requirements_my) == 3, f"Expected 3 requirements, got {len(requirements_my)}"

    question = (
        "Chênh lệch chi phí cho nhân viên năm 2024 của "
        "Ngân hàng TMCP Bắc Á so với Ngân hàng TMCP Quốc Dân "
        "là bao nhiêu triệu đồng?"
    )
    assert len(build_report_requirements(analyze_query(question))) == 2
