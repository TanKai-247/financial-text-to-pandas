"""Deterministic intent hints for Vietnamese financial questions."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable

from finpandas.domain.enums import OperationType, ReportScope
from finpandas.domain.questions import QueryIntent, Question

YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")
EXPLICIT_TICKER_PATTERN = re.compile(r"\(([A-Z][A-Z0-9]{2,5})\)")
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
COMPANY_FORM_PATTERN = re.compile(
    r"\b(?:cong ty co phan|cong ty cp|ctcp|tong cong ty|cong ty|tap doan)\b"
)
QUESTION_STOP_WORDS = {
    "bao",
    "bao nhieu",
    "cao",
    "cong",
    "cuoi",
    "cua",
    "ctcp",
    "dong",
    "giua",
    "la",
    "lon",
    "me",
    "muc",
    "nam",
    "nghin",
    "nho",
    "nhat",
    "nhieu",
    "phan",
    "tai",
    "theo",
    "thap",
    "trieu",
    "trong",
    "trung",
    "ty",
    "vao",
}


def fold_text(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(character for character in normalized if not unicodedata.combining(character))


def fold_tokens(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(fold_text(text))


def extract_metric_terms(text: str, excluded_entities: Iterable[str] = ()) -> list[str]:
    """Keep content words likely to identify a financial row label."""
    excluded = set(QUESTION_STOP_WORDS)
    for entity in excluded_entities:
        excluded.update(fold_tokens(entity))
    return [
        token
        for token in fold_tokens(text)
        if token not in excluded and not YEAR_PATTERN.fullmatch(token)
    ]


def _company_core(company: str) -> str:
    core = COMPANY_FORM_PATTERN.sub(" ", fold_text(company))
    return " ".join(TOKEN_PATTERN.findall(core))


def _mentioned_tickers(text: str, companies: dict[str, str]) -> set[str]:
    """Resolve names and uppercase ticker mentions, preferring longer company names."""
    folded = fold_text(text)
    name_matches: list[tuple[int, int, str]] = []
    for ticker, company in companies.items():
        core = _company_core(company)
        if not core:
            continue
        words = core.split()
        flexible_core = r"[^a-z0-9]+".join(re.escape(word) for word in words)
        match = re.search(rf"\b{flexible_core}\b", folded)
        if match:
            name_matches.append((match.start(), match.end(), ticker))

    # A specific name such as "Chứng khoán FPT" must beat the nested "FPT" company.
    accepted: list[tuple[int, int, str]] = []
    for candidate in sorted(name_matches, key=lambda item: (-(item[1] - item[0]), item[2])):
        start, end, _ = candidate
        if any(start < other_end and end > other_start for other_start, other_end, _ in accepted):
            continue
        accepted.append(candidate)

    mentioned = {ticker for _, _, ticker in accepted}
    uppercase_mentions: list[tuple[int, int, str]] = []
    for ticker in companies:
        uppercase_mentions.extend(
            (match.start(), match.end(), ticker)
            for match in re.finditer(rf"\b{re.escape(ticker)}\b", text, flags=re.IGNORECASE)
        )
    for start, end, ticker in uppercase_mentions:
        folded_prefix = fold_text(text[:start])
        folded_start = len(folded_prefix)
        folded_end = folded_start + len(fold_text(text[start:end]))
        if any(
            folded_start < name_end and folded_end > name_start
            for name_start, name_end, _ in accepted
        ):
            continue
        mentioned.add(ticker)
    return mentioned


def _operation(text: str) -> OperationType:
    folded = fold_text(text)
    rules = (
        ("roe", OperationType.ROE),
        ("roa", OperationType.ROA),
        ("no tren von chu", OperationType.DEBT_TO_EQUITY),
        ("bien loi nhuan", OperationType.PROFIT_MARGIN),
        ("trung binh", OperationType.AVERAGE),
        ("ty le bien dong", OperationType.GROWTH_RATE),
        ("chenh lech", OperationType.DIFFERENCE),
        ("hieu so", OperationType.DIFFERENCE),
        ("lon hon so voi", OperationType.DIFFERENCE),
        ("tru di", OperationType.DIFFERENCE),
        ("tang truong", OperationType.GROWTH_RATE),
        ("ty le tang", OperationType.GROWTH_RATE),
        ("cao nhat", OperationType.MAXIMUM),
        ("lon nhat", OperationType.MAXIMUM),
        ("thap nhat", OperationType.MINIMUM),
        ("nho nhat", OperationType.MINIMUM),
        ("cong lai", OperationType.SUM),
        ("cong don", OperationType.SUM),
        ("tong cong", OperationType.SUM),
        ("bien dong", OperationType.DIFFERENCE),
        ("ty le", OperationType.RATIO),
    )
    return next(
        (operation for phrase, operation in rules if phrase in folded), OperationType.LOOKUP
    )


def parse_query_intent(question: Question | str, companies: dict[str, str]) -> QueryIntent:
    text = question.text if isinstance(question, Question) else question
    folded = fold_text(text)
    explicit = {ticker.upper() for ticker in EXPLICIT_TICKER_PATTERN.findall(text)}
    mentioned = _mentioned_tickers(text, companies)
    tickers = sorted(explicit | mentioned)

    if (
        "cong ty me" in folded
        or "rieng le" in folded
        or "bctc rieng" in folded
        or "bao cao rieng" in folded
        or "rieng cua" in folded
        or re.search(r"\brieng\b", folded) is not None
    ):
        scope = ReportScope.SEPARATE
    elif (
        "hop nhat" in folded
        or "bctc hn" in folded
        or "bao cao hn" in folded
    ):
        scope = ReportScope.CONSOLIDATED
    else:
        scope = ReportScope.UNKNOWN

    unit_aliases = (
        ("trăm tỷ đồng", "trăm tỷ đồng"),
        ("tỷ đồng", "tỷ đồng"),
        ("triệu đồng", "triệu đồng"),
        ("nghìn đồng", "nghìn đồng"),
        ("đồng", "đồng"),
        ("phần trăm", "%"),
        ("%", "%"),
    )
    unit = next((canonical for phrase, canonical in unit_aliases if phrase in text.lower()), None)
    operation = _operation(text)
    if unit is None and operation in {
        OperationType.RATIO,
        OperationType.GROWTH_RATE,
        OperationType.ROE,
        OperationType.ROA,
        OperationType.PROFIT_MARGIN,
        OperationType.DEBT_TO_EQUITY,
    }:
        unit = "%"
    elif unit is None and operation in {
        OperationType.LOOKUP,
        OperationType.SUM,
        OperationType.AVERAGE,
        OperationType.MINIMUM,
        OperationType.MAXIMUM,
        OperationType.DIFFERENCE,
    }:
        unit = "đồng"
    company_names = [companies[ticker] for ticker in tickers if ticker in companies]
    metric_terms = extract_metric_terms(text, [*company_names, *tickers])
    return QueryIntent(
        companies=company_names,
        tickers=tickers,
        periods=YEAR_PATTERN.findall(text),
        metrics=[" ".join(metric_terms)] if metric_terms else [],
        operation=operation,
        scope=scope,
        output_unit=unit,
    )
