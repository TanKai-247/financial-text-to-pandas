"""Generate full evidence viewer Markdown with complete tables, source paths, locators, and slot metadata for all 40 Dev Set questions."""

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
from finpandas.schema_linking import link_table_cells
from dev_40_slot_metadata import get_slot_metadata


def find_txt_source_path(report_id: str, ticker: str, fiscal_year: Any) -> str:
    year_str = str(fiscal_year) if fiscal_year else ""
    if ticker and year_str:
        direct = (
            Path("data/vifinqa/financial_statements")
            / ticker
            / year_str
            / report_id
            / f"{report_id}_extracted.txt"
        )
        if direct.exists():
            return str(direct)

    # Search in financial_statements
    matches = list(Path("data/vifinqa/financial_statements").glob(f"**/{report_id}_extracted.txt"))
    if matches:
        return str(matches[0])
    return f"data/vifinqa/financial_statements/<TICKER>/<YEAR>/{report_id}/{report_id}_extracted.txt"


def df_to_markdown_table(df: pd.DataFrame) -> str:
    headers = [str(c) for c in df.columns]
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for _, row in df.iterrows():
        row_str = " | ".join(str(val) if pd.notna(val) else "" for val in row)
        lines.append(f"| {row_str} |")
    return "\n".join(lines)


def format_yaml_list(items: list[Any]) -> str:
    if not items:
        return "[]"
    lines = [""]
    for item in items:
        lines.append(f"  - {item}")
    return "\n".join(lines)


def format_yaml_dict(data: dict[str, Any]) -> str:
    if not data:
        return "{}"
    lines = [""]
    for k, v in data.items():
        lines.append(f"  {k}: {v}")
    return "\n".join(lines)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Generate full evidence viewer for dev set.")
    parser.add_argument(
        "--questions-path",
        type=Path,
        default=Path("data/dev/dev_40_questions.jsonl"),
    )
    parser.add_argument(
        "--annotations-path",
        type=Path,
        default=Path("data/dev/dev_40_annotations.jsonl"),
    )
    parser.add_argument(
        "--output-md",
        type=Path,
        default=Path("data/dev/dev_40_full_evidence_viewer.md"),
    )
    args = parser.parse_args()

    with args.questions_path.open("r", encoding="utf-8") as f:
        questions_map = {json.loads(line)["question_id"]: json.loads(line) for line in f if line.strip()}

    with args.annotations_path.open("r", encoding="utf-8") as f:
        annotations = [json.loads(line) for line in f if line.strip()]

    dataset = ViFinQADataset(Path("data/vifinqa"))

    md_lines: list[str] = [
        "# TỔNG HỢP BẰNG CHỨNG GỐC CHI TIẾT & EVIDENCE SLOT PLANNER — DEV SET 40 CÂU (STEP 4)",
        "## Hồ sơ Kiểm chứng Báo cáo Tài chính Gốc, Trích xuất Bảng từ AI & Kiểm soát Slot",
        "",
        "Tài liệu này tổng hợp đầy đủ 12 trường thông tin kiểm chứng và các thông số quản trị Evidence Slots theo 3 nhóm phân loại: `EVIDENCE_COMPLETE` (8 câu), `EVIDENCE_PARTIAL` (19 câu), và `EVIDENCE_INSUFFICIENT` (13 câu).",
        "",
        "---",
        "",
    ]

    for ann in annotations:
        qid = ann["question_id"]
        qdata = questions_map.get(qid, {})
        slot_meta = get_slot_metadata(qid)

        qtext = ann.get("question") or qdata.get("question", "")
        op = qdata.get("predicted_operation", "UNKNOWN")
        ticker = qdata.get("ticker_hint", ann.get("gold_metadata", {}).get("ticker", "N/A"))
        years = qdata.get("year_hints", [ann.get("gold_metadata", {}).get("year", "N/A")])
        scope = qdata.get("scope_hint", ann.get("gold_metadata", {}).get("scope", "N/A"))

        primary_doc = ann.get("primary_gold_document_id", "N/A")
        alt_docs = [
            d["document_id"] if isinstance(d, dict) else str(d)
            for d in ann.get("alternative_gold_documents", [])
        ]

        locator = ann.get("primary_evidence_locator", {})
        row_label = ann["primary_evidence_locator"].get("row_label", locator.get("row_label", "N/A"))
        val = ann.get("verified_raw_value", "N/A")
        unit = ann.get("verified_unit", "N/A")

        status_badge = {
            "EVIDENCE_COMPLETE": "🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)",
            "EVIDENCE_PARTIAL": "🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)",
            "EVIDENCE_INSUFFICIENT": "🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)",
        }.get(slot_meta["evidence_status"], f"⚪ {slot_meta['evidence_status']}")

        md_lines.extend(
            [
                f"### Câu {qid} — {status_badge}",
                "",
                f"1. **Câu hỏi đầy đủ**: {qtext}",
                f"2. **Operation dự đoán**: `{op}`",
                f"3. **Các ticker, năm và scope cần tìm**: Ticker: `{ticker}` | Năm: `{years}` | Scope: `{scope}`",
                f"4. **Primary candidate**: `{primary_doc}`",
                f"5. **Alternative candidates**: `{', '.join(alt_docs) if alt_docs else 'Không có'}`",
                "",
                "#### 🧩 Evidence Slot Metadata & Calculation Planner",
                "```yaml",
                f"evidence_status: {slot_meta['evidence_status']}",
                f"scope_resolution: {slot_meta['scope_resolution']}",
                f"candidate_documents_requested:{format_yaml_list(slot_meta.get('candidate_documents_requested', []))}",
                f"candidate_documents_found:{format_yaml_list(slot_meta.get('candidate_documents_found', []))}",
                "",
                f"required_evidence_slots:{format_yaml_list(slot_meta.get('required_evidence_slots', []))}",
                f"covered_evidence_slots:{format_yaml_list(slot_meta.get('covered_evidence_slots', []))}",
                f"missing_evidence_slots:{format_yaml_list(slot_meta.get('missing_evidence_slots', []))}",
                "",
                f"calculation_formula: {slot_meta.get('calculation_formula', 'N/A')}",
                f"calculation_inputs:{format_yaml_dict(slot_meta.get('calculation_inputs', {}))}",
                "",
                f"source_raw_value: {slot_meta.get('source_raw_value', val)}",
                f"source_unit: {slot_meta.get('source_unit', unit)}",
                f"target_unit: {slot_meta.get('target_unit', unit)}",
                f"normalized_answer: {slot_meta.get('normalized_answer', 'None')}",
                "```",
                "",
            ]
        )

        if "note" in slot_meta:
            md_lines.extend(
                [
                    f"> 💡 **Ghi chú kiểm duyệt**: {slot_meta['note']}",
                    "",
                ]
            )

        # Retrieve full tables from SQLite corpus
        q_obj = Question(id=int(qid), text=qtext)
        try:
            retrieval = retrieve_tables_from_corpus(
                dataset,
                "data/processed/vifinqa_corpus/corpus.sqlite",
                "data/indexes/vifinqa_bm25/index.sqlite",
                q_obj,
                top_k=3,
            )
            # Find the primary table or top table
            shown_tables = 0
            for cand in retrieval.candidates:
                if shown_tables >= 2:
                    break
                t = retrieval.tables.get(cand.table_id)
                if not t:
                    continue
                shown_tables += 1

                txt_path = find_txt_source_path(t.report_id, t.metadata.get("ticker", ""), t.metadata.get("fiscal_year", ""))
                page_hint = t.source.page_hint if t.source and t.source.page_hint else "N/A"
                lines_range = f"Dòng {t.source.start_line}-{t.source.end_line}" if t.source else "N/A"

                md_lines.extend(
                    [
                        f"#### Candidate Report: `{t.report_id}` (Table ID: `{t.table_id}`)",
                        f"- **7. Tiêu đề bảng và đơn vị**: `{t.title or 'Bảng tài chính'}` | Đơn vị: `{t.unit or unit}`",
                        f"- **8. Các cột đầy đủ**: `{' | '.join(t.column_names)}`",
                        f"- **9. Dòng AI chọn**: `{row_label}`",
                        f"- **10. Giá trị AI chọn**: **`{val}`** (Đơn vị: `{unit}`)",
                        f"- **11. Đường dẫn file TXT nguồn**: `{txt_path}`",
                        f"- **12. Page marker hoặc table ID**: Table ID: `{t.table_id}` | Trang: `{page_hint}` | Vị trí trong TXT: `{lines_range}`",
                        "",
                        "**6. Toàn bộ bảng gốc của candidate**:",
                        "",
                    ]
                )

                try:
                    df = t.dataframe
                    if df is not None and not df.empty:
                        # Convert to custom markdown table
                        table_md = df_to_markdown_table(df)
                        md_lines.append(table_md)
                    else:
                        md_lines.append("*Bảng trống hoặc không có DataFrame*")
                except Exception as table_err:
                    md_lines.append(f"*Không thể hiển thị DataFrame dạng markdown: {table_err}*")

                md_lines.append("")
        except Exception as exc:
            md_lines.append(f"*Lỗi khi truy xuất bảng gốc từ SQLite: {exc}*")
            md_lines.append("")

        md_lines.append("---")
        md_lines.append("")

    with args.output_md.open("w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"Successfully generated full evidence viewer with slot metadata at {args.output_md}")


if __name__ == "__main__":
    main()
