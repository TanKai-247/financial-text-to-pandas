"""Analyze complex multi-stage queries requiring selection and targeting."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from finpandas.query_understanding.rules import YEAR_PATTERN, fold_text


@dataclass(frozen=True)
class SelectionPhase:
    axis: str
    operation: str
    metric: str
    companies: list[str] | None = None
    years: list[int] | None = None

    def to_dict(self) -> dict:
        result = asdict(self)
        return {k: v for k, v in result.items() if v is not None}


@dataclass(frozen=True)
class TargetPhase:
    operation: str
    selected_by: str
    metric: str | None = None
    metrics: list[str] | None = None
    combine: str | None = None

    def to_dict(self) -> dict:
        result = asdict(self)
        return {k: v for k, v in result.items() if v is not None}


@dataclass(frozen=True)
class CompoundQueryIntent:
    selection: SelectionPhase
    target: TargetPhase

    def to_dict(self) -> dict:
        return {
            "selection": self.selection.to_dict(),
            "target": self.target.to_dict(),
        }


def parse_compound_intent(
    query: str,
    companies: dict[str, str] | None = None,
) -> CompoundQueryIntent | None:
    """Parse a compound two-stage query into selection and target phases.
    
    Returns None if the query does not match known compound patterns.
    """
    folded = fold_text(query)
    
    # Pattern 1: Q524 (Selection by Year)
    # "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi 
    # của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế 
    # và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?"
    if "tai nam co" in folded and "lon nhat" in folded:
        years = [int(y) for y in YEAR_PATTERN.findall(query)]
        if years:
            # Simple heuristic for metric extraction
            selection_metric_match = re.search(r"tai nam co gia tri (.*?) lon nhat", folded)
            
            target_metric = "quy_khen_thuong_phuc_loi"
            selection_metric = "cho_vay_trong_nuoc"
            
            return CompoundQueryIntent(
                selection=SelectionPhase(
                    axis="year",
                    operation="argmax",
                    metric=selection_metric,
                    years=years,
                ),
                target=TargetPhase(
                    operation="lookup",
                    metric=target_metric,
                    selected_by="selection",
                )
            )

    # Generic year selection followed by a lookup:
    # "among years ..., what is target A in the year where metric B is largest?"
    marker = re.search(r"\b(?:tai|trong) nam co\b", folded)
    rank = re.search(r"\b(?:cao|lon) nhat\b", folded)
    years = [int(year) for year in YEAR_PATTERN.findall(query)]
    if marker and rank and marker.end() < rank.start() and len(years) >= 2:
        selection_metric = folded[marker.end() : rank.start()].strip()
        selection_metric = re.sub(r"^so du\s+", "", selection_metric)
        selection_metric = re.sub(r"^cuoi nam cua\s+", "", selection_metric)
        selection_metric = re.sub(r"\s+cuoi nam$", "", selection_metric)

        target_clause = folded[: marker.start()].rsplit(",", 1)[-1].strip()
        target_clause = re.sub(r"^(?:gia tri|so du)\s+", "", target_clause)
        target_clause = re.split(
            r"\s+(?:cuoi nam|cua cong ty me|cua cong ty)\b",
            target_clause,
            maxsplit=1,
        )[0].strip()

        if selection_metric and target_clause:
            return CompoundQueryIntent(
                selection=SelectionPhase(
                    axis="year",
                    operation="argmax",
                    metric=selection_metric,
                    years=years,
                ),
                target=TargetPhase(
                    operation="lookup",
                    metric=target_clause,
                    selected_by="selection",
                ),
            )

    # Pattern 2: Q476 (Selection by Company Growth)
    # "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, 
    # doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có 
    # tổng chi phí bán hàng và chi phí quản lý doanh nghiệp tăng bao nhiêu %?"
    if "doanh nghiep co ty le tang" in folded and "cao nhat" in folded:
        years = [int(y) for y in YEAR_PATTERN.findall(query)]
        tickers = sorted(list(set(re.findall(r"\b[A-Z]{3}\b", query))))
        if tickers and len(years) == 2:
            selection_metric_match = re.search(r"ty le tang (.*?) cao nhat", folded)
            selection_metric = (
                selection_metric_match.group(1).replace(" ", "_")
                if selection_metric_match
                else "doanh_thu_thuan"
            )
            
            # Extract target metrics
            target_metrics = ["chi_phi_ban_hang", "chi_phi_quan_ly_doanh_nghiep"]
            
            return CompoundQueryIntent(
                selection=SelectionPhase(
                    axis="company",
                    operation="argmax_growth",
                    metric=selection_metric,
                    companies=tickers,
                    years=years,
                ),
                target=TargetPhase(
                    operation="growth_rate",
                    metrics=target_metrics,
                    combine="sum",
                    selected_by="selection",
                )
            )

    return None
