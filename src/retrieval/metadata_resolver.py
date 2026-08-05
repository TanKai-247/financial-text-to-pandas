"""Resolve requirements to actual document IDs in the corpus."""

from __future__ import annotations

import sys
from .requirement_builder import ReportRequirement


def resolve_requirement(
    requirement: ReportRequirement,
    corpus_document_ids: set[str],
) -> list[str]:
    """
    Tìm danh sách document IDs hợp lệ trong corpus dựa trên requirement.
    Hỗ trợ cả trường hợp ID có hậu tố (ví dụ: _1, _2).
    """
    matches = []

    for scope in requirement.scope_candidates:
        prefix = (
            f"{requirement.ticker}_financial_statements_"
            f"{requirement.year}_{scope}"
        )

        scope_matches = sorted(
            document_id
            for document_id in corpus_document_ids
            if document_id == prefix
            or document_id.startswith(prefix + "_")
        )

        matches.extend(scope_matches)

    return matches


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    corpus_document_ids = {
        "BSR_financial_statements_2022_consolidated",
        "OCB_financial_statements_2022_consolidated_1",
        "OCB_financial_statements_2021_separate",
    }

    req_bsr = ReportRequirement(
        ticker="BSR",
        year=2022,
        scope_candidates=["consolidated", "separate"]
    )
    
    resolved_bsr = resolve_requirement(req_bsr, corpus_document_ids)
    print(f"BSR requirement: {req_bsr.to_dict()}")
    print(f"Resolved BSR: {resolved_bsr}\n")

    req_ocb = ReportRequirement(
        ticker="OCB",
        year=2022,
        scope_candidates=["consolidated", "separate"]
    )

    resolved_ocb = resolve_requirement(req_ocb, corpus_document_ids)
    print(f"OCB requirement: {req_ocb.to_dict()}")
    print(f"Resolved OCB: {resolved_ocb}")

    assert resolved_ocb == ["OCB_financial_statements_2022_consolidated_1"], "OCB resolve failed!"
    print("\nTest passed!")
