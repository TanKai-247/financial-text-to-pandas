# KẾ HOẠCH CHI TIẾT BƯỚC 4
## Xây dựng Dev Set có Gold Document cho ViFinQA

## 1. Mục tiêu

Bước 4 tạo một bộ đánh giá nội bộ đáng tin cậy để biết hệ thống retrieval có tìm đúng tài liệu hay không, thay vì chỉ sửa code rồi nhìn leaderboard.

Luồng đánh giá:

```text
Câu hỏi
→ hệ thống trả top-k documents
→ so sánh với gold documents
→ tính Recall@K, MRR@5, Top-1 Accuracy
```

Bước này giúp phân biệt:

- Gold document không lọt top-k: lỗi retrieval.
- Gold document có trong top-k nhưng đứng thấp: cần reranker.
- Gold document đã đứng cao nhưng Answer Accuracy thấp: lỗi evidence linking/planner.
- Một thay đổi tăng hay giảm điểm vì nguyên nhân nào.

Bước 4 chưa cần GPU và chưa dùng để fine-tune.

---

## 2. Phạm vi thực hiện

Không làm ngay 120 câu. Triển khai theo ba giai đoạn:

```text
Giai đoạn 1: 40 câu
Giai đoạn 2: 80 câu
Giai đoạn 3: 120 câu
```

Chỉ mở rộng khi:

- Schema annotation đã ổn.
- Validator chạy đúng.
- Evaluator tính được metric.
- 40 câu đầu phát hiện được khác biệt giữa các retrieval run.

Trong 40 câu đầu, mỗi câu chỉ bắt buộc có:

```text
question_id
question
primary_gold_document_id
alternative_gold_document_ids
confidence
evidence_summary
```

Chưa cần gold table, row, cell hoặc calculation plan.

---

## 3. Gold document là gì?

Gold document là tài liệu chứa đủ evidence cần thiết để trả lời câu hỏi.

Một tài liệu chỉ được xem là gold khi đáp ứng các điều kiện liên quan:

- Đúng công ty hoặc mã chứng khoán.
- Đúng năm hoặc kỳ báo cáo.
- Đúng phạm vi hợp nhất/riêng lẻ nếu câu hỏi yêu cầu.
- Đúng loại báo cáo.
- Chứa trực tiếp số liệu hoặc các toán hạng cần thiết.
- Có thể dùng để tái tạo đáp án.

Không chọn document chỉ vì:

- Tên file giống câu hỏi.
- Cùng ticker và năm.
- Có chứa một vài từ khóa.
- Đang được baseline xếp top-1.

### Primary gold

Tài liệu trực tiếp và phù hợp nhất.

### Alternative gold

Tài liệu khác vẫn chứa evidence hợp lệ, ví dụ cùng số liệu xuất hiện trong báo cáo thường niên hoặc thuyết minh.

Ví dụ:

```json
{
  "primary_gold_document_id": "VNM_2023_BCTC_HOP_NHAT",
  "alternative_gold_document_ids": [
    "VNM_2023_BAO_CAO_THUONG_NIEN"
  ]
}
```

Evaluator local có thể tính đúng nếu top-k chứa primary hoặc một alternative, đồng thời báo cáo riêng Primary Recall và Any-valid-gold Recall.

---

## 4. Chọn 40 câu đầu

Không chọn ngẫu nhiên hoàn toàn. Phân bố đề xuất:

| Nhóm | Số câu |
|---|---:|
| Lookup một giá trị | 12 |
| Chênh lệch hoặc tăng trưởng | 8 |
| Ratio, ROA hoặc ROE | 8 |
| Nhiều năm | 5 |
| Nhiều công ty | 3 |
| Tổng hợp, max/min hoặc ranking | 4 |
| **Tổng** | **40** |

Trong 40 câu nên có cả:

```text
10 câu baseline đang đúng
15 câu baseline có plan nhưng answer sai
10 câu document retrieval không rõ ràng
5 câu top-1 và top-2 có score sát nhau
```

### Quy trình sampling

1. Freeze baseline `A1+A2+A3`.
2. Chạy toàn bộ 1.012 câu.
3. Xuất operation, planned, answer và top-10 documents.
4. Nhóm câu theo operation và trạng thái lỗi.
5. Chọn đủ 40 câu theo phân bố.
6. Khóa danh sách ID trước khi annotation.

Không thay câu khó bằng câu dễ chỉ vì khó tìm gold.

---

## 5. Cấu trúc thư mục

```text
data/
└── dev/
    ├── dev_40_ids.txt
    ├── dev_40_questions.jsonl
    ├── dev_40_annotations.jsonl
    ├── dev_40_reviewed.jsonl
    └── annotation_issues.jsonl

artifacts/
└── dev_retrieval/
    ├── baseline_results.jsonl
    ├── dense_results.jsonl
    ├── hybrid_results.jsonl
    └── reranked_results.jsonl

scripts/
├── select_dev_questions.py
├── prepare_annotation_candidates.py
├── validate_dev_annotations.py
├── evaluate_doc_retrieval.py
└── compare_retrieval_runs.py
```

---

## 6. Schema câu hỏi dev

File:

```text
data/dev/dev_40_questions.jsonl
```

Mỗi dòng:

```json
{
  "question_id": 123,
  "question": "Tỷ lệ nợ phải trả trên vốn chủ sở hữu năm 2023 là bao nhiêu?",
  "predicted_operation": "ratio",
  "ticker_hint": "ABC",
  "year_hints": [2023],
  "scope_hint": "consolidated",
  "baseline_planned": true,
  "baseline_answer": 2.5,
  "baseline_top_documents": [
    {
      "doc_id": "ABC_2023_DOC_01",
      "rank": 1,
      "score": 0.823
    },
    {
      "doc_id": "ABC_2023_DOC_02",
      "rank": 2,
      "score": 0.791
    }
  ]
}
```

Các trường `ticker_hint`, `year_hints`, `scope_hint` chỉ là gợi ý của parser, không phải gold.

---

## 7. Schema annotation

File:

```text
data/dev/dev_40_annotations.jsonl
```

Mỗi dòng:

```json
{
  "question_id": 123,
  "question": "Tỷ lệ nợ phải trả trên vốn chủ sở hữu năm 2023 là bao nhiêu?",
  "primary_gold_document_id": "ABC_2023_BCTC_HOP_NHAT",
  "alternative_gold_document_ids": [],
  "gold_metadata": {
    "ticker": "ABC",
    "year": 2023,
    "scope": "consolidated",
    "report_type": "financial_statement"
  },
  "evidence_summary": "Tài liệu chứa bảng cân đối kế toán với dòng Nợ phải trả và Vốn chủ sở hữu tại 31/12/2023.",
  "matched_terms": [
    "nợ phải trả",
    "vốn chủ sở hữu",
    "2023"
  ],
  "requires_multiple_documents": false,
  "confidence": "high",
  "annotator": "tyler",
  "review_status": "pending",
  "notes": ""
}
```

---

## 8. Mức confidence

### High

- Đã nhìn thấy trực tiếp evidence.
- Đúng công ty, kỳ và scope.
- Document có đủ dữ liệu cần thiết.
- Không có mâu thuẫn đáng kể.

### Medium

- Document gần như đúng.
- Nhưng chưa xác minh đủ mọi toán hạng.
- Hoặc có nhiều tài liệu rất giống nhau.

### Low

- Chỉ suy đoán từ metadata.
- Không thấy evidence trực tiếp.
- Câu hỏi hoặc document quá mơ hồ.

Trong vòng đánh giá đầu, chỉ dùng các câu `confidence=high` cho metric chính. Medium và low được giữ để review.

---

## 9. Quy trình annotation từng câu

### Bước 1: đọc câu hỏi

Xác định thủ công:

```text
ticker/công ty
năm hoặc kỳ
scope
chỉ tiêu
loại phép tính
số evidence cần thiết
```

### Bước 2: xem top-10 baseline

Mỗi candidate nên hiển thị:

```text
rank
doc_id
ticker
year
scope
report_type
score
best matching snippet
```

### Bước 3: lọc theo metadata

Ưu tiên đúng ticker, năm, scope và report type. Không hard-reject nếu metadata parser chưa chắc chắn.

### Bước 4: tìm từ khóa trong TXT

Ví dụ với LNST cổ đông công ty mẹ:

```text
lợi nhuận sau thuế
lnst
cổ đông công ty mẹ
cđ công ty mẹ
kết quả hoạt động kinh doanh
```

Không cần đọc toàn bộ báo cáo.

### Bước 5: xác minh evidence

Kiểm tra:

- Evidence có thật sự nằm trong document?
- Có đúng năm/kỳ?
- Có đúng hợp nhất/riêng lẻ?
- Có đủ mọi toán hạng?
- Có thể tái tạo answer không?

### Bước 6: ghi annotation

Điền primary, alternatives, evidence summary, confidence và notes.

### Bước 7: review độc lập

Review lại mà không mặc định top-1 cũ là đúng. Nếu còn nghi ngờ, hạ confidence hoặc đưa vào `annotation_issues.jsonl`.

---

## 10. Checklist cho từng câu

```text
[ ] Đúng ticker/công ty
[ ] Đúng năm hoặc kỳ
[ ] Đã kiểm tra scope
[ ] Đúng report type
[ ] Đã thấy evidence trực tiếp
[ ] Document đủ operand để trả lời
[ ] Đã phân biệt primary và alternative
[ ] Có evidence summary
[ ] Có confidence
[ ] Đã review
```

---

## 11. Trường hợp cần nhiều document

Một số câu như ROA, ROE hoặc ratio có thể cần dữ liệu từ nhiều báo cáo.

Schema mở rộng:

```json
{
  "question_id": 321,
  "primary_gold_document_id": "ABC_2023_INCOME_STATEMENT",
  "alternative_gold_document_ids": [],
  "requires_multiple_documents": true,
  "gold_document_groups": [
    {
      "group_id": "complete_evidence_set_1",
      "document_ids": [
        "ABC_2023_INCOME_STATEMENT",
        "ABC_2023_BALANCE_SHEET"
      ]
    }
  ]
}
```

Nên tính hai loại metric:

```text
Any Gold Recall@K:
top-k chứa ít nhất một document hợp lệ

Complete Gold Set Recall@K:
top-k chứa đủ toàn bộ document cần thiết
```

---

## 12. Các lỗi annotation thường gặp

### Lấy top-1 làm gold

Sai:

```text
baseline top-1 → gold
```

Đúng:

```text
baseline top-10 → xác minh evidence → chọn gold
```

### Chỉ kiểm tra ticker và năm

Vẫn có thể sai:

```text
hợp nhất/riêng lẻ
quý/năm
năm hiện tại/năm so sánh
BCTC/báo cáo thường niên
```

### Document có từ khóa nhưng không có giá trị

Có nhắc metric chưa đủ. Phải thấy evidence có thể dùng để trả lời.

### Document chỉ chứa một operand

Nếu câu cần hai operand mà tài liệu chỉ chứa một, không được ghi là complete gold document.

### Nhầm cột kỳ

Báo cáo năm 2023 có thể chứa cả `31/12/2023` và `01/01/2023`. Cần ghi chú rõ evidence dùng cột nào.

---

## 13. Validator annotation

File:

```text
scripts/validate_dev_annotations.py
```

Validator cần kiểm tra:

- Không trùng question ID.
- Gold document tồn tại.
- Confidence thuộc `high`, `medium`, `low`.
- Primary không lặp trong alternatives.
- High confidence phải có evidence summary.
- Câu multi-document phải có `gold_document_groups`.
- Question IDs và annotation IDs khớp nhau.

Code skeleton:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ALLOWED_CONFIDENCE = {"high", "medium", "low"}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON at {path}:{line_number}"
                ) from exc

    return rows


def validate_annotations(
    annotations: list[dict[str, Any]],
    valid_document_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    seen_ids: set[int | str] = set()

    for annotation in annotations:
        question_id = annotation.get("question_id")

        if question_id in seen_ids:
            errors.append(f"Duplicate question_id: {question_id}")
        seen_ids.add(question_id)

        confidence = annotation.get("confidence")
        if confidence not in ALLOWED_CONFIDENCE:
            errors.append(
                f"{question_id}: invalid confidence={confidence}"
            )

        primary = annotation.get("primary_gold_document_id")
        if not primary:
            errors.append(f"{question_id}: missing primary gold")
        elif primary not in valid_document_ids:
            errors.append(
                f"{question_id}: unknown document {primary}"
            )

        alternatives = annotation.get(
            "alternative_gold_document_ids", []
        )

        if primary in alternatives:
            errors.append(
                f"{question_id}: primary duplicated in alternatives"
            )

        for document_id in alternatives:
            if document_id not in valid_document_ids:
                errors.append(
                    f"{question_id}: unknown alternative {document_id}"
                )

        if (
            confidence == "high"
            and not str(
                annotation.get("evidence_summary", "")
            ).strip()
        ):
            errors.append(
                f"{question_id}: high confidence requires evidence"
            )

    return errors
```

---

## 14. Evaluator retrieval

Mỗi prediction:

```json
{
  "question_id": 123,
  "retrieved_document_ids": [
    "DOC_A",
    "DOC_B",
    "DOC_C"
  ]
}
```

### Recall@K

```python
def recall_at_k(
    gold_documents: set[str],
    predicted_documents: list[str],
    k: int,
) -> float:
    return float(
        bool(gold_documents & set(predicted_documents[:k]))
    )
```

### Reciprocal Rank và MRR@5

```python
def reciprocal_rank_at_k(
    gold_documents: set[str],
    predicted_documents: list[str],
    k: int = 5,
) -> float:
    for rank, document_id in enumerate(
        predicted_documents[:k],
        start=1,
    ):
        if document_id in gold_documents:
            return 1.0 / rank

    return 0.0
```

### Top-1 Accuracy

```python
def top1_accuracy(
    gold_documents: set[str],
    predicted_documents: list[str],
) -> float:
    if not predicted_documents:
        return 0.0

    return float(predicted_documents[0] in gold_documents)
```

### Báo cáo cần xuất

```text
Number of questions
Number of high-confidence questions
Top-1 Accuracy
Recall@1
Recall@5
Recall@10
MRR@5
MRR@10
Primary Gold Recall@5
Any Gold Recall@5
Complete Gold Set Recall@10
```

Ngoài metric tổng, chia theo operation.

---

## 15. So sánh retrieval runs

Các run cần so sánh sau này:

```text
R0: Metadata + BM25 hiện tại
R1: Dense pretrained
R2: Metadata + BM25 + Dense + RRF
R3: R2 + pretrained reranker
```

Bảng so sánh:

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| Top-1 Accuracy | | | | |
| Recall@5 | | | | |
| Recall@10 | | | | |
| MRR@5 | | | | |

Ngoài ra phải xuất:

```text
Câu được cải thiện
Câu bị regression
Câu mọi run đều sai
Câu chỉ BM25 tìm được
Câu chỉ dense tìm được
Câu reranker đẩy gold xuống
```

---

## 16. Error taxonomy

Mỗi câu retrieval sai nên được gán một loại:

```text
DOC_METADATA_MISMATCH
TICKER_PARSE_ERROR
YEAR_PARSE_ERROR
SCOPE_PARSE_ERROR
REPORT_TYPE_MISMATCH
LEXICAL_MISMATCH
SEMANTIC_MISMATCH
GOLD_NOT_IN_TOP_K
GOLD_IN_TOP_K_LOW_RANK
MULTI_DOCUMENT_REQUIRED
AMBIGUOUS_QUESTION
ANNOTATION_UNCERTAIN
```

Cách dùng:

```text
Gold không vào top-10
→ dense retrieval hoặc sửa metadata

Gold vào top-10 nhưng rank thấp
→ reranker

Ticker/năm parse sai
→ query understanding

Câu cần nhiều document
→ coverage-aware retrieval
```

---

## 17. Tiêu chí hoàn thành dev_40

```text
[ ] Đúng 40 question IDs đã khóa
[ ] 40 câu có annotation
[ ] Ít nhất 30 câu confidence=high
[ ] Không có gold document ID không tồn tại
[ ] Tất cả high-confidence có evidence summary
[ ] Tất cả annotation đã review
[ ] Validator chạy không lỗi
[ ] Evaluator chạy từ đầu đến cuối
[ ] Baseline A1+A2+A3 có metric local
[ ] Có error taxonomy cho các câu sai
```

---

## 18. Gate mở rộng lên 80 và 120 câu

Mở rộng 40 → 80 khi:

- Schema không còn thay đổi lớn.
- Quy trình review đã ổn.
- Baseline local có metric hợp lý.
- Dev set phát hiện được ít nhất một regression hoặc improvement thực tế.

Mở rộng 80 → 120 khi:

- Bắt đầu chọn model hoặc tune threshold.
- Cần tách `80 development + 40 holdout`.

### Development set

Dùng để chỉnh:

```text
RRF
top-k
chunk size
model
reranker threshold
metadata score
```

### Holdout set

Không dùng để chỉnh rule hàng ngày. Chỉ dùng kiểm tra generalization.

---

## 19. Kế hoạch thực hiện cụ thể

### Pha 1 — Chuẩn bị

```text
1. Freeze A1+A2+A3
2. Chạy 1.012 câu
3. Xuất top-10 document candidates
4. Xuất operation, planned và margin
5. Chọn 40 question IDs
```

### Pha 2 — Annotation

```text
6. Annotation thử 5 câu
7. Kiểm tra và khóa schema
8. Annotation 35 câu còn lại
9. Review lần hai
10. Gán confidence
```

### Pha 3 — Evaluator

```text
11. Validate document IDs
12. Tính Top-1 Accuracy
13. Tính Recall@5 và Recall@10
14. Tính MRR@5
15. Xuất error cases
```

### Pha 4 — Kiểm chứng dev set

```text
16. Chạy A1+A2+A3
17. Chạy A1+A2+A3+A4
18. Kiểm tra dev set có phản ánh regression không
19. Sửa annotation nếu evidence chứng minh bị sai
20. Khóa dev_40 phiên bản 1
```

---

## 20. Deliverables

```text
data/dev/dev_40_ids.txt
data/dev/dev_40_questions.jsonl
data/dev/dev_40_annotations.jsonl
data/dev/dev_40_reviewed.jsonl
scripts/validate_dev_annotations.py
scripts/evaluate_doc_retrieval.py
scripts/compare_retrieval_runs.py
artifacts/dev_retrieval/baseline_results.jsonl
artifacts/dev_retrieval/baseline_report.json
```

Ví dụ `baseline_report.json`:

```json
{
  "run_name": "a1_a2_a3_baseline",
  "num_questions": 40,
  "num_high_confidence": 34,
  "top1_accuracy": 0.47,
  "recall_at_5": 0.61,
  "recall_at_10": 0.68,
  "mrr_at_5": 0.53
}
```

Các số trên chỉ minh họa định dạng.

---

## 21. Quyết định sau bước 4

### Recall@10 thấp

Ưu tiên:

```text
dense retrieval
hybrid BM25 + dense
metadata recovery
```

### Recall@10 cao nhưng MRR@5 thấp

Ưu tiên:

```text
reranker
rank fusion
candidate scoring
```

### DOC retrieval tốt nhưng Answer Accuracy thấp

Ưu tiên:

```text
Evidence Slot Planner
schema linking
calculation planner
```

### Dev tốt nhưng leaderboard không tăng

Kiểm tra:

```text
dev set bias
official metric contract
document ID mapping
submission format
distribution mismatch
```

---

## 22. Checklist bắt đầu ngay

```text
[ ] Freeze baseline A1+A2+A3
[ ] Xuất top-10 documents cho 1.012 câu
[ ] Chọn 40 câu theo phân bố
[ ] Tạo dev_40_questions.jsonl
[ ] Annotation thử 5 câu
[ ] Khóa schema annotation
[ ] Annotation đủ 40 câu
[ ] Review lần hai
[ ] Chạy validator
[ ] Chạy evaluator baseline
[ ] Gán error taxonomy
[ ] Khóa dev_40 v1
```

---

## Kết luận

Bước 4 là quy trình:

```text
baseline đề xuất candidate
→ con người xác minh evidence
→ lưu gold document
→ evaluator đo retrieval
```

Chỉ làm 40 câu trước để:

- Kiểm tra quy trình annotation.
- Có thước đo local.
- So sánh BM25, dense và reranker.
- Phát hiện regression mà leaderboard không giải thích được.
- Tránh tốn công gán 120 câu trước khi schema ổn định.

Sau khi `dev_40` được khóa và baseline local đã có metric, mới chuyển sang bước 5 dùng GPU cho dense retriever và reranker pretrained.
