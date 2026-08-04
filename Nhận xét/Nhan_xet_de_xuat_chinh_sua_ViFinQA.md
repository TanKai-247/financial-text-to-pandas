# Nhận xét chi tiết về các đề xuất chỉnh sửa ViFinQA

## Kết luận tổng thể

Sau khi đọc kỹ toàn bộ báo cáo, nhận xét chính là:

> **Chẩn đoán lỗi `%` trong schema linker là hợp lý và rất đáng sửa ngay, nhưng báo cáo đang đánh giá quá cao tác động của một lỗi đơn lẻ và bỏ sót vài rủi ro có thể còn lớn hơn.**

Ba đề xuất hiện tại:

- Đề xuất 1: **đúng và nên làm**, nhưng chỉ là bản vá tạm thời.
- Đề xuất 2: **cần thiết**, nhưng không nên ép điểm similarity vượt một ngưỡng cố định.
- Đề xuất 3: **đúng mục tiêu**, nhưng cách phạt cứng `-0.25` có thể khiến hệ thống bỏ mất cột đúng.

Đánh giá kế hoạch hiện tại: khoảng **7.5/10**. Sau các điều chỉnh dưới đây, có thể nâng thành một kế hoạch khoảng **9/10**.

---

# 1. Chẩn đoán lỗi `%` có hợp lý không?

Đoạn code:

```python
raw_is_percentage = "%" in str(raw_value)

if intent.output_unit == "%":
    score += 0.18 if raw_is_percentage else -0.18
```

thực sự có vấn đề đối với các phép tính như:

- `GROWTH_RATE`
- `ROE`
- `ROA`
- `PROFIT_MARGIN`
- Một số `RATIO`
- `DEBT_TO_EQUITY`

Bởi vì **đơn vị đầu ra** là `%`, nhưng các **đầu vào** thường là số tiền.

Ví dụ:

```text
ROE đầu ra: %
Đầu vào:
- Lợi nhuận sau thuế: VND
- Vốn chủ sở hữu: VND
```

Do đó, dùng:

```text
intent.output_unit
```

để đánh giá kiểu dữ liệu của từng ô đầu vào là sai về mặt thiết kế.

Tuy nhiên, chưa thể kết luận lỗi này gây ra toàn bộ hoặc gần như toàn bộ phần điểm còn thiếu. Báo cáo chưa cung cấp:

- Số câu thật sự bị đổi top-1 candidate do luật `±0.18`.
- Tỷ lệ top-1 đúng trước và sau khi bỏ luật.
- Số câu operation tỷ lệ trong toàn bộ 1.012 câu.
- Ablation trên một tập có nhãn.
- Trace so sánh candidate được chọn.

Vì vậy, nhận định:

> Lỗi này có thể ảnh hưởng lớn.

là hợp lý.

Nhưng nhận định:

> Lỗi này giải phóng hơn 30% câu hỏi hoặc giải thích gần như toàn bộ điểm thấp.

chưa được chứng minh.

---

# 2. Nhận xét Đề xuất 1: chỉ áp dụng thưởng/phạt `%` cho `LOOKUP`

Đề xuất:

```python
raw_is_percentage = "%" in str(raw_value)

if (
    intent.output_unit == "%"
    and intent.operation == OperationType.LOOKUP
):
    score += 0.18 if raw_is_percentage else -0.18
```

## Điểm đúng

Đây là một **quick fix hợp lý**:

- Lookup hỏi trực tiếp tỷ lệ thường nên ưu tiên ô tỷ lệ.
- ROE, ROA và growth không còn trừng phạt ô tiền tệ.
- Thay đổi nhỏ, dễ rollback.
- Có thể chạy ablation ngay.
- Ít ảnh hưởng đến compiler và planner.

Nên triển khai bản vá này trước để kiểm nghiệm.

## Điểm chưa đúng hoàn toàn

`OperationType.LOOKUP` không phải tiêu chí đủ tốt để quyết định một ô có nên là phần trăm.

Ví dụ lookup có thể hỏi:

> Biên lợi nhuận gộp năm 2023 là bao nhiêu phần trăm?

Khi đó ô `%` là phù hợp.

Nhưng dữ liệu có thể là số `15.4`, còn ký hiệu `%` nằm ở tiêu đề bảng chứ không nằm trong `raw_value`.

Ngược lại, một phép `DIFFERENCE` có thể dùng hai đầu vào phần trăm:

> Chênh lệch biên lợi nhuận năm 2023 và 2022 là bao nhiêu điểm phần trăm?

Hai đầu vào đều là percentage, dù operation không phải lookup đơn thuần.

## Thiết kế đúng hơn

Không dùng:

```text
intent.output_unit
```

để đánh giá input.

Mỗi evidence slot nên khai báo **kiểu giá trị đầu vào mong đợi**:

```python
@dataclass
class EvidenceRequirement:
    metric: str
    role: str

    expected_value_type: str
    # money, percentage, ratio, count, shares, date

    expected_unit_family: str | None
    # currency, percent, dimensionless, quantity
```

Ví dụ growth:

```python
EvidenceRequirement(
    metric="revenue",
    role="current_value",
    expected_value_type="money",
    expected_unit_family="currency",
)
```

Ví dụ lookup tỷ lệ:

```python
EvidenceRequirement(
    metric="gross_margin",
    role="answer_value",
    expected_value_type="percentage",
    expected_unit_family="percent",
)
```

Schema linker chấm theo:

```python
score += value_type_compatibility(
    expected=slot.expected_value_type,
    actual=candidate.value_type,
)
```

### Kết luận đề xuất 1

- **Nên áp dụng bản vá ngay**.
- Nhưng cần ghi rõ đây là `hotfix`, không phải kiến trúc cuối.
- Kiến trúc cuối phải là **slot-level expected input type**, không phải operation-level heuristic.

---

# 3. `raw_is_percentage = "%" in raw_value` chưa đủ tốt

Ngay cả sau khi giới hạn cho lookup, cách nhận diện tỷ lệ vẫn yếu:

```python
raw_is_percentage = "%" in str(raw_value)
```

Nó sẽ bỏ sót:

```text
raw_value = "15.4"
table_unit = "%"
```

hoặc:

```text
Tiêu đề cột: Tỷ lệ (%)
Ô: 15,4
```

Nó cũng có thể nhận nhầm khi ký hiệu `%` xuất hiện trong ngữ cảnh không phải đơn vị của ô.

## Nên xác định unit từ nhiều nguồn

```text
1. Ký hiệu trong raw_value
2. Unit của cột
3. Unit của dòng
4. Unit của bảng
5. Context trước bảng
6. Tiêu đề bảng
7. Metric ontology
```

Ví dụ:

```python
@dataclass
class CellUnitEvidence:
    value_unit: str | None
    row_unit: str | None
    column_unit: str | None
    table_unit: str | None
    context_unit: str | None
    inferred_unit: str | None
    confidence: float
```

Không nên chỉ dùng một phép kiểm tra chuỗi.

---

# 4. Nhận xét Đề xuất 2: bổ sung từ điển đồng nghĩa tài chính

Đây là hướng **đúng và bắt buộc**. ViFinQA có rất nhiều cách gọi:

```text
LNST
Lợi nhuận sau thuế
Lợi nhuận sau thuế thu nhập doanh nghiệp
Lợi nhuận sau thuế của cổ đông công ty mẹ
Lợi nhuận sau thuế chưa phân phối
```

## Vấn đề: không nên cưỡng ép score `> 0.85`

Điểm similarity phải phản ánh độ tin cậy thực tế. Không nên có logic dạng:

```python
if alias_match:
    score = max(score, 0.85)
```

vì alias có thể mơ hồ.

Ví dụ:

```text
“LNST”
```

có thể trỏ tới:

- LNST toàn doanh nghiệp.
- LNST thuộc cổ đông công ty mẹ.
- LNST chưa phân phối.
- LNST của cổ đông không kiểm soát.

Tương tự:

```text
“VCSH”
```

có thể xuất hiện trong:

- Tổng vốn chủ sở hữu.
- Vốn góp của chủ sở hữu.
- Biến động vốn chủ sở hữu.
- Tỷ lệ nợ trên vốn chủ sở hữu.

## Nên dùng ontology có loại alias

```python
FINANCIAL_METRICS = {
    "net_profit_total": {
        "strong_aliases": [
            "lợi nhuận sau thuế thu nhập doanh nghiệp",
        ],
        "weak_aliases": [
            "lợi nhuận sau thuế",
            "lnst",
        ],
        "negative_terms": [
            "chưa phân phối",
            "cổ đông không kiểm soát",
        ],
    }
}
```

Chấm điểm:

```python
row_score = (
    lexical_score
    + strong_alias_bonus
    + weak_alias_bonus
    + report_context_bonus
    + parent_row_bonus
    - negative_term_penalty
)
```

## Cần thêm disambiguation theo operation

Ví dụ ROE:

```text
Numerator có thể là:
- LNST toàn doanh nghiệp
- LNST thuộc cổ đông công ty mẹ
```

Việc chọn loại nào phải nhất quán với equity tương ứng:

```text
LNST thuộc cổ đông công ty mẹ
↔ Vốn chủ sở hữu thuộc cổ đông công ty mẹ
```

Không thể chỉ dựa vào alias.

## Cần giữ hai lớp tên

Mỗi dòng nên có:

```python
raw_label
normalized_label
canonical_metric_id
```

Ví dụ:

```json
{
  "raw_label": "LNST của CĐ công ty mẹ",
  "normalized_label": "loi nhuan sau thue cua co dong cong ty me",
  "canonical_metric_id": "net_profit_parent_shareholders"
}
```

### Kết luận đề xuất 2

- **Rất nên làm**.
- Nhưng nên xây ontology có strong/weak/negative aliases.
- Không ép confidence vượt `0.85`.
- Alias phải kết hợp với table context, scope và metric subtype.
- Cần unit test cho từng alias để tránh overmatching.

---

# 5. Nhận xét Đề xuất 3: phạt `-0.25` nếu cột không khớp kỳ

Mục tiêu của đề xuất là đúng: cột năm/kỳ là một nguyên nhân sai phổ biến.

## Rủi ro của “khớp tuyệt đối”

Trong BCTC, cột đúng có thể không chứa trực tiếp năm:

```text
Năm nay
Năm trước
Cuối năm
Đầu năm
Kỳ này
Kỳ trước
Lũy kế từ đầu năm
Số cuối kỳ
Số đầu kỳ
```

Ví dụ báo cáo 2023:

```text
Năm nay   → 2023
Năm trước → 2022
Đầu năm   → 01/01/2023, gần tương đương cuối 2022
Cuối năm  → 31/12/2023
```

Nếu intent yêu cầu 2023 nhưng chỉ kiểm tra chuỗi `"2023"` trong header, cột `"Năm nay"` đúng sẽ bị phạt.

Ngược lại:

```text
Lũy kế 2023
```

có chứa `2023` nhưng có thể không tương đương số riêng quý 4 năm 2023.

## Phạt `-0.25` có thể làm giảm Recall

Nếu OCR làm hỏng header:

```text
2023 → 202B
```

hoặc header nhiều dòng bị merge sai, cột đúng có thể bị phạt mạnh hơn một cột sai nhưng dễ đọc.

Vì vậy, không nên dùng:

```python
if not exact_match:
    score -= 0.25
```

## Nên xây `PeriodResolver`

Biểu diễn kỳ dưới dạng có cấu trúc:

```python
@dataclass
class FinancialPeriod:
    fiscal_year: int | None
    quarter: int | None

    period_type: str
    # annual, quarter, ytd, point_in_time

    position: str | None
    # begin, end, current, previous

    start_date: date | None
    end_date: date | None
```

Header `"Năm nay"` được giải bằng metadata report:

```python
resolve(
    column_label="Năm nay",
    report_year=2023,
    report_period="annual",
)
```

Kết quả:

```python
FinancialPeriod(
    fiscal_year=2023,
    period_type="annual",
    position="current",
)
```

## Nên dùng hard constraint khi chắc chắn

Nếu period resolver có confidence cao:

```python
if period_confidence >= 0.9:
    reject_candidate_with_conflicting_period()
```

Nếu OCR không chắc:

```python
apply_soft_penalty()
keep_top_k_candidates()
```

Không nên dùng một mức `-0.25` cho mọi trường hợp.

### Kết luận đề xuất 3

- Mục tiêu đúng.
- Cách triển khai đề xuất còn quá thô.
- Nên xây period normalization/resolution trước.
- Dùng constraint theo confidence, không chỉ string exact match.
- Chấm kỳ ở cấp evidence slot, vì mỗi slot có thể cần năm khác nhau.

---

# 6. Vấn đề lớn bị bỏ sót: hạ `minimum_link_score` từ `0.55` xuống `0.15`

Đây có thể là một trong những lý do chính khiến:

```text
planned tăng mạnh
nhưng accuracy gần như không tăng
```

Threshold `0.15` rất thấp. Điều này có thể khiến hệ thống:

- Luôn tìm được một ô nào đó.
- Tạo được plan.
- Code chạy.
- Nhưng evidence hoàn toàn không đáng tin.

Đây là biểu hiện:

```text
coverage tăng
precision giảm
answer accuracy không tăng
```

## Không nên quay lại một threshold cố định duy nhất

Nên dùng:

### Threshold theo operation

```python
LOOKUP_MIN_SCORE = 0.65
GROWTH_INPUT_MIN_SCORE = 0.55
MULTI_TABLE_MIN_SCORE = 0.60
```

### Margin top-1/top-2

```python
candidate_confident = (
    top1.score >= minimum_score
    and top1.score - top2.score >= minimum_margin
)
```

Ví dụ:

```text
Top 1 = 0.43
Top 2 = 0.42
```

Dù top-1 vượt threshold 0.15 nhưng thực tế cực kỳ không chắc chắn.

### Candidate beam

Không khóa ngay top-1:

```text
Giữ top 3–5 candidate
→ tạo nhiều plan
→ chạy
→ kiểm tra unit/period/scope
→ chọn plan nhất quán nhất
```

Việc xem xét lại `minimum_link_score=0.15` có thể quan trọng không kém lỗi `%`.

---

# 7. Vấn đề lớn thứ hai: coi `unit=None` như hệ số `1.0`

Không từ chối bảng thiếu unit là đúng. Nhưng:

> **Unknown unit không đồng nghĩa với VND.**

Một bảng `unit=None` có thể thực tế dùng:

- VND.
- Nghìn đồng.
- Triệu đồng.
- Tỷ đồng.
- USD.
- Cổ phiếu.
- Người.
- Phần trăm.
- Lần.

Nếu compiler gán hệ số `1.0` cho mọi unit không biết, câu trả lời tuyệt đối có thể sai hàng nghìn hoặc hàng triệu lần.

## Nên tách rõ

```python
Unit.VND
Unit.THOUSAND_VND
Unit.MILLION_VND
Unit.BILLION_VND
Unit.PERCENT
Unit.RATIO
Unit.COUNT
Unit.UNKNOWN
```

Không làm:

```python
UNKNOWN -> VND
```

## Với unit không biết

- Tìm unit ở context trước bảng.
- Tìm unit ở tiêu đề trang.
- Kế thừa từ table group.
- Dùng ontology chỉ tiêu để xác định unit family, không xác định scale.
- Với ratio cùng bảng, scale có thể triệt tiêu.
- Với output tuyệt đối, giảm confidence hoặc thử nhiều scale có kiểm chứng.

Đây có thể là một nguồn lỗi lớn mà báo cáo chưa kiểm tra.

---

# 8. Mặc định `%` cho mọi ratio và “đồng” cho mọi giá trị tuyệt đối là chưa đúng

Ví dụ:

| Chỉ số | Đơn vị đúng có thể là |
|---|---|
| Growth rate | `%` |
| ROE/ROA | `%` |
| Profit margin | `%` |
| D/E | `lần` hoặc `%`, tùy đề |
| Current ratio | `lần` |
| Inventory turnover | `vòng` |
| EPS | đồng/cổ phiếu |
| Số cổ phần | cổ phần |
| Headcount | người |
| Lookup tài sản | nghìn/triệu/tỷ đồng theo câu hỏi |

Nên có:

```python
OperationOutputSpec(
    semantic_type="dimensionless_ratio",
    default_display_unit="times",
)
```

hoặc:

```python
MetricOntology[
    "debt_to_equity"
].allowed_output_units = ["times", "percent"]
```

Đơn vị explicit trong câu hỏi phải được ưu tiên hơn default.

---

# 9. “100% validate-submission” không phải Execution Accuracy 100%

Cần phân biệt:

```text
Local code-run rate = code chạy không lỗi
```

với:

```text
Official Execution Accuracy =
code chạy được và cho kết quả đúng
```

Nên đổi tên local metric thành:

```text
execution_success_rate
```

hoặc:

```text
code_run_rate
```

Không gọi nó là Execution Accuracy nếu chưa có gold answer.

---

# 10. Tạm bỏ qua Table Retrieval và Row Retrieval là quyết định nguy hiểm

Dù Dashboard chưa chấm hoặc đang trả 0 cho các metric này, về mặt phát triển hệ thống **không thể bỏ qua retrieval**.

Answer sai có thể do:

```text
sai report
sai table
sai row
sai column
```

Nếu chỉ chỉnh linker mà không đo retrieval, ta không biết:

- Bảng đúng có nằm trong top-k không.
- Linker sai hay retriever chưa bao giờ đưa bảng đúng tới.
- Alias có tác dụng hay không.
- Period matching đang sửa đúng tầng không.

## Cách đúng

Dù Dashboard chưa chấm, vẫn phải có local diagnostic:

```text
Report Recall@10
Table Recall@10
Row Recall@5
Column accuracy
```

trên một manual dev nhỏ.

Không nhất thiết ưu tiên format nộp retrieval ngay, nhưng không được bỏ các metric này khỏi error analysis.

---

# 11. Ba đề xuất hiện tại chưa đủ để đạt 30–50%

Ba đề xuất đều tập trung vào chọn đúng một ô:

1. Kiểu unit của ô.
2. Alias của dòng.
3. Kỳ của cột.

Chúng có thể giúp nhóm lookup và phép tính 1–2 input.

Nhưng chúng chưa giải quyết:

- Nhiều công ty.
- Nhiều năm.
- Median.
- Conditional filtering.
- ArgMax/ArgMin.
- CAGR.
- Chọn metric B tại năm/company tối ưu theo metric A.
- Missing data.
- Tie.
- Multiple tables.
- Evidence coverage.

Do đó mục tiêu tăng lên `30–50%+` chỉ bằng ba sửa đổi trong `linker.py` là không thực tế.

Cần tách:

```text
Mức tăng do sửa schema linking cơ bản
```

và:

```text
Mức tăng do mở rộng calculation planner
```

---

# 12. Thứ tự triển khai đề xuất lại

## Bước 1 — Patch lỗi `%`, nhưng thêm logging

Áp dụng hotfix:

```python
if (
    intent.output_unit == "%"
    and intent.operation == OperationType.LOOKUP
):
    ...
```

Đồng thời log:

```json
{
  "question_id": 123,
  "operation": "ROE",
  "old_top_candidate": "...",
  "new_top_candidate": "...",
  "ranking_changed": true
}
```

Mục tiêu là biết bản vá thật sự đổi candidate ở bao nhiêu câu.

## Bước 2 — Chạy ablation riêng

Tạo hai run hoàn toàn giống nhau:

```text
A: v10 nguyên bản
B: chỉ bỏ percentage penalty cho non-LOOKUP
```

Không đổi alias hoặc period trong cùng submission.

Theo dõi:

```text
planned
code_run_rate
candidate changed count
local dev accuracy
Dashboard score
```

## Bước 3 — Sửa unit semantics

Trước khi mở rộng alias:

- Không map `UNKNOWN → VND`.
- Tách source unit và output unit.
- Tạo unit family.
- Tạo percentage/ratio/times semantics.
- Test double conversion.

## Bước 4 — Xây period resolver

Thay phạt `-0.25` bằng:

```text
normalize header
resolve period using report metadata
hard reject conflict khi confidence cao
soft penalty khi OCR không chắc
```

## Bước 5 — Ontology và aliases

Thêm:

```text
strong aliases
weak aliases
negative terms
metric subtypes
scope compatibility
```

Không ép score `>0.85`.

## Bước 6 — Candidate beam

Giữ top-k cho mỗi evidence slot và đánh giá nhiều combination.

## Bước 7 — Coverage-aware planner

Chỉ tạo plan khi đủ đúng các input cần thiết.

## Bước 8 — Mở rộng multi-entity/temporal planner

Sau khi single/multi-table linking ổn định mới thêm:

```text
Median
Filter
ArgMax
ArgMin
CAGR
SelectEntity
SelectPeriod
```

---

# 13. Các thí nghiệm tối thiểu trước khi nộp

| Run | Chỉ thay đổi |
|---|---|
| A0 | v10 hiện tại |
| A1 | Bỏ percentage penalty cho non-LOOKUP |
| A2 | A1 + unit UNKNOWN tách riêng |
| A3 | A2 + period resolver |
| A4 | A3 + ontology aliases |
| A5 | A4 + candidate beam |

Không nên gộp cả ba đề xuất rồi nộp một lần, vì nếu điểm giảm sẽ không biết nguyên nhân.

---

# 14. Các test bắt buộc cho ba đề xuất

## Test percentage scoring

```text
ROE:
input money phải không bị trừ điểm

Growth:
current và previous money phải không bị trừ

Lookup gross margin:
percentage candidate phải được ưu tiên

Difference in percentage points:
hai percentage input phải được phép
```

## Test aliases

```text
LNST
LNST cổ đông công ty mẹ
LNST chưa phân phối
VCSH
Vốn góp chủ sở hữu
Doanh thu thuần
Doanh thu tài chính
```

Các cặp gần nhau phải có negative tests, không chỉ positive tests.

## Test period

```text
2023
Năm nay
Năm trước
Cuối năm
Đầu năm
Quý IV/2023
Lũy kế 9 tháng 2023
Cùng kỳ năm trước
```

Đặc biệt:

```text
Báo cáo 2023:
Đầu năm phải map về 01/01/2023,
không đơn giản là chuỗi “2022”.
```

---

# 15. Đánh giá cuối từng đề xuất

| Đề xuất | Đánh giá | Hành động |
|---|---|---|
| Gỡ phạt `%` cho non-LOOKUP | Đúng và ưu tiên cao | Áp dụng ngay dưới dạng hotfix + ablation |
| Từ điển đồng nghĩa | Đúng nhưng dễ overmatch | Xây ontology strong/weak/negative aliases |
| Phạt cột sai năm `-0.25` | Mục tiêu đúng, triển khai nguy hiểm | Thay bằng period resolver có confidence |
| Giảm threshold xuống `0.15` | Rủi ro rất cao | Xem xét lại bằng threshold + margin + beam |
| `unit=None → 1.0` | Có thể gây sai scale lớn | Giữ `UNKNOWN`, suy luận unit riêng |
| Default `%`/`đồng` | Quá rộng | Dùng output semantics theo metric/operation |
| Bỏ qua retrieval metrics | Không nên | Vẫn đo local retrieval diagnostics |

---

# Kết luận cuối

**Đề xuất 1 là bản sửa có giá trị nhất và nên kiểm tra ngay.** Nhưng không nên kỳ vọng rằng chỉ ba thay đổi trong `linker.py` có thể đáng tin cậy đưa điểm từ 16% lên 30–50%.

Nút thắt hiện tại có khả năng là tổ hợp của:

```text
threshold quá thấp
+ sai kiểu input/output unit
+ unit UNKNOWN bị coi là VND
+ period mapping yếu
+ alias mơ hồ
+ top-1 selection quá sớm
+ planner chưa hỗ trợ câu nhiều bước
```

Kiến trúc mạnh hơn nên chuyển từ:

```text
intent.output_unit → chấm trực tiếp từng ô
```

sang:

```text
EvidenceRequirement.expected_value_type
→ candidate set
→ period/scope/unit compatibility
→ coverage check
→ typed calculation plan
```

Đó mới là hướng vừa sửa điểm ngắn hạn, vừa tránh việc mỗi lần vá một heuristic lại làm hỏng một nhóm câu khác.
