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
    "cac",
    "va",
    "sau",
    "khi",
    "duoc",
    "don",
    "lai",
    "nhu",
    "the",
    "nao",
    "qua",
    "bang",
    "co",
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
    
    period_keywords = ["nam nao", "giai doan nao", "moc nao", "thoi diem nao"]
    max_keywords = ["cao nhat", "lon nhat"]
    min_keywords = ["thap nhat", "nho nhat"]
    
    has_period_kw = any(kw in folded for kw in period_keywords)
    has_max_kw = any(kw in folded for kw in max_keywords)
    has_min_kw = any(kw in folded for kw in min_keywords)
    
    if has_period_kw and has_max_kw:
        return OperationType.ARGMAX_PERIOD
    if has_period_kw and has_min_kw:
        return OperationType.ARGMIN_PERIOD
        
    if any(kw in folded for kw in ["loi nhuan tren von chu so huu binh quan", "sinh loi tren von chu so huu binh quan", "roe binh quan", "roe", "ty suat sinh loi tren von chu so huu", "ty suat loi nhuan tren von chu so huu"]):
        return OperationType.RETURN_ON_AVERAGE_EQUITY
        
    if any(kw in folded for kw in ["bien loi nhuan", "ty suat loi nhuan rong", "net profit margin", "loi nhuan sau thue tren doanh thu thuan"]):
        return OperationType.PROFIT_MARGIN
        
    if any(kw in folded for kw in ["tang bao nhieu", "toc do tang truong", "tang truong tu", "muc tang so voi", "ty le bien dong", "tang truong", "ty le tang"]):
        return OperationType.GROWTH_RATE

    if (
        "trung binh" in folded
        and any(phrase in folded for phrase in ("ty le", "ty so"))
    ):
        return OperationType.AVERAGE_OF_RATIOS
        
    if any(kw in folded for kw in ["ty le", "chiem bao nhieu phan tram", "chiem bao nhieu %", "chiem ty trong", "ty trong", "bang bao nhieu % cua", "bang bao nhieu phan tram cua"]):
        return OperationType.RATIO
        
    sum_folded = folded.replace("tong cong ty", "cong ty")
    if any(kw in sum_folded for kw in ["cong lai", "cong don", "tong cong", "tong cua", "trong ba nam", "trong 3 nam", "trong cac nam"]):
        return OperationType.SUM
        
    if has_max_kw:
        return OperationType.MAXIMUM
    if has_min_kw:
        return OperationType.MINIMUM
        
    rules = (
        ("roa", OperationType.ROA),
        ("no tren von chu", OperationType.DEBT_TO_EQUITY),
        ("trung binh", OperationType.AVERAGE),
        ("chenh lech", OperationType.DIFFERENCE),
        ("hieu so", OperationType.DIFFERENCE),
        ("lon hon", OperationType.DIFFERENCE),
        ("tru di", OperationType.DIFFERENCE),
        ("bien dong", OperationType.DIFFERENCE),
    )
    return next(
        (operation for phrase, operation in rules if phrase in folded), OperationType.LOOKUP
    )


def parse_query_intent(question: Question | str, companies: dict[str, str]) -> QueryIntent:
    text = question.text if isinstance(question, Question) else question
    folded = fold_text(text)
    explicit = {ticker.upper() for ticker in EXPLICIT_TICKER_PATTERN.findall(text)}
    mentioned = _mentioned_tickers(text, companies)
    def _get_pos(t: str) -> int:
        idx = text.find(t)
        if idx != -1:
            return idx
        comp = companies.get(t)
        if comp:
            words = _company_core(comp).split()
            if words:
                flex = r"[^a-z0-9]+".join(re.escape(w) for w in words)
                m = re.search(rf"\b{flex}\b", folded)
                if m:
                    return m.start()
        return 9999

    tickers = sorted(explicit | mentioned, key=_get_pos)

    if (
        "cong ty me" in folded
        or "rieng le" in folded
        or "bctc rieng" in folded
        or "bao cao rieng" in folded
        or "rieng cua" in folded
        or re.search(r"\brieng\b", folded) is not None
        or ("noi bang" in folded and len(tickers) > 1)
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
        ("nghìn tỷ đồng", "nghìn tỷ đồng"),
        ("nghìn tỷ", "nghìn tỷ đồng"),
        ("trăm tỷ đồng", "trăm tỷ đồng"),
        ("trăm tỷ", "trăm tỷ đồng"),
        ("tỷ đồng", "tỷ đồng"),
        ("tỷ", "tỷ đồng"),
        ("triệu đồng", "triệu đồng"),
        ("triệu", "triệu đồng"),
        ("nghìn đồng", "nghìn đồng"),
        ("đồng", "đồng"),
        ("phần trăm", "%"),
        ("%", "%"),
    )
    unit = None
    text_lower = text.lower()
    for phrase, canonical in unit_aliases:
        # Check if phrase is present, but exclude 'tỷ' when it's part of 'tỷ trọng/lệ/suất'
        if phrase == "tỷ":
            if re.search(r"\btỷ\b(?!\s+(?:trọng|lệ|suất|giá))", text_lower):
                unit = canonical
                break
        elif re.search(rf"\b{phrase}\b", text_lower):
            unit = canonical
            break
            
    operation = _operation(text)
    if unit is None and operation in {
        OperationType.RATIO,
        OperationType.AVERAGE_OF_RATIOS,
        OperationType.GROWTH_RATE,
        OperationType.ROE,
        OperationType.ROA,
        OperationType.RETURN_ON_AVERAGE_EQUITY,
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
