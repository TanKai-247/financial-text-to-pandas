# NHẬN XÉT VÀ ĐỀ XUẤT CHỈNH SỬA
## 5 nhãn thử nghiệm Gold Document cho Dev Set ViFinQA

---

## 1. Kết luận chung

Cấu trúc annotation hiện tại đi đúng hướng, nhưng **quy tắc xác định Alternative Gold Document chưa đủ chặt để tiếp tục gán nhãn 35 câu còn lại**.

Những điểm đang làm tốt:

- Có phân biệt `primary_gold_document_id` và `alternative_gold_document_ids`.
- Có `gold_metadata`, `evidence_summary`, `matched_terms`, `confidence` và `review_status`.
- Dùng 5 câu làm pilot trước khi mở rộng lên 40 câu.
- Baseline chỉ dùng để đề xuất candidate, không nên quyết định gold.

Điểm cần sửa quan trọng nhất:

> Báo cáo năm Y+1 không được mặc nhiên coi là Alternative Gold chỉ vì có cột đầu kỳ hoặc cột so sánh năm Y.

Một báo cáo Y+1 chỉ được coi là Alternative Gold khi đã trực tiếp xác minh rằng nó chứa:

```text
đúng chỉ tiêu
đúng giá trị
đúng scope
đúng kỳ
đúng đơn vị
```

---

## 2. Vì sao quy tắc “Y+1 là Alternative” chưa an toàn?

### 2.1. Chỉ tiêu thời điểm

Với số dư tại cuối năm Y:

```text
Số dư cuối năm Y ≈ Số dư đầu năm Y+1
```

quan hệ này chỉ đáng tin khi:

- Không có điều chỉnh hồi tố.
- Không có phân loại lại số liệu.
- Không thay đổi phạm vi hợp nhất.
- Cùng loại báo cáo.
- Cùng đơn vị.
- Cùng định nghĩa chỉ tiêu.
- Báo cáo Y+1 thực sự còn trình bày đúng dòng cần tìm.

### 2.2. Chỉ tiêu theo kỳ

Với các chỉ tiêu như doanh thu, chi phí lãi vay, lợi nhuận hoặc dòng tiền, báo cáo Y+1 có thể có cột so sánh năm Y nhưng không phải thuyết minh nào cũng giữ nguyên mức chi tiết.

Ví dụ báo cáo năm 2023 có thể:

- Chỉ trình bày tổng chi phí tài chính năm 2022.
- Không còn tách riêng dòng chi phí lãi vay.
- Đổi tên chỉ tiêu.
- Gộp nhiều khoản vào một dòng.
- Phân loại lại số liệu so sánh.

Do đó:

```text
Y+1 có cột so sánh ≠ Y+1 tự động là Alternative Gold
```

Quy tắc đúng:

```text
Y+1 đã được xác minh có đúng evidence → Alternative Gold
Y+1 chỉ có khả năng chứa dữ liệu → Candidate cần review
```

---

## 3. Vấn đề với `confidence="high"`

Các annotation hiện tại có `evidence_summary`, nhưng chưa ghi rõ:

```text
page
section
table title
row label
column label
raw value
unit
```

Một annotation high-confidence nên có thêm:

```json
{
  "evidence_locator": {
    "page": 12,
    "section": "Bảng cân đối kế toán",
    "table_title": "Bảng cân đối kế toán",
    "row_label": "Tiền và các khoản tương đương tiền",
    "column_label": "31/12/2016"
  },
  "verified_raw_value": "4.512.300",
  "verified_unit": "triệu đồng"
}
```

Chỉ nên dùng `confidence="high"` khi người review đã nhìn thấy trực tiếp evidence.

Nếu mới xác định từ tên file, metadata, baseline top-1/top-2 hoặc quy tắc Y+1 thì nên dùng:

```text
confidence = medium
review_status = pending_human_review
```

---

## 4. Vấn đề với `review_status="reviewed"`

Nếu cùng một agent vừa tạo annotation vừa đánh dấu reviewed thì chưa phải review độc lập.

Nên dùng:

```json
{
  "annotator": "antigravity",
  "review_status": "pending_human_review",
  "reviewed_by": null,
  "reviewed_at": null
}
```

Sau khi người dùng trực tiếp kiểm tra:

```json
{
  "review_status": "approved",
  "reviewed_by": "tyler",
  "reviewed_at": "2026-08-04"
}
```

Các trạng thái nên hỗ trợ:

```text
draft
pending_human_review
approved
rejected
needs_revision
```

---

# 5. Đánh giá từng nhãn thử nghiệm

## QID 13 — SAB năm 2016

### Annotation hiện tại

```text
Primary: SAB_financial_statements_2016_separate
Alternative: SAB_financial_statements_2017_separate
```

### Nhận xét

Primary hợp lý vì câu hỏi ghi rõ “công ty mẹ”, nên báo cáo riêng lẻ là scope phù hợp.

Báo cáo riêng lẻ năm 2017 có thể là Alternative nếu trực tiếp có:

```text
row: Tiền và các khoản tương đương tiền
column: 01/01/2017 hoặc 31/12/2016
```

và giá trị khớp với báo cáo 2016.

### Đề xuất

```text
Primary: hợp lý
Alternative: hợp lý có điều kiện
Confidence hiện tại: medium
```

Chỉ nâng lên `high` sau khi kiểm tra exact row, column, value và unit.

---

## QID 55 — FTS năm 2020

### Annotation hiện tại

```text
Primary: FTS_financial_statements_2020
Alternative: FTS_financial_statements_2021
Scope: unknown
```

### Nhận xét

Primary có khả năng đúng, nhưng `scope=unknown` không phù hợp với `confidence=high`.

Cần kiểm tra:

- Document năm 2020 là riêng lẻ hay hợp nhất.
- FTS trong corpus chỉ có một scope hay nhiều scope.
- Vốn cổ phần có cùng giá trị ở các scope hay không.
- Báo cáo 2021 có đúng dòng vốn cổ phần và đúng cột đầu kỳ không.

### Đề xuất

```text
Primary: có khả năng đúng
Alternative: cần xác minh
Confidence: medium
```

Cần xác định scope trước khi approve.

---

## QID 60 — VSF năm 2022

### Annotation hiện tại

```text
Primary: VSF_financial_statements_2022_separate
Alternative: VSF_financial_statements_2023_separate
```

### Nhận xét

Primary hợp lý vì câu hỏi chỉ rõ “công ty mẹ”. Báo cáo riêng lẻ năm 2022 là lựa chọn đúng về scope.

Alternative năm 2023 có rủi ro cao hơn các câu số dư bảng cân đối kế toán vì “lãi vay” là chỉ tiêu theo kỳ, thường nằm trong thuyết minh chi phí tài chính.

Báo cáo 2023 có thể:

- Có đúng dòng lãi vay năm 2022.
- Chỉ có tổng chi phí tài chính.
- Đổi cách trình bày.
- Gộp chỉ tiêu.

### Đề xuất

```text
Primary: hợp lý
Alternative: chỉ chấp nhận khi thấy đúng dòng lãi vay năm 2022
Confidence: medium
```

Không nên công nhận Alternative chỉ vì “báo cáo 2023 có cột so sánh”.

---

## QID 74 — KLB ngày 31/12/2017

### Annotation hiện tại

```text
Primary: KLB_financial_statements_2017_separate
Alternative: KLB_financial_statements_2018_separate
```

### Nhận xét

Primary hợp lý vì:

- Câu hỏi ghi rõ công ty mẹ.
- Câu hỏi ghi rõ ngày 31/12/2017.
- Chỉ tiêu thuộc thuyết minh khoản đầu tư.

Alternative năm 2018 chỉ hợp lệ nếu trực tiếp còn trình bày riêng dòng `CTCP Sài Gòn - Rạch Giá` và có đúng giá trị đầu kỳ tương ứng 31/12/2017.

Báo cáo sau có thể gộp khoản đầu tư, đổi tên doanh nghiệp, thoái vốn hoặc thay đổi cách trình bày.

### Đề xuất

```text
Primary: hợp lý
Alternative: cần xác minh đúng dòng công ty
Confidence: medium
```

---

## QID 119 — NVL cuối năm 2021

### Annotation hiện tại

```text
Primary: NVL_financial_statements_2021_separate
Alternatives:
- NVL_financial_statements_2022_consolidated
- NVL_financial_statements_2022_separate
Scope: unknown
```

### Nhận xét

Đây là nhãn yếu nhất trong 5 câu.

Câu hỏi không ghi “công ty mẹ”, nhưng Primary lại mặc định là báo cáo riêng lẻ. Alternatives còn gồm cả separate và consolidated.

Rủi ro:

- Số dư trái phiếu riêng lẻ và hợp nhất có thể khác nhau.
- Counterparty có thể thuộc giao dịch của một pháp nhân cụ thể.
- Báo cáo hợp nhất có thể không giữ chi tiết counterparty.
- Báo cáo 2022 có thể phân loại lại số đầu kỳ.
- Scope chưa rõ nhưng confidence lại là high.

### Đề xuất

```text
Primary: chưa đủ căn cứ
Alternative 2022 separate: cần xác minh
Alternative 2022 consolidated: rủi ro cao
Confidence: low hoặc medium
Review status: pending_human_review
```

Cần kiểm tra:

1. Báo cáo 2021 riêng lẻ có đúng dòng counterparty không?
2. Báo cáo 2021 hợp nhất có đúng dòng counterparty không?
3. Giá trị riêng lẻ và hợp nhất có giống nhau không?
4. Báo cáo 2022 có đúng số đầu kỳ không?
5. Báo cáo 2022 có giữ đúng tên counterparty không?

---

# 6. Bảng tổng hợp đánh giá

| QID | Primary | Alternative | Confidence đề xuất |
|---|---|---|---|
| 13 | Hợp lý | Hợp lý có điều kiện | Medium → High sau xác minh |
| 55 | Có khả năng đúng | Cần xác minh | Medium |
| 60 | Hợp lý | Không được mặc định | Medium |
| 74 | Hợp lý | Cần thấy đúng dòng công ty | Medium |
| 119 | Chưa đủ căn cứ | Rủi ro cao, nhất là consolidated | Low/Medium |

Kết luận:

```text
Chưa có câu nào nên tự động giữ
confidence=high + review_status=reviewed
chỉ dựa trên metadata và baseline.
```

---

# 7. Schema đề xuất mới

```json
{
  "question_id": 13,
  "primary_gold_document_id": "SAB_financial_statements_2016_separate",
  "alternative_gold_documents": [
    {
      "document_id": "SAB_financial_statements_2017_separate",
      "reason": "next_year_opening_balance",
      "evidence_verified": true,
      "evidence_locator": {
        "page": 8,
        "section": "Bảng cân đối kế toán",
        "table_title": "Bảng cân đối kế toán",
        "row_label": "Tiền và các khoản tương đương tiền",
        "column_label": "01/01/2017"
      },
      "verified_raw_value": "...",
      "verified_unit": "triệu đồng"
    }
  ],
  "primary_evidence_locator": {
    "page": 8,
    "section": "Bảng cân đối kế toán",
    "table_title": "Bảng cân đối kế toán",
    "row_label": "Tiền và các khoản tương đương tiền",
    "column_label": "31/12/2016"
  },
  "verified_raw_value": "...",
  "verified_unit": "triệu đồng",
  "confidence": "high",
  "annotator": "antigravity",
  "review_status": "approved",
  "reviewed_by": "tyler",
  "reviewed_at": "2026-08-04"
}
```

---

# 8. Lý do của Alternative Gold

Mỗi Alternative Gold nên có lý do rõ ràng:

```text
same_year_duplicate
next_year_opening_balance
next_year_comparative_period
annual_report_duplicate
restated_comparative
same_value_different_report
```

Không dùng lý do chung chung như:

```text
Báo cáo năm sau thường có số năm trước
```

---

# 9. Tách Strict Gold và Permissive Gold

Để tránh local metric bị “ảo”, nên đánh giá hai tập gold.

## Strict Gold

Chỉ dùng Primary Gold chính xác nhất:

```text
Strict Recall@5
Strict MRR@5
Strict Top-1 Accuracy
```

## Permissive Gold

Dùng Primary và tất cả Alternative đã được xác minh:

```text
Permissive Recall@5
Permissive MRR@5
Permissive Top-1 Accuracy
```

Nếu chỉ dùng permissive gold, retriever trả báo cáo Y+1 thay vì đúng báo cáo Y vẫn có thể được tính đúng, khiến kết quả local cao hơn chất lượng thực tế.

---

# 10. Quy trình review đề xuất

## Bước 1

Agent tạo candidate annotation:

```text
review_status = draft
confidence = medium
```

## Bước 2

Hiển thị:

```text
question
primary candidate
alternative candidates
best snippet
metadata
page/table/row/column
raw value
unit
```

## Bước 3

Human reviewer xác nhận:

```text
Primary đúng?
Alternative nào thật sự chứa evidence?
Scope đúng?
Value đúng?
Unit đúng?
```

## Bước 4

Chỉ khi đã xác minh:

```text
review_status = approved
confidence = high
```

Nếu chưa đủ:

```text
review_status = needs_revision
confidence = medium hoặc low
```

---

# 11. Tiêu chí khóa một annotation

```text
[ ] Đúng ticker/công ty
[ ] Đúng năm/kỳ
[ ] Đúng scope
[ ] Đúng report type
[ ] Có page hoặc vị trí evidence
[ ] Có exact row label
[ ] Có exact column label
[ ] Có raw value
[ ] Có unit
[ ] Alternative đã xác minh riêng
[ ] Có human reviewer
[ ] Review status = approved
```

---

# 12. Quyết định với 5 câu hiện tại

Không nên tiếp tục ngay 35 câu theo schema và quy tắc cũ.

Nên thực hiện:

```text
1. Đưa cả 5 annotation về pending_human_review
2. Bỏ quy tắc Y+1 mặc nhiên là Alternative
3. Thêm evidence_locator
4. Thêm verified_raw_value
5. Thêm verified_unit
6. Xác định scope cho Q55 và Q119
7. Review kỹ Q119
8. Tách Strict Gold và Permissive Gold
9. Khóa lại 5 câu pilot
10. Sau đó mới gán tiếp 35 câu
```

---

# 13. Kết luận cuối

Cấu trúc hiện tại là nền tảng tốt, nhưng cần phân biệt:

```text
đúng schema ≠ đúng gold
```

Primary Gold phải được xác nhận từ evidence thực tế.

Alternative Gold cũng phải được xác minh từng document, không được suy ra tự động từ quy tắc:

```text
năm Y+1 thường có số năm Y
```

Quy trình đúng:

```text
baseline đề xuất candidate
→ agent tạo draft annotation
→ con người kiểm tra evidence
→ khóa Primary/Alternative
→ đánh giá strict và permissive
```

Sau khi 5 câu pilot được review và khóa theo quy trình mới, có thể tiếp tục gán nhãn 35 câu còn lại trong Dev Set 40 câu.
