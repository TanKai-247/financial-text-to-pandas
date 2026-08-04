# Rà soát và Nâng cấp Kế hoạch Tăng điểm ViFinQA

## Tóm tắt kết luận

Kế hoạch hiện tại **đúng hướng về mặt ưu tiên kinh doanh**: sửa đơn vị trước, sau đó mở rộng sang truy vấn đa công ty/đa năm, rồi mới bổ sung sửa lỗi OCR và fallback. Tuy nhiên, có một số giả định và cơ chế nếu triển khai nguyên trạng có thể khiến điểm **không tăng như dự kiến**, thậm chí giảm:

1. `planned = 86.1%` không đồng nghĩa với answer đúng; tăng coverage của planner có thể chỉ làm hệ thống tự tin sinh thêm plan sai.
2. Không nên dựa vào khoảng ID `1–361` và `362–1012` để route; phải phân loại theo nội dung câu hỏi.
3. Chuẩn hóa đơn vị ở bước hậu xử lý bằng từ khóa có nguy cơ quy đổi hai lần hoặc quy đổi sai.
4. `0.0` có thể là đáp án hợp lệ; không được tự động kích hoạt adjacency fallback chỉ vì kết quả bằng 0.
5. Kiểm tra ô lân cận `±1` một cách mù quáng rất dễ chọn một số “trông hợp lý” nhưng sai bằng chứng.
6. Multi-entity planner không nên sinh Pandas tự do; cần một DSL/DAG có kiểu, evidence coverage và schema linking nhiều bảng.
7. Các mức tăng điểm dự kiến `22–25%`, `35–45%`, `45–50%+` hiện chưa có bằng chứng thực nghiệm; phải coi là giả thuyết, không phải cam kết.
8. Trước khi mở rộng planner, cần đo rõ lỗi nằm ở report retrieval, table retrieval, row/column linking, unit, formula hay output contract.

**Đánh giá tổng thể:** kế hoạch hiện tại khoảng **7.5/10** nếu triển khai nguyên trạng; có thể nâng lên **9/10** nếu áp dụng các điều chỉnh trong tài liệu này.

---

# 1. Những điểm đúng và nên giữ nguyên

## 1.1. Ưu tiên unit/scale là hợp lý

Sai hệ số nghìn, triệu, tỷ hoặc nhầm `20%` với `0.20` có thể làm mất toàn bộ điểm của một câu dù retrieval và phép tính đúng. Đây là nhóm lỗi có ROI cao vì:

- Không cần mô hình lớn.
- Dễ tạo unit test.
- Có thể áp dụng cho toàn bộ pipeline.
- Không phụ thuộc retrieval neural.

Tuy nhiên, nên sửa bằng **unit algebra có cấu trúc**, không chỉ bằng hậu xử lý chuỗi.

## 1.2. Multi-company và multi-year là hướng nâng cấp bắt buộc

Nếu phần lớn câu hỏi yêu cầu:

- So sánh nhiều doanh nghiệp.
- Tính chỉ số theo nhiều năm.
- Lọc theo trung vị.
- Chọn cực trị.
- Sau đó lấy một chỉ số khác tại công ty/năm được chọn.

thì planner 1–2 slot hiện tại chắc chắn không đủ. Việc bổ sung multi-entity và temporal reasoning là đúng.

## 1.3. Execution validation và fallback là cần thiết

Một plan chỉ được coi là tốt khi:

- Có đủ evidence.
- Code chạy được.
- Kết quả hữu hạn.
- Đơn vị đúng.
- Kỳ báo cáo đúng.
- Scope hợp nhất/riêng phù hợp.
- Mọi giá trị đều truy ngược được về bảng nguồn.

Ý tưởng kiểm tra sau execution là đúng, nhưng fallback phải dựa trên cấu trúc và confidence, không dựa vào việc “số trông lạ”.

## 1.4. Không cần dùng LLM lớn ngay

Các truy vấn như lookup, difference, growth, ratio, median, argmax có thể được biểu diễn bằng DSL và compiler deterministic. LLM chỉ nên xuất hiện ở route khó, khi rule parser không tạo được kế hoạch đủ confidence.

---

# 2. Các điểm có nguy cơ làm hạ điểm

## 2.1. Nhầm lẫn giữa “planned rate” và độ chính xác

Kế hoạch hiện dựa mạnh vào số liệu:

```text
planned = 871/1012 = 86.1%
leaderboard = 15.81%
```

Khoảng cách này không chứng minh rằng planner thiếu coverage là nguyên nhân duy nhất. `planned` chỉ có thể nghĩa là pipeline tạo được một object plan, nhưng plan có thể sai ở:

- Sai công ty.
- Sai năm.
- Sai scope.
- Sai bảng.
- Sai dòng.
- Sai cột.
- Sai đơn vị.
- Sai formula.
- Sai output contract.
- Code chạy nhưng ra số sai.

### Cải thiện

Tách coverage thành các chỉ số:

```text
question_parsed
report_retrieved
table_retrieved
evidence_complete
schema_linked
plan_valid
execution_success
answer_contract_valid
```

Ví dụ:

```json
{
  "question_parsed": true,
  "report_retrieved": true,
  "table_retrieved": true,
  "evidence_complete": false,
  "schema_linked": false,
  "plan_valid": false,
  "execution_success": false
}
```

Không nên dùng một cờ `planned` duy nhất làm proxy cho sức khỏe pipeline.

---

## 2.2. Không được route theo ID câu hỏi

Kế hoạch mô tả nhóm câu `1–361` là đơn giản và `362–1012` là phức tạp. Điều này hữu ích cho phân tích offline, nhưng **không được biến thành luật trong code**.

Cấm các logic kiểu:

```python
if question.id <= 361:
    route = "simple"
else:
    route = "complex"
```

### Vì sao nguy hiểm?

- Có thể là dataset-order leakage.
- Private test có thể đổi thứ tự ID.
- Những câu trong cùng khoảng ID vẫn có độ khó khác nhau.
- Hệ thống sẽ overfit vào public test.

### Cách đúng

Route theo đặc trưng ngôn ngữ:

```text
Số ticker xuất hiện
Số năm/khoảng năm
Có từ “trung vị”, “lớn nhất”, “nhỏ nhất”
Có tỷ lệ A/B
Có điều kiện “trên/dưới”
Có bước “tại công ty/năm đó”
Có CAGR/ROE/ROA/D/E
```

---

## 2.3. Ước lượng mức tăng điểm hiện chưa có cơ sở

Các mốc:

```text
15.81% → 22–25%
→ 35–45%
→ 45–50%+
```

nên coi là giả thuyết. Không có đủ dữ liệu để khẳng định mỗi giai đoạn sẽ đem lại mức tăng đó.

### Rủi ro

- Dành quá nhiều thời gian cho một module vì kỳ vọng sai.
- Không dừng một hướng nâng cấp dù local dev không cải thiện.
- Leaderboard tăng do nhiễu hoặc overlap public test bị hiểu thành cải tiến thật.

### Cách đúng

Mỗi giai đoạn phải có:

```text
Giả thuyết
Metric local
Ablation
Go/no-go threshold
Một submission kiểm chứng
```

Ví dụ:

```text
Giả thuyết: Unit normalization đang làm sai ít nhất 8% câu dev.
Go: unit exact accuracy tăng ≥5 điểm phần trăm.
No-go: answer accuracy không tăng hoặc execution accuracy giảm.
```

---

## 2.4. Unit calibration không nên đặt trong compiler dưới dạng heuristic

Kế hoạch đề xuất phát hiện từ khóa `"triệu đồng"`, `"tỷ đồng"` sau execution rồi quy đổi. Cách này dễ gặp:

- Double conversion.
- Bảng đã ghi đơn vị triệu đồng nhưng parser đã nhân lên VND.
- Câu hỏi hỏi tỷ đồng nhưng submission cần giá trị theo đơn vị câu hỏi.
- Ratio không có đơn vị nhưng bị nhân scale.
- `%` bị nhân 100 hai lần.
- `lần`, `vòng`, `điểm phần trăm` bị xử lý như phần trăm.

### Thiết kế đúng: unit algebra

Mỗi evidence phải có:

```python
Value(
    raw_value="63.075",
    numeric_value=63075,
    source_unit="million_vnd",
    canonical_value=63_075_000_000,
    canonical_unit="vnd",
)
```

Mỗi plan phải khai báo:

```python
output_unit = "billion_vnd"
output_semantics = "absolute_amount"
```

Compiler chỉ tính trên canonical value. Output formatter là nơi cuối cùng chuyển về contract cần thiết:

```text
source unit
→ canonical unit
→ calculation
→ requested/submission unit
→ final rounding
```

### Bắt buộc có unit tests

- nghìn → VND.
- triệu → VND.
- tỷ → VND.
- VND → triệu.
- `%` dạng 0.2 và 20.
- điểm phần trăm.
- lần/vòng không nhân 100.
- tỷ lệ âm.
- số trong ngoặc.

---

## 2.5. Không được dùng `0.0` làm tín hiệu lỗi mặc định

Kế hoạch kích hoạt fallback khi kết quả là `0.0`, `NaN` hoặc `inf`.

`NaN` và `inf` là lỗi hợp lý. Nhưng `0.0` có thể là đáp án đúng:

- Tăng trưởng bằng 0.
- Không phát sinh doanh thu/chi phí.
- Dòng tiền thuần bằng 0.
- Chênh lệch hai năm bằng nhau.
- Số dư đã tất toán.

### Cách đúng

Chỉ fallback khi:

```text
NaN/inf
division by zero
evidence missing
column confidence thấp
period conflict
scope conflict
unit conflict
candidate disagreement lớn
```

Với `0.0`, chỉ đánh dấu cần kiểm tra nếu đồng thời có tín hiệu khác:

```python
if result == 0 and evidence_confidence < 0.6:
    trigger_review()
```

---

## 2.6. Adjacency fallback ±1 hàng/cột rất nguy hiểm

Một ô lân cận thường chứa số tài chính hợp lệ. Vì vậy chọn ô `±1` có thể:

- Sửa một đáp án sai thành một đáp án khác cũng sai nhưng có vẻ hợp lý.
- Tăng execution success nhưng giảm answer accuracy.
- Phá provenance.
- Làm hệ thống khó debug.

### Thay thế bằng structural repair

Fallback nên tạo candidate dựa trên:

1. Header hierarchy.
2. Năm/kỳ mong muốn.
3. Row label similarity.
4. Column semantic type.
5. Same scope/company/report.
6. Unit compatibility.
7. Table shape consistency.
8. Neighbor only as một feature nhỏ, không phải luật quyết định.

Ví dụ:

```python
candidate_score = (
    0.35 * row_semantic_score
    + 0.25 * period_score
    + 0.15 * header_alignment_score
    + 0.10 * unit_score
    + 0.10 * scope_score
    + 0.05 * adjacency_score
)
```

Nếu top-1 và top-2 gần nhau, không nên tự sửa mù quáng; cần chạy candidate beam và validator.

---

## 2.7. Multi-entity planner không nên sinh Pandas tự do

Kế hoạch đề xuất sinh trực tiếp DataFrame rồi gọi:

```python
df.median()
df.sort_values()
df.groupby()
```

Ý tưởng tính toán là đúng, nhưng nếu planner tự viết code tự do sẽ phát sinh:

- Sai tên cột.
- Sai kiểu dữ liệu.
- Sai join key.
- Trộn công ty/năm/scope.
- Lọc thiếu entity.
- Median sai trục.
- Trả nhầm dòng sau sort.
- Dùng `groupby` không cần thiết.
- Code chạy nhưng logic sai.

### Cách đúng

LLM/rule planner chỉ tạo DSL/DAG có kiểu:

```text
LookupSeries
BuildMatrix
Filter
Median
Compare
ArgMax
ArgMin
SelectEntity
SelectPeriod
Ratio
GrowthRate
CAGR
Sum
Average
ConvertUnit
Round
```

Compiler duy nhất chuyển DSL sang Pandas helper API.

---

# 3. Kiến trúc mạnh hơn nên dùng

## 3.1. Coverage-aware Evidence Planner

Trước retrieval, hệ thống phải xác định cần bao nhiêu evidence slot.

Ví dụ câu:

> Trong nhóm A, B, C, công ty nào có tỷ lệ tồn kho/nợ ngắn hạn trên trung vị và có doanh thu lớn nhất?

Evidence requirements:

```text
inventory[A, B, C]
current_liabilities[A, B, C]
revenue[A, B, C]
same year
same scope
compatible units
```

Coverage:

```text
required slots: 9
resolved slots: 8
missing: revenue[C]
```

Không được chạy calculation planner khi evidence chưa đủ.

## 3.2. Multi-table Schema Linking

Schema linker phải liên kết từng evidence slot với:

```text
report_id
table_id
row_id
column_id
company
year/period
scope
source unit
normalized value
confidence
```

Nó phải kiểm tra tương thích xuyên bảng:

- Cùng doanh nghiệp.
- Cùng năm.
- Cùng scope.
- Cùng loại kỳ.
- Đơn vị tương thích.
- Không trộn báo cáo riêng và hợp nhất.

## 3.3. Typed Calculation DAG

Ví dụ câu temporal screening:

> Trong giai đoạn 2018–2024, năm có ROE cao nhất thì doanh thu là bao nhiêu?

DAG:

```text
Lookup net_profit[2018:2024]
Lookup equity_begin[2018:2024]
Lookup equity_end[2018:2024]
Average equity
Compute ROE per year
ArgMax year
Lookup revenue[2018:2024]
Select revenue at argmax year
Convert unit
Round
```

Mỗi node có input/output type:

```text
Scalar
Series[Year → Value]
Series[Company → Value]
Matrix[Company × Year]
Year
Company
Boolean mask
```

Type checker phải từ chối plan không hợp lệ.

---

# 4. Các edge case bắt buộc phải xử lý

## 4.1. Median screening

Phải xác định:

- Median tính trên entity nào có đủ dữ liệu?
- Thiếu dữ liệu thì loại entity hay impute?
- Điều kiện là `>` median hay `>=` median?
- Nếu số entity chẵn thì median là trung bình hai giá trị giữa.
- Nếu nhiều entity bằng nhau ở median.
- Sau filter không còn entity nào.
- Sau filter còn nhiều entity cùng cực trị.

Không nên để `df.median()` mặc định quyết định toàn bộ semantics.

## 4.2. CAGR

Công thức:

```text
CAGR = (end / begin)^(1/n_intervals) - 1
```

Rủi ro:

- 2018–2024 có 6 intervals, không phải 7.
- `begin = 0`.
- Giá trị đầu hoặc cuối âm.
- Câu hỏi yêu cầu phần trăm hay số thập phân.
- Dữ liệu fiscal year không liên tục.

## 4.3. ROE/ROA/D/E

Không hard-code một công thức duy nhất khi chưa biết quy ước gold:

- ROE dùng equity cuối kỳ hay bình quân?
- ROA dùng assets cuối kỳ hay bình quân?
- D/E dùng tổng nợ hay nợ vay?
- LNST toàn doanh nghiệp hay thuộc cổ đông công ty mẹ?

Cần `formula_variant` rõ trong plan và dev annotation.

## 4.4. ArgMax/ArgMin và tie

Phải có tie policy:

```text
first period
latest period
all tied entities
secondary metric
```

Không được để Pandas mặc định chọn dòng đầu mà không biết BTC mong muốn gì.

## 4.5. Scope

Phải phân biệt:

```text
hợp nhất
riêng
công ty mẹ
ngân hàng mẹ
toàn tập đoàn
```

Nếu câu hỏi không nói scope, cần rule ưu tiên có kiểm chứng trên dev, không mặc định cứng.

## 4.6. Period mapping

Các cột:

```text
Năm nay
Năm trước
Cuối năm
Đầu năm
31/12/2023
01/01/2023
Kỳ này
Kỳ trước
Lũy kế từ đầu năm
```

phải được map theo metadata của report, không chỉ regex năm.

---

# 5. Lộ trình nâng cấp đề xuất

## Giai đoạn 0 — Measurement trước khi sửa

Mục tiêu: xác định chính xác 15.81% đang mất ở đâu.

Xây dashboard cho ít nhất một dev set có nhãn:

```text
Question parse accuracy
Report Recall@10
Table Recall@10
Row Recall@5
Column/period accuracy
Unit accuracy
Evidence completeness
Plan validity
Execution success
Answer accuracy
```

Phân loại mọi câu sai theo nguyên nhân gốc.

### Gate

Không chuyển giai đoạn nếu chưa biết top-3 nhóm lỗi theo số câu.

---

## Giai đoạn 1 — Canonical unit + output contract

Không chỉ post-processing theo từ khóa.

Xây:

```text
Unit parser
Canonical value
Unit algebra
Output formatter
Rounding policy
Contract tests
```

### Gate

- Unit exact accuracy ≥ 98% trên dev có nhãn.
- Không double conversion.
- Execution accuracy không giảm.
- Answer accuracy tăng có ý nghĩa.

---

## Giai đoạn 2 — Evidence coverage + multi-table schema linking

Xây:

```text
EvidenceRequirement
EvidenceCoverage
Candidate set per slot
Cross-table compatibility validator
Period resolver
Scope resolver
```

Ưu tiên các operation:

```text
Lookup
Difference
Ratio
GrowthRate
Average
Sum
```

### Gate

- Required evidence coverage ≥ 95% trên route hỗ trợ.
- Row/column exact tăng.
- Không tăng tỷ lệ trộn scope/kỳ.

---

## Giai đoạn 3 — Multi-entity/temporal DAG planner

Bổ sung:

```text
LookupSeries
BuildMatrix
Median
Filter
Compare
ArgMax/ArgMin
SelectEntity
SelectPeriod
CAGR
```

Compiler sinh code qua helper API, không để planner sinh Python tự do.

### Gate

- 100% plan qua type checker.
- 100% code generated chạy lại được.
- Operation-level tests pass.
- Multi-entity dev accuracy cao hơn baseline rõ ràng.

---

## Giai đoạn 4 — Safe OCR repair và candidate beam

Thay adjacency fallback bằng:

```text
Candidate beam
Header reconstruction
Period consistency
Unit consistency
Neighbor feature
Cross-source agreement
```

Chạy top-N candidate plans, rồi chọn bằng validator.

### Gate

- Repair precision cao hơn repair recall.
- Không tự sửa các câu có kết quả 0 hợp lệ.
- Answer accuracy tăng, không chỉ execution success.

---

## Giai đoạn 5 — Dense retrieval/reranker và LLM planner

Chỉ thêm khi local error analysis cho thấy lexical retrieval/planner rule là bottleneck.

### Dense/reranker

- Dùng BM25 lấy candidate.
- Dense retrieval mở rộng recall.
- Reranker chấm top candidate.
- Không bypass metadata constraints.

### LLM planner

LLM chỉ sinh DSL:

```text
không sinh đáp án
không sinh số liệu
không sinh Python tự do
không được tham chiếu evidence ngoài candidate set
```

Chỉ route câu low-confidence hoặc nhiều bước.

---

# 6. Submission và thí nghiệm

Mỗi submission phải lưu:

```json
{
  "run_id": "...",
  "git_commit": "...",
  "corpus_version": "...",
  "parser_version": "...",
  "config_hash": "...",
  "planner_version": "...",
  "retriever_version": "...",
  "local_metrics": {},
  "route_coverage": {},
  "error_counts": {}
}
```

Mỗi lần chỉ thay một nhóm biến:

```text
R001: unit algebra
R002: period resolver
R003: evidence coverage
R004: schema linker
R005: DAG planner
R006: OCR repair
R007: dense retrieval
R008: LLM route
```

Không rebuild corpus hoặc đổi parser âm thầm giữa các run.

---

# 7. Bộ test tối thiểu cần có

## Unit tests

- Parse số âm trong ngoặc.
- Dấu chấm/dấu phẩy.
- Unit nghìn/triệu/tỷ.
- Percentage vs ratio.
- Năm nay/năm trước.
- Đầu kỳ/cuối kỳ.
- CAGR interval.
- Median chẵn/lẻ.
- Tie argmax.
- Division by zero.
- Missing evidence.
- Scope mismatch.

## Integration tests

- Một công ty, một năm.
- Một công ty, nhiều năm.
- Nhiều công ty, một năm.
- Nhiều công ty, nhiều năm.
- Filter theo median rồi argmax.
- Argmax một metric rồi lookup metric khác.
- Hai bảng khác báo cáo.
- OCR header nhiều dòng.
- Một đáp án đúng bằng 0.

## Regression tests

Mỗi lỗi leaderboard/dev đã sửa phải có một test cố định để không tái phát.

---

# 8. Các ngưỡng nên theo dõi

| Metric | Mục tiêu đề xuất |
|---|---:|
| Submission contract pass | 100% |
| Generated code execution | ≥ 99.5% |
| Report Recall@10 | ≥ 98% |
| Table Recall@10 | ≥ 92% |
| Row Recall@5 | ≥ 92% |
| Period-column exact | ≥ 95% |
| Unit exact | ≥ 98% |
| Evidence completeness | ≥ 95% trên route hỗ trợ |
| Plan type-check pass | 100% |
| Scope mismatch | < 1% |
| Silent fallback rate | 0% |
| End-to-end answer accuracy | Đo và tăng theo từng ablation |

Các ngưỡng trên là mục tiêu kỹ thuật, không phải dự báo chắc chắn về leaderboard.

---

# 9. Thứ tự triển khai ngay

Ưu tiên thực tế:

```text
1. Tách planned coverage thành stage-level coverage
2. Xây dev/error taxonomy
3. Canonical unit và output contract
4. Period/scope resolver
5. Coverage-aware evidence planner
6. Multi-table schema linker
7. Typed ProgramPlan DAG
8. Multi-entity/temporal operations
9. Safe OCR repair
10. Dense/reranker
11. LLM planner
```

Không nên bắt đầu bằng LLM hoặc adjacency fallback.

---

# 10. Kết luận cuối

Kế hoạch hiện tại có ba hướng đúng:

1. Unit/scale là quick win.
2. Multi-company/multi-year là vùng điểm lớn.
3. OCR và self-correction là cần thiết.

Nhưng cần sửa bốn vấn đề có thể làm hạ điểm:

1. Không dùng `planned rate` như đại diện cho correctness.
2. Không route theo khoảng ID câu hỏi.
3. Không hậu xử lý unit bằng từ khóa đơn giản.
4. Không dùng `0.0` và adjacency `±1` làm fallback mù quáng.

Phiên bản mạnh hơn nên là:

```text
Measurement
→ canonical units
→ coverage-aware evidence planner
→ multi-table schema linking
→ typed calculation DAG
→ restricted Pandas compiler
→ safe candidate repair
→ dense/LLM cho low-confidence
```

Đây là kiến trúc vừa tăng khả năng xử lý nhóm câu phức hợp, vừa hạn chế việc “planned nhiều hơn nhưng sai nhiều hơn”. Mục tiêu quan trọng không phải chỉ tăng tỷ lệ sinh plan, mà là tăng đồng thời:

```text
evidence completeness
schema accuracy
plan correctness
execution correctness
answer correctness
```

Chỉ khi năm tầng này cùng tăng, điểm leaderboard mới tăng bền vững và ít overfit public test.
