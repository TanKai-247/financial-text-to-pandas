"""Generate AI Draft Annotations for Dev Set 40 questions (Step 4, Phase 2 Draft Generation)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from finpandas.domain.questions import Question
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.baseline import retrieve_tables_from_corpus
from finpandas.schema_linking import link_table_cells


def detect_unit(question_text: str, link_unit: str | None) -> str:
    text_lower = question_text.lower()
    if "phần trăm" in text_lower or "%" in text_lower or "tỷ lệ" in text_lower:
        return "%"
    if "lần" in text_lower or "hệ số" in text_lower:
        return "lần"
    if "nghìn tỷ" in text_lower:
        return "nghìn tỷ đồng"
    if "trăm tỷ" in text_lower:
        return "trăm tỷ đồng"
    if "tỷ đồng" in text_lower or "tỉ đồng" in text_lower:
        return "tỷ đồng"
    if "triệu đồng" in text_lower:
        return "triệu đồng"
    if "đồng" in text_lower:
        return "đồng"
    return link_unit or "tỷ đồng"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Generate AI Draft Annotations for Dev Set.")
    parser.add_argument(
        "--questions-path",
        type=Path,
        default=Path("data/dev/dev_40_questions.jsonl"),
        help="Path to dev questions jsonl",
    )
    parser.add_argument(
        "--output-jsonl",
        type=Path,
        default=Path("data/dev/dev_40_annotations.jsonl"),
        help="Output annotations JSONL path",
    )
    parser.add_argument(
        "--output-md",
        type=Path,
        default=Path("data/dev/dev_40_review_sheet.md"),
        help="Output markdown review sheet path",
    )
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("data/vifinqa"),
        help="Path to VifinQA root",
    )
    args = parser.parse_args()

    questions_path: Path = args.questions_path
    output_jsonl: Path = args.output_jsonl
    output_md: Path = args.output_md

    dataset = ViFinQADataset(args.data_root)

    with questions_path.open("r", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    print(f"Generating draft annotations for {len(rows)} questions...")

    annotations: list[dict[str, Any]] = []
    md_lines: list[str] = [
        "# PHIẾU DUYỆT NHÃN DEV SET 40 CÂU (AI DRAFT PROPOSAL)",
        "## Kế hoạch Bước 4 — Quy trình kiểm duyệt Human Review",
        "",
        "Báo cáo này hiển thị đề xuất tài liệu (Primary/Alternative), snippet bằng chứng, vị trí trang/bảng/dòng/cột, và giá trị được AI trích xuất để con người kiểm tra nhanh và quyết định nhãn cuối cùng.",
        "",
        "| QID | Phép toán | Câu hỏi tóm tắt | Primary Gold (Đề xuất) | Vị trí Bảng / Dòng / Cột | Giá trị | Đơn vị |",
        "|---:|:---|:---|:---|:---|:---|:---|",
    ]

    for row in rows:
        qid = row["question_id"]
        qtext = row["question"]
        op = row["predicted_operation"]
        q = Question(id=int(qid), text=qtext)

        baseline_docs = row.get("baseline_top_documents", [])
        primary_doc = baseline_docs[0]["doc_id"] if baseline_docs else "UNKNOWN_DOC"
        alt_docs = []
        for d in baseline_docs[1:3]:
            alt_id = d["doc_id"]
            alt_docs.append(
                {
                    "document_id": alt_id,
                    "reason": "unverified_candidate",
                    "evidence_verified": False,
                }
            )

        locator = {
            "page": None,
            "section": "Bảng tài chính",
            "table_title": "Bảng tài chính",
            "row_label": "Chưa xác định",
            "column_label": "Chưa xác định",
        }
        raw_val = None
        unit = detect_unit(qtext, None)
        snippet_text = "Chưa tìm thấy link trong bảng"

        try:
            retrieval = retrieve_tables_from_corpus(
                dataset,
                "data/processed/vifinqa_corpus/corpus.sqlite",
                "data/indexes/vifinqa_bm25/index.sqlite",
                q,
                top_k=5,
            )
            if retrieval.candidates:
                top_cand = retrieval.candidates[0]
                primary_doc = top_cand.report_id or primary_doc
                retrieved_tables = [
                    retrieval.tables[cand.table_id] for cand in retrieval.candidates if cand.table_id in retrieval.tables
                ]
                table_scores = {cand.table_id: cand.score for cand in retrieval.candidates}
                links = link_table_cells(q, retrieval.intent, retrieved_tables, table_scores=table_scores)
                if links:
                    best_link = links[0]
                    ref = best_link.reference
                    table_obj = retrieval.tables.get(ref.table_id)
                    table_title = table_obj.title if table_obj and table_obj.title else "Bảng tài chính"
                    locator = {
                        "page": None,
                        "section": table_title,
                        "table_title": table_title,
                        "row_label": ref.row_label,
                        "column_label": ref.column_label,
                    }
                    raw_val = str(ref.raw_value)
                    unit = detect_unit(qtext, ref.unit)
                    snippet_text = (
                        f"Bảng: '{table_title}' | Dòng: '{ref.row_label}' | Cột: '{ref.column_label}' | Value: {raw_val}"
                    )
        except Exception as exc:
            snippet_text = f"Baseline retrieve warning: {exc}"

        ann = {
            "question_id": qid,
            "question": qtext,
            "primary_gold_document_id": primary_doc,
            "alternative_gold_documents": alt_docs,
            "gold_metadata": {
                "ticker": row.get("ticker_hint", ""),
                "year": row["year_hints"][0] if row.get("year_hints") else None,
                "scope": row.get("scope_hint", "unknown"),
                "report_type": "financial_statements",
            },
            "primary_evidence_locator": locator,
            "verified_raw_value": raw_val,
            "verified_unit": unit,
            "evidence_summary": f"AI Draft: {snippet_text}",
            "matched_terms": [t.strip() for t in row.get("ticker_hint", "").split(",") if t.strip()]
            + [str(y) for y in row.get("year_hints", [])],
            "requires_multiple_documents": False,
            "confidence": "medium",
            "annotator": "ai_draft_generator",
            "review_status": "pending_human_review",
            "notes": "Draft do AI đề xuất. Cần con người kiểm tra nhanh trước khi duyệt sang approved.",
        }
        annotations.append(ann)

        q_short = (qtext[:50] + "...") if len(qtext) > 50 else qtext
        loc_str = f"`{locator['row_label']}` / `{locator['column_label']}`"
        md_lines.append(
            f"| **{qid}** | `{op}` | {q_short} | `{primary_doc}` | {loc_str} | **{raw_val or 'N/A'}** | {unit} |"
        )

    with output_jsonl.open("w", encoding="utf-8") as f:
        for ann in annotations:
            f.write(json.dumps(ann, ensure_ascii=False) + "\n")

    with output_md.open("w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"Successfully wrote {len(annotations)} AI draft annotations to {output_jsonl}")
    print(f"Successfully generated human review sheet at {output_md}")


if __name__ == "__main__":
    main()
