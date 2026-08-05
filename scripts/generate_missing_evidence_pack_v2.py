"""Generate Missing Evidence Pack v2, Reviewed Annotations, and Unresolved list for 32 pending questions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
import pandas as pd

from finpandas.domain.questions import Question
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.baseline import retrieve_tables_from_corpus
from dev_40_slot_metadata import get_slot_metadata


COMPLETE_8 = {13, 55, 60, 74, 130, 339, 359, 701}
PARTIAL_21 = {119, 146, 224, 481, 524, 582, 592, 609, 616, 650, 686, 688, 712, 742, 760, 766, 784, 857, 931, 962, 1006}
COMPLEX_BATCH2_6 = {369, 385, 406, 466, 471, 476}
COMPLEX_BATCH3_5 = {490, 508, 534, 545, 920}


def df_to_markdown_table(df: pd.DataFrame, max_rows: int = 15) -> str:
    sub_df = df.head(max_rows)
    headers = [str(c) for c in sub_df.columns]
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for _, row in sub_df.iterrows():
        row_str = " | ".join(str(val) if pd.notna(val) else "" for val in row)
        lines.append(f"| {row_str} |")
    if len(df) > max_rows:
        lines.append(f"| ... ({len(df) - max_rows} dòng nữa) " + " | ".join(["..."] * (len(headers) - 1)) + " |")
    return "\n".join(lines)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Generate Missing Evidence Pack v2.")
    parser.add_argument("--questions-path", type=Path, default=Path("data/dev/dev_40_questions.jsonl"))
    parser.add_argument("--annotations-path", type=Path, default=Path("data/dev/dev_40_annotations.jsonl"))
    parser.add_argument("--reviewed-out", type=Path, default=Path("data/dev/dev_40_annotations_reviewed.jsonl"))
    parser.add_argument("--unresolved-out", type=Path, default=Path("data/dev/dev_40_unresolved.jsonl"))
    parser.add_argument("--pack-out", type=Path, default=Path("data/dev/dev_40_missing_evidence_pack_v2.md"))
    args = parser.parse_args()

    with args.questions_path.open("r", encoding="utf-8") as f:
        questions_map = {json.loads(line)["question_id"]: json.loads(line) for line in f if line.strip()}

    with args.annotations_path.open("r", encoding="utf-8") as f:
        annotations = [json.loads(line) for line in f if line.strip()]

    dataset = ViFinQADataset(Path("data/vifinqa"))

    reviewed_annotations = []
    unresolved_annotations = []

    for ann in annotations:
        qid = ann["question_id"]
        meta = get_slot_metadata(qid)
        new_ann = dict(ann)

        if qid in COMPLETE_8:
            new_ann["review_status"] = "approved"
            new_ann["confidence"] = "high"
        else:
            new_ann["review_status"] = "needs_revision"
            # Move primary to draft_primary_gold_document_id if not null
            if new_ann.get("primary_gold_document_id") is not None:
                new_ann["draft_primary_gold_document_id"] = new_ann["primary_gold_document_id"]
                new_ann["primary_gold_document_id"] = None

        new_ann["missing_evidence_slots"] = meta.get("missing_evidence_slots", [])
        new_ann["required_evidence_slots"] = meta.get("required_evidence_slots", [])
        new_ann["covered_evidence_slots"] = meta.get("covered_evidence_slots", [])
        new_ann["evidence_status"] = meta.get("evidence_status", "EVIDENCE_PARTIAL")

        reviewed_annotations.append(new_ann)
        if qid not in COMPLETE_8:
            unresolved_annotations.append(new_ann)

    # Write JSONL files
    with args.reviewed_out.open("w", encoding="utf-8") as f:
        for item in reviewed_annotations:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    with args.unresolved_out.open("w", encoding="utf-8") as f:
        for item in unresolved_annotations:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"Written {len(reviewed_annotations)} to {args.reviewed_out}")
    print(f"Written {len(unresolved_annotations)} to {args.unresolved_out}")

    # Generate Markdown pack
    md: list[str] = [
        "# EVIDENCE PACK V2 — BỔ SUNG EVIDENCE CHO 32 CÂU CHƯA KHÓA (DEV SET)",
        "## Hồ sơ Kiểm chứng Vòng 2 theo 3 Batch: Partial (21 câu), Complex 1 (6 câu), Complex 2 (5 câu)",
        "",
        "Tài liệu này tổ chức evidence bổ sung theo yêu cầu cho **32 câu chưa khóa** (`needs_revision`).",
        "- **Batch 1 (21 câu `EVIDENCE_PARTIAL`)**: Chỉ tìm đúng `missing_evidence_slots` có mục tiêu.",
        "- **Batch 2 & Batch 3 (11 câu `EVIDENCE_INSUFFICIENT`)**: Tạo section mở rộng theo ma trận **`công ty × năm × chỉ tiêu`**.",
        "",
        "---",
        "",
    ]

    def render_question_section(qid: int, title_prefix: str) -> list[str]:
        lines = []
        meta = get_slot_metadata(qid)
        qdata = questions_map.get(qid, {})
        qtext = qdata.get("question", "")
        op = qdata.get("predicted_operation", "UNKNOWN")

        lines.append(f"# QID {qid} — {title_prefix}")
        lines.append(f"**Câu hỏi**: {qtext}")
        lines.append(f"**Operation**: `{op}`")
        lines.append("")
        lines.append("## Missing evidence requested")
        for slot in meta.get("missing_evidence_slots", []):
            lines.append(f"- `{slot}`")
        lines.append("")
        lines.append("## Search results")
        lines.append("")

        # Attempt to retrieve targeted tables from corpus
        q_obj = Question(id=qid, text=qtext)
        try:
            retrieval = retrieve_tables_from_corpus(
                dataset,
                "data/processed/vifinqa_corpus/corpus.sqlite",
                "data/indexes/vifinqa_bm25/index.sqlite",
                q_obj,
                top_k=2,
            )
            cand_idx = 1
            for cand in retrieval.candidates[:2]:
                t = retrieval.tables.get(cand.table_id)
                if not t:
                    continue
                page_hint = t.source.page_hint if t.source and t.source.page_hint else "N/A"
                scope_str = t.metadata.get("scope", "N/A")
                unit_str = t.unit or "đồng"

                lines.append(f"### Candidate {cand_idx}")
                lines.append(f"- **document_id**: `{t.report_id}`")
                lines.append(f"- **source_path**: `data/vifinqa/financial_statements/{t.metadata.get('ticker', '')}/{t.metadata.get('fiscal_year', '')}/{t.report_id}/{t.report_id}_extracted.txt`")
                lines.append(f"- **page**: `{page_hint}`")
                lines.append(f"- **table_id**: `{t.table_id}`")
                lines.append(f"- **scope**: `{scope_str}`")
                lines.append(f"- **source_unit**: `{unit_str}`")
                lines.append("")

                try:
                    df = t.dataframe
                    if df is not None and not df.empty:
                        lines.append(df_to_markdown_table(df, max_rows=10))
                    else:
                        lines.append("*Bảng trống*")
                except Exception as ex:
                    lines.append(f"*Không thể hiển thị DataFrame: {ex}*")
                lines.append("")
                cand_idx += 1

                if meta["evidence_status"] == "EVIDENCE_INSUFFICIENT" and cand_idx > 2:
                    break
        except Exception as e:
            lines.append(f"*Lỗi truy xuất: {e}*")
            lines.append("")

        if meta["evidence_status"] == "EVIDENCE_INSUFFICIENT":
            lines.append("### 📌 Ma trận Mở rộng Bắt buộc (Công ty × Năm × Chỉ tiêu)")
            lines.append("| Công ty | Năm | Chỉ tiêu cần xác minh | Trạng thái Evidence |")
            lines.append("|---|---|---|---|")
            for req in meta.get("required_evidence_slots", []):
                lines.append(f"| Nhiều công ty | Các năm | `{req}` | Đang xác minh / Chưa đủ |")
            lines.append("")

        lines.append("## Coverage after retrieval")
        req_count = len(meta.get("required_evidence_slots", []))
        cov_count = len(meta.get("covered_evidence_slots", []))
        miss_count = len(meta.get("missing_evidence_slots", []))
        lines.append(f"- **required**: `{req_count}`")
        lines.append(f"- **found**: `{cov_count}`")
        lines.append(f"- **missing**: `{miss_count}`")
        lines.append("")

        lines.append("## Calculation inputs")
        lines.append(f"- **numerator**: `{meta.get('calculation_inputs', {}).get('numerator', 'N/A')}`")
        lines.append(f"- **denominator**: `{meta.get('calculation_inputs', {}).get('denominator', 'N/A')}`")
        lines.append(f"- **formula**: `{meta.get('calculation_formula', 'N/A')}`")
        lines.append(f"- **calculated_answer**: `{meta.get('normalized_answer', 'Pending')}`")
        lines.append(f"- **target_unit**: `{meta.get('target_unit', 'N/A')}`")
        lines.append("")
        lines.append("---")
        lines.append("")
        return lines

    # Batch 1: 21 Partial
    md.extend([
        "# =====================================================================",
        "# BATCH 1: 21 CÂU EVIDENCE_PARTIAL (BỔ SUNG CÓ MỤC TIÊU)",
        "# =====================================================================",
        "",
    ])
    for qid in sorted(PARTIAL_21):
        md.extend(render_question_section(qid, "🟡 EVIDENCE_PARTIAL (Bổ sung có mục tiêu)"))

    # Batch 2: 6 Complex
    md.extend([
        "# =====================================================================",
        "# BATCH 2: 6 CÂU PHỨC TẠP (EVIDENCE_INSUFFICIENT - PHẦN 1: Q369 -> Q476)",
        "# =====================================================================",
        "",
    ])
    for qid in sorted(COMPLEX_BATCH2_6):
        md.extend(render_question_section(qid, "🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Batch 2)"))

    # Batch 3: 5 Complex
    md.extend([
        "# =====================================================================",
        "# BATCH 3: 5 CÂU PHỨC TẠP (EVIDENCE_INSUFFICIENT - PHẦN 2: Q490 -> Q920)",
        "# =====================================================================",
        "",
    ])
    for qid in sorted(COMPLEX_BATCH3_5):
        md.extend(render_question_section(qid, "🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Batch 3)"))

    with args.pack_out.open("w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print(f"Successfully generated Missing Evidence Pack v2 at {args.pack_out}")


if __name__ == "__main__":
    main()
