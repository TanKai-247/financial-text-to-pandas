"""Financial Metric Ontology (A4) for schema linking and semantic disambiguation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from finpandas.query_understanding.rules import fold_tokens


@dataclass(frozen=True, slots=True)
class MetricOntologyEntry:
    metric_id: str
    strong_aliases: tuple[str, ...]
    weak_aliases: tuple[str, ...]
    negative_terms: tuple[str, ...]
    compatible_reports: tuple[str, ...]
    expected_value_type: str = "money"


STRONG_BONUS = 0.18
WEAK_BONUS = 0.07
NEGATIVE_PENALTY = -0.20


FINANCIAL_METRICS_ONTOLOGY: tuple[MetricOntologyEntry, ...] = (
    MetricOntologyEntry(
        metric_id="net_profit_parent_shareholders",
        strong_aliases=(
            "loi nhuan sau thue cua co dong cong ty me",
            "loi nhuan sau thue thuoc ve co dong cong ty me",
            "loi nhuan sau thue cua co dong cua cong ty me",
            "lnst cua co dong cong ty me",
            "lnst co dong cong ty me",
            "lnst cd cong ty me",
            "loi nhuan sau thue cd cong ty me",
            "loi nhuan sau thue thuoc ve co dong cua cong ty",
            "loi nhuan sau thue cua co dong cong ty me nam",
        ),
        weak_aliases=(
            "co dong cong ty me",
            "cd cong ty me",
            "thuoc ve co dong cong ty me",
            "vcsh co dong cong ty me",
        ),
        negative_terms=(
            "chua phan phoi",
            "co dong khong kiem soat",
            "khong kiem soat",
            "truoc thue",
            "loi nhuan sau thue chua phan phoi",
            "loi nhuan sau thue tndn",
        ),
        compatible_reports=("income_statement",),
    ),
    MetricOntologyEntry(
        metric_id="net_profit_total",
        strong_aliases=(
            "loi nhuan sau thue thu nhap doanh nghiep",
            "loi nhuan sau thue tndn",
            "tong loi nhuan sau thue",
            "loi nhuan thuan sau thue",
            "tong lnst",
        ),
        weak_aliases=(
            "loi nhuan sau thue",
            "loi nhuan sau thue nam",
            "lnst",
        ),
        negative_terms=(
            "chua phan phoi",
            "co dong khong kiem soat",
            "co dong cong ty me",
            "cd cong ty me",
            "truoc thue",
            "tu hoat dong kinh doanh",
            "gop",
        ),
        compatible_reports=("income_statement",),
    ),
    MetricOntologyEntry(
        metric_id="net_revenue",
        strong_aliases=(
            "doanh thu thuan ve ban hang va cung cap dich vu",
            "doanh thu thuan ban hang va cung cap dich vu",
            "doanh thu thuan tu ban hang va cung cap dich vu",
            "doanh thu thuan",
        ),
        weak_aliases=(
            "doanh thu hoat dong kinh doanh chinh",
        ),
        negative_terms=(
            "tai chinh",
            "doanh thu hoat dong tai chinh",
            "thu nhap khac",
            "giam tru",
            "chua thuc hien",
            "cac khoan giam tru",
        ),
        compatible_reports=("income_statement",),
    ),
    MetricOntologyEntry(
        metric_id="financial_revenue",
        strong_aliases=(
            "doanh thu hoat dong tai chinh",
            "doanh thu tu hoat dong tai chinh",
            "doanh thu tai chinh",
        ),
        weak_aliases=(
            "thu nhap tai chinh",
            "hoat dong tai chinh",
        ),
        negative_terms=(
            "ban hang",
            "thuan",
            "thu nhap khac",
            "chi phi tai chinh",
            "lai vay",
        ),
        compatible_reports=("income_statement",),
    ),
    MetricOntologyEntry(
        metric_id="equity_parent_shareholders",
        strong_aliases=(
            "von chu so huu thuoc co dong cong ty me",
            "von chu so huu cua co dong cong ty me",
            "von chu so huu thuoc ve co dong cong ty me",
            "vcsh co dong cong ty me",
        ),
        weak_aliases=(
            "vcsh thuoc cong ty me",
            "von chu so huu co dong me",
        ),
        negative_terms=(
            "von gop",
            "no phai tra",
            "co dong khong kiem soat",
            "thang du",
            "co phieu",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="total_equity",
        strong_aliases=(
            "tong von chu so huu",
            "tong vcsh",
        ),
        weak_aliases=(
            "von chu so huu",
            "vcsh",
        ),
        negative_terms=(
            "von gop",
            "thuoc co dong cong ty me",
            "co dong khong kiem soat",
            "no phai tra",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="owner_contributed_capital",
        strong_aliases=(
            "von gop cua chu so huu",
            "von dau tu cua chu so huu",
            "von dieu le",
        ),
        weak_aliases=(
            "von chu so huu gop",
        ),
        negative_terms=(
            "thang du",
            "chua phan phoi",
            "co phieu quy",
            "no phai tra",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="total_liabilities",
        strong_aliases=(
            "no phai tra",
            "tong no phai tra",
        ),
        weak_aliases=(
            "tong no",
            "no phai tra nam",
        ),
        negative_terms=(
            "vay va no",
            "no ngan han",
            "no dai han",
            "von chu so huu",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="borrowings_total",
        strong_aliases=(
            "vay va no thue tai chinh",
            "tong vay va no thue tai chinh",
            "vay va no thue tai chinh ngan han va dai han",
            "no vay",
        ),
        weak_aliases=(
            "tien vay",
        ),
        negative_terms=(
            "thue va cac khoan phai nop nha nuoc",
            "thue thu nhap doanh nghiep",
            "thue gia tri gia tang",
            "tong no phai tra",
            "phai tra nguoi ban",
            "phai tra khac",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="total_assets",
        strong_aliases=(
            "tong cong tai san",
            "tong tai san",
        ),
        weak_aliases=(
            "cong tai san",
        ),
        negative_terms=(
            "ngan han",
            "dai han",
            "co dinh",
            "do dang",
            "tai san luu dong",
        ),
        compatible_reports=("balance_sheet",),
    ),
    MetricOntologyEntry(
        metric_id="retained_earnings",
        strong_aliases=(
            "loi nhuan sau thue chua phan phoi",
            "lnst chua phan phoi",
        ),
        weak_aliases=(
            "loi nhuan chua phan phoi",
            "chua phan phoi",
        ),
        negative_terms=(
            "truoc thue",
            "tong loi nhuan sau thue",
            "thue tndn",
            "co dong khong kiem soat",
        ),
        compatible_reports=("balance_sheet",),
    ),
)


def _matches_phrase(text_tokens: tuple[str, ...], phrase_tokens: tuple[str, ...]) -> bool:
    if not phrase_tokens:
        return False
    phrase_len = len(phrase_tokens)
    if len(text_tokens) < phrase_len:
        return False
    for idx in range(len(text_tokens) - phrase_len + 1):
        if text_tokens[idx : idx + phrase_len] == phrase_tokens:
            return True
    return False


def _matches_any(text_tokens: tuple[str, ...], aliases: Sequence[str]) -> bool:
    for alias in aliases:
        alias_tokens = tuple(fold_tokens(alias))
        if _matches_phrase(text_tokens, alias_tokens):
            return True
    return False


def evaluate_ontology_match(
    question_text: str,
    row_label: str,
    *,
    report_type: str | None = None,
    candidate_value_type: str | None = None,
) -> float:
    """Evaluate A4 ontology similarity adjustment for a candidate row label against a question."""
    question_tokens = tuple(fold_tokens(question_text))
    row_tokens = tuple(fold_tokens(row_label))

    scores: list[float] = []

    for entry in FINANCIAL_METRICS_ONTOLOGY:
        question_strong = _matches_any(question_tokens, entry.strong_aliases)
        question_weak = _matches_any(question_tokens, entry.weak_aliases)

        if not question_strong and not question_weak:
            continue

        row_strong = _matches_any(row_tokens, entry.strong_aliases)
        row_weak = _matches_any(row_tokens, entry.weak_aliases)
        row_negative = _matches_any(row_tokens, entry.negative_terms)

        if row_strong:
            score = STRONG_BONUS if question_strong else WEAK_BONUS
        elif row_weak:
            score = WEAK_BONUS
        elif row_negative:
            score = NEGATIVE_PENALTY
        else:
            score = 0.0

        if score > 0 and report_type is not None and report_type not in entry.compatible_reports:
            score -= 0.10

        if score > 0 and candidate_value_type is not None and candidate_value_type == entry.expected_value_type:
            score += 0.03

        scores.append(score)

    if not scores:
        return 0.0

    positive_scores = [score for score in scores if score > 0]
    if positive_scores:
        return max(positive_scores)

    return min(scores)
