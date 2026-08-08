"""Turn one financial question into named metric requirements."""

from __future__ import annotations

import re
from dataclasses import dataclass

from finpandas.domain.enums import OperationType
from finpandas.domain.questions import QueryIntent, Question
from finpandas.query_understanding.rules import extract_metric_terms, fold_text


@dataclass(frozen=True, slots=True)
class MetricRequirement:
    """One semantic value required by a scalar calculation."""

    name: str
    query: str

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.query.strip():
            raise ValueError("Metric requirement name and query must not be blank.")


def _clean_clause(clause: str, intent: QueryIntent) -> str:
    canonical = _canonical_metric(fold_text(clause))
    if canonical:
        return canonical
    entities = [*intent.companies, *intent.tickers]
    tokens = extract_metric_terms(clause, entities)
    removable_prefixes = {"tinh", "he", "so", "gia", "tri", "toan"}
    while len(tokens) > 1 and tokens[0] in removable_prefixes:
        tokens.pop(0)
    return " ".join(tokens)


METRIC_ALIASES = (
    (
        r"tien thue.*(?:duoi|den).*1 nam",
        (
            "tien thue toi thieu thu duoc trong tuong lai "
            "hop dong thue hoat dong duoi mot nam"
        ),
    ),
    (
        r"tong.*tien thue.*tuong lai",
        (
            "tong cong tien thue toi thieu thu duoc trong tuong lai "
            "hop dong thue hoat dong"
        ),
    ),
    (
        r"(?:tong )?thu lao.*(?:thanh vien quan ly|quan ly chu chot)",
        "tong thu nhap thanh vien quan ly chu chot ban kiem soat",
    ),
    (r"so co phieu pho thong.*binh quan gia quyen", "co phieu pho thong binh quan gia quyen"),
    (r"gia tri con lai.*tai san co dinh vo hinh", "gia tri con lai tai san co dinh vo hinh"),
    (r"tang tai san co dinh", "mua sam xay dung tai san co dinh"),
    (r"tscd huu hinh", "tai san co dinh huu hinh"),
    (r"tscd", "tai san co dinh"),
    (r"chi phi xay dung co ban do dang", "chi phi xay dung co ban do dang"),
    (r"gia goc.*hang gui di ban", "hang gui di ban"),
    (r"tien gui.*dai dien chu so huu", "tien gui tai dai dien chu so huu"),
    (r"ty le so huu", "ty le so huu"),
    (r"loi ich kinh te", "loi ich kinh te"),
    (r"phai tra nguoi ban.*ngan han", "phai tra nguoi ban ngan han"),
    (r"co tuc.*(?:khoan )?dau tu", "tien thu co tuc loi nhuan duoc chia khoan dau tu"),
    (r"chi phi tra truoc ngan han", "chi phi tra truoc ngan han"),
    (r"chi phi tra truoc dai han", "chi phi tra truoc dai han"),
    (r"dau tu (?:tai chinh )?ngan han", "dau tu tai chinh ngan han"),
    (r"dau tu (?:tai chinh )?dai han", "dau tu tai chinh dai han"),
    (r"von chu so huu", "von chu so huu"),
    (r"phan lai.*(?:lien doanh.*lien ket|lien ket.*lien doanh)", "phan lai lien doanh lien ket"),
    (r"loi nhuan thuan.*hop nhat", "loi nhuan thuan tu hoat dong kinh doanh"),
    (r"loi nhuan sau thue", "loi nhuan sau thue"),
    (r"loi nhuan gop", "loi nhuan gop"),
    (r"doanh thu thuan", "doanh thu thuan"),
    (r"tong tai san", "tong tai san"),
    (r"chi phi nhan vien", "chi phi nhan vien"),
)


def _canonical_metric(folded: str) -> str | None:
    return next(
        (canonical for pattern, canonical in METRIC_ALIASES if re.search(pattern, folded)),
        None,
    )


def _entity_qualified_metric(text: str, intent: QueryIntent, canonical: str) -> str:
    if canonical not in {"ty le so huu", "loi ich kinh te"}:
        return canonical
    canonical_tokens = set(canonical.split())
    ignored = canonical_tokens | {
        "cong",
        "ty",
        "ctcp",
        "cp",
        "tnhh",
        "cuoi",
        "den",
        "ngay",
        "nam",
        "phan",
        "tram",
    }
    extras = [
        token
        for token in extract_metric_terms(text, [*intent.companies, *intent.tickers])
        if token not in ignored and not token.isdigit()
    ]
    return " ".join([canonical, *dict.fromkeys(extras)])


def _ratio_requirements(text: str, intent: QueryIntent) -> tuple[MetricRequirement, ...]:
    folded = fold_text(text)
    separator = (
        " tren "
        if " tren " in f" {folded} "
        else " so voi "
        if " so voi " in f" {folded} "
        else None
    )
    if separator is None:
        if "ty trong " in folded:
            part = folded.split("ty trong ", 1)[1]
            for prefix in ("cua ", "nam ", "trong ", "so voi "):
                if prefix in part:
                    part = part.split(prefix, 1)[0].strip()
            num = _clean_clause(part, intent)
            if num:
                num_tokens = num.split()
                den = "tong " + " ".join(num_tokens[:2]) if len(num_tokens) >= 2 else "tong " + num
                return (
                    MetricRequirement("numerator", num),
                    MetricRequirement("denominator", den),
                )
        canonical = _canonical_metric(folded)
        query = (
            _entity_qualified_metric(text, intent, canonical)
            if canonical
            else intent.metrics[0]
            if intent.metrics
            else _clean_clause(text, intent)
        )
        return (MetricRequirement("value", query),)
    left, right = folded.split(separator, 1)
    for prefix in ("ty le phan tram ", "ty le ", "ty so "):
        if prefix in left:
            left = left.rsplit(prefix, 1)[1]
    right = re.split(
        r"\s+cho\s+\d+\s+cong ty\b",
        right,
        maxsplit=1,
    )[0]
    numerator = _clean_clause(left, intent)
    denominator = _clean_clause(right, intent)
    if not numerator or not denominator:
        query = _canonical_metric(folded) or (
            intent.metrics[0] if intent.metrics else _clean_clause(text, intent)
        )
        return (MetricRequirement("value", query),)
    return (
        MetricRequirement("numerator", numerator),
        MetricRequirement("denominator", denominator),
    )


def extract_metric_requirements(
    question: Question | str, intent: QueryIntent
) -> tuple[MetricRequirement, ...]:
    """Return conservative named inputs for directly computable operations."""
    text = question.text if isinstance(question, Question) else question
    folded = fold_text(text)
    operation = intent.operation
    if operation in {
        OperationType.RATIO,
        OperationType.AVERAGE_OF_RATIOS,
    }:
        return _ratio_requirements(text, intent)
    if operation in (OperationType.ROE, OperationType.RETURN_ON_AVERAGE_EQUITY):
        return (
            MetricRequirement("net_income", "loi nhuan sau thue"),
            MetricRequirement("equity", "von chu so huu"),
        )
    if operation == OperationType.ROA:
        return (
            MetricRequirement("net_income", "loi nhuan sau thue"),
            MetricRequirement("assets", "tong tai san"),
        )
    if operation == OperationType.DEBT_TO_EQUITY:
        return (
            MetricRequirement("debt", "no phai tra"),
            MetricRequirement("equity", "von chu so huu"),
        )
    if operation == OperationType.PROFIT_MARGIN:
        if "bien loi nhuan gop" in folded:
            numerator = "loi nhuan gop"
        elif "bien loi nhuan hoat dong" in folded:
            numerator = "loi nhuan thuan tu hoat dong kinh doanh"
        else:
            numerator = "loi nhuan sau thue"
        return (
            MetricRequirement("net_income", numerator),
            MetricRequirement("revenue", "doanh thu thuan"),
        )
    canonical = _canonical_metric(folded)
    query = (
        _entity_qualified_metric(text, intent, canonical)
        if canonical
        else intent.metrics[0]
        if intent.metrics
        else _clean_clause(text, intent)
    )
    return (MetricRequirement("value", query),)
