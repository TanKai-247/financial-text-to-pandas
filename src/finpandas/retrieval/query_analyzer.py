"""Analyze financial questions before document retrieval."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, asdict


# Danh sách mã cổ phiếu có trong corpus.
# Nên đọc từ metadata corpus thay vì duy trì thủ công về lâu dài.
KNOWN_TICKERS = {
    "AAA", "ABB", "ACB", "ASM", "BAB", "BID", "BSR",
    "CEO", "DBC", "DCM", "DNH", "DPM", "DXG", "EIB",
    "GEE", "GEG", "GEX", "GVR", "HBC", "HPG", "HSG",
    "HUT", "MCH", "MML", "MPC", "MSB", "MSN", "MSR",
    "NAB", "NKG", "NVB", "OCB", "OGC", "PC1", "PLX",
    "PVT", "QNS", "SAM", "SSI", "STB", "TTF", "VCB",
    "VGC", "VGT", "VIB", "VIF", "VJC", "VNM", "VSF",
}


# Dùng cho những câu chỉ viết tên công ty, không ghi ticker.
COMPANY_ALIASES = {
    "ngân hàng tmcp bắc á": "BAB",
    "ngân hàng thương mại cổ phần bắc á": "BAB",
    "ngân hàng tmcp quốc dân": "NVB",
    "ngân hàng thương mại cổ phần quốc dân": "NVB",
    "ngân hàng tmcp phương đông": "OCB",
    "ngân hàng thương mại cổ phần phương đông": "OCB",
    "ngân hàng tmcp á châu": "ACB",
    "ngân hàng thương mại cổ phần á châu": "ACB",
    "ctcp điện gia lai": "GEG",
    "công ty cổ phần điện gia lai": "GEG",
    "ctcp tập đoàn c.e.o": "CEO",
    "công ty cổ phần tập đoàn c.e.o": "CEO",
}


@dataclass
class QueryAnalysis:
    companies: list[str]
    years: list[int]
    scope: str
    requires_multiple_companies: bool
    requires_multiple_years: bool

    def to_dict(self) -> dict:
        return asdict(self)


def extract_companies(question: str) -> list[str]:
    normalized = question.lower()
    found: set[str] = set()

    # Nhận diện ticker xuất hiện trực tiếp.
    tokens = re.findall(r"\b[A-Z][A-Z0-9]{2,4}\b", question.upper())

    for token in tokens:
        if token in KNOWN_TICKERS:
            found.add(token)

    # Nhận diện tên công ty đầy đủ.
    for alias, ticker in COMPANY_ALIASES.items():
        if alias in normalized:
            found.add(ticker)

    return sorted(found)


def extract_years(question: str) -> list[int]:
    years = {
        int(year)
        for year in re.findall(r"\b(?:19|20)\d{2}\b", question)
    }

    return sorted(years)


def extract_scope(question: str) -> str:
    normalized = question.lower()

    separate_markers = (
        "công ty mẹ",
        "báo cáo riêng",
        "riêng lẻ",
        "bctc riêng",
    )

    consolidated_markers = (
        "hợp nhất",
        "báo cáo hợp nhất",
        "bctc hợp nhất",
    )

    if any(marker in normalized for marker in separate_markers):
        return "separate"

    if any(marker in normalized for marker in consolidated_markers):
        return "consolidated"

    # Không nên tự đoán ngay ở Analyzer.
    return "unknown"


def analyze_query(question: str) -> QueryAnalysis:
    companies = extract_companies(question)
    years = extract_years(question)
    scope = extract_scope(question)

    return QueryAnalysis(
        companies=companies,
        years=years,
        scope=scope,
        requires_multiple_companies=len(companies) > 1,
        requires_multiple_years=len(years) > 1,
    )


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    questions = [
        (
            "Chênh lệch chi phí cho nhân viên năm 2024 của "
            "Ngân hàng TMCP Bắc Á so với Ngân hàng TMCP Quốc Dân "
            "là bao nhiêu triệu đồng?"
        ),
        (
            "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX "
            "và PVT, doanh nghiệp có tỷ lệ tăng doanh thu thuần "
            "cao nhất là doanh nghiệp nào?"
        ),
        (
            "Giá trị trung bình của GEE, GEX, VGC, SAM và PC1 "
            "ở công ty mẹ vào năm 2025 là bao nhiêu phần trăm?"
        ),
    ]

    for question in questions:
        print(analyze_query(question).to_dict())
