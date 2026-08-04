# Nhận xét chi tiết về bản A4 Financial Metric Ontology

## Kết luận

**Chưa nên nộp A4 hiện tại lên leaderboard ngay.** Khung thiết kế tốt, nhưng đang có ít nhất **hai lỗi logic nghiêm trọng** có thể làm Answer Accuracy giảm.

Đánh giá:

```text
Ý tưởng kiến trúc: 8/10
Độ an toàn của code hiện tại: 5/10
```

---

## 1. Phần làm đúng

Cấu trúc ontology có các trường:

```python
metric_id
strong_aliases
weak_aliases
negative_terms
compatible_reports
expected_value_type
```

là hướng thiết kế hợp lý.

Việc dùng:

```python
@dataclass(frozen=True, slots=True)
```

cũng sạch và an toàn.

Bản A4 đã phân biệt được một số chỉ tiêu dễ nhầm:

- LNST toàn doanh nghiệp và LNST thuộc cổ đông công ty mẹ.
- Doanh thu thuần và doanh thu tài chính.
- Vốn chủ sở hữu và vốn góp.
- Tổng nợ phải trả và nợ vay.

Đó đúng là mục tiêu cần đạt của A4.

---

# 2. Lỗi nghiêm trọng nhất: `borrowings_total` tự phạt chính nó

Bạn khai báo strong alias:

```python
"vay va no thue tai chinh"
"tong vay va no thue tai chinh"
```

nhưng trong `negative_terms` lại có:

```python
"thue"
```

Trong hàm đánh giá, negative term được kiểm tra trước strong alias:

```python
if _matches_any(folded_row, entry.negative_terms):
    return -0.40

if _matches_any(folded_row, entry.strong_aliases):
    return 0.35
```

Vì vậy trường hợp:

```text
Question: Tổng vay và nợ thuê tài chính là bao nhiêu?
Row: Tổng vay và nợ thuê tài chính
```

sẽ nhận:

```text
-0.40
```

thay vì:

```text
+0.35
```

Đây là lỗi chắc chắn, không chỉ là rủi ro lý thuyết.

## Cách sửa

Xóa:

```python
"thue"
```

khỏi `negative_terms` của `borrowings_total`.

Có thể thay bằng các cụm chính xác hơn:

```python
negative_terms=(
    "thue va cac khoan phai nop nha nuoc",
    "thue thu nhap doanh nghiep",
    "thue gia tri gia tang",
    "tong no phai tra",
    "phai tra nguoi ban",
    "phai tra khac",
)
```

---

# 3. Lỗi nghiêm trọng thứ hai: `return -0.40` quá sớm

Hàm hiện tại đi qua ontology theo thứ tự và trả kết quả ngay khi gặp negative term.

Điều này làm sai các câu có nhiều chỉ tiêu.

## Ví dụ D/E

Câu hỏi:

```text
Tỷ lệ nợ phải trả trên vốn chủ sở hữu
```

Khi đánh giá dòng:

```text
Tổng nợ phải trả
```

câu hỏi kích hoạt metric:

```text
equity_parent_shareholders
```

vì câu có cụm “vốn chủ sở hữu”.

Nhưng entry vốn chủ sở hữu có:

```python
negative_terms=("no phai tra", ...)
```

Do đó dòng `"tổng nợ phải trả"` bị trả ngay:

```text
-0.40
```

trước khi vòng lặp tới entry chính xác:

```text
total_liabilities
```

## Ví dụ doanh thu

Câu hỏi:

```text
Chênh lệch giữa doanh thu thuần và doanh thu tài chính
```

Khi đánh giá dòng:

```text
Doanh thu hoạt động tài chính
```

entry `net_revenue` được kích hoạt trước và thấy negative term `"tai chinh"`, nên trả `-0.40` trước khi tới metric `financial_revenue`.

## Cách sửa

Không được return ngay khi gặp negative.

Phải chấm tất cả các ontology entry được kích hoạt rồi lấy kết quả phù hợp nhất:

```python
def evaluate_ontology_match(
    question_text: str,
    row_label: str,
) -> float:
    folded_question = " ".join(fold_tokens(question_text))
    folded_row = " ".join(fold_tokens(row_label))

    scores: list[float] = []

    for entry in FINANCIAL_METRICS_ONTOLOGY:
        question_strong = _matches_any(
            folded_question,
            entry.strong_aliases,
        )
        question_weak = _matches_any(
            folded_question,
            entry.weak_aliases,
        )

        if not question_strong and not question_weak:
            continue

        row_strong = _matches_any(
            folded_row,
            entry.strong_aliases,
        )
        row_weak = _matches_any(
            folded_row,
            entry.weak_aliases,
        )
        row_negative = _matches_any(
            folded_row,
            entry.negative_terms,
        )

        if row_strong:
            scores.append(0.35)
        elif row_weak:
            scores.append(0.15)
        elif row_negative:
            scores.append(-0.40)
        else:
            scores.append(0.0)

    if not scores:
        return 0.0

    positive_scores = [
        score for score in scores
        if score > 0
    ]

    if positive_scores:
        return max(positive_scores)

    return min(scores)
```

Cách này chưa hoàn hảo tuyệt đối, nhưng an toàn hơn logic hiện tại rất nhiều.

---

# 4. `compatible_reports` và `expected_value_type` đang không được dùng

Bạn đã khai báo:

```python
compatible_reports
expected_value_type
```

nhưng hàm:

```python
evaluate_ontology_match(
    question_text,
    row_label,
)
```

không sử dụng hai trường này.

Vì vậy hiện tại:

```python
compatible_reports=("income_statement",)
```

không có tác dụng thực tế.

Một dòng `"lợi nhuận sau thuế"` trong thuyết minh hoặc bảng vốn chủ sở hữu vẫn có thể được cộng điểm giống dòng trong báo cáo kết quả kinh doanh.

## Nên mở rộng hàm

```python
def evaluate_ontology_match(
    question_text: str,
    row_label: str,
    *,
    report_type: str | None = None,
    candidate_value_type: str | None = None,
) -> float:
```

Sau đó:

```python
if (
    report_type is not None
    and report_type not in entry.compatible_reports
):
    score -= 0.10
```

Với kiểu giá trị:

```python
if (
    candidate_value_type is not None
    and candidate_value_type == entry.expected_value_type
):
    score += 0.05
```

Không nên phạt report type quá mạnh vì nhiều chỉ tiêu còn xuất hiện trong thuyết minh BCTC.

---

# 5. `equity_parent_shareholders` đang gộp nhầm với tổng vốn chủ sở hữu

Entry hiện tại có metric:

```text
equity_parent_shareholders
```

nhưng weak aliases lại gồm:

```python
"von chu so huu"
"vcsh"
"tong von chu so huu"
```

Đây là các khái niệm không luôn giống nhau:

```text
Tổng vốn chủ sở hữu
≠
Vốn chủ sở hữu thuộc cổ đông công ty mẹ
```

Trong báo cáo hợp nhất:

```text
Vốn chủ sở hữu thuộc cổ đông công ty mẹ
+
Lợi ích cổ đông không kiểm soát
```

có thể tạo thành tổng vốn chủ sở hữu.

## Nên tách thành hai metric

```python
MetricOntologyEntry(
    metric_id="total_equity",
    strong_aliases=(
        "tong von chu so huu",
        "von chu so huu",
    ),
    weak_aliases=(
        "vcsh",
    ),
    negative_terms=(
        "von gop",
        "thuoc co dong cong ty me",
        "co dong khong kiem soat",
    ),
    compatible_reports=("balance_sheet",),
)
```

Với `equity_parent_shareholders`, chỉ giữ alias có cụm công ty mẹ:

```python
weak_aliases=(
    "vcsh co dong cong ty me",
    "vcsh thuoc cong ty me",
)
```

Không dùng `"vốn chủ sở hữu"` chung làm weak alias của parent equity.

Điểm này đặc biệt quan trọng khi tính ROE.

---

# 6. `net_revenue` có một weak alias nguy hiểm

Bạn đang cho:

```python
"doanh thu ban hang va cung cap dich vu"
```

là weak alias của `net_revenue`.

Nhưng trong báo cáo kết quả kinh doanh thường có:

```text
Doanh thu bán hàng và cung cấp dịch vụ
- Các khoản giảm trừ doanh thu
= Doanh thu thuần
```

Do đó:

```text
Doanh thu bán hàng và cung cấp dịch vụ
```

có thể là gross revenue, không phải net revenue.

## Nên làm

Chuyển alias này sang metric riêng:

```text
gross_revenue
```

hoặc giảm mức tin cậy xuống rất thấp.

Không nên cộng `+0.15` cho nó như một alias bình thường của doanh thu thuần.

---

# 7. `borrowings_total` đang gộp tổng và thành phần

Weak aliases hiện có:

```python
"vay ngan han"
"vay dai han"
```

Nhưng từng dòng này có thể chỉ là một phần của tổng vay.

Nếu câu hỏi hỏi:

```text
Tổng nợ vay là bao nhiêu?
```

schema linker có thể chọn riêng:

```text
Vay ngắn hạn
```

và coi đó là tổng.

## Nên tách

```text
borrowings_total
short_term_borrowings
long_term_borrowings
```

Nếu không có dòng tổng, calculation planner mới quyết định:

```text
borrowings_total =
short_term_borrowings + long_term_borrowings
```

Ontology không nên giả định một thành phần là tổng.

---

# 8. `total_assets` có weak alias quá rộng

Hiện tại:

```python
weak_aliases=(
    "tai san",
    "cong tai san",
)
```

`"tai san"` có thể khớp:

- Tài sản vô hình.
- Tài sản thuế hoãn lại.
- Bất động sản đầu tư.
- Tài sản khác.
- Tài sản tài chính.

Dù đã có một số negative term, vẫn còn nhiều false positive.

## Nên làm

Bỏ:

```python
"tai san"
```

khỏi weak aliases hoặc giảm bonus xuống rất thấp.

Giữ:

```python
"tong tai san"
"tong cong tai san"
"cong tai san"
```

---

# 9. Matcher đang dùng substring đơn giản

Hàm hiện tại:

```python
if alias in text:
```

dễ sinh false positive, đặc biệt với các term ngắn:

```text
no
quy
lnst
vcsh
```

`"no"` trong `owner_contributed_capital.negative_terms` đặc biệt rộng.

## Nên match theo token phrase

```python
def _contains_phrase(
    text_tokens: tuple[str, ...],
    phrase_tokens: tuple[str, ...],
) -> bool:
    phrase_len = len(phrase_tokens)

    for index in range(
        len(text_tokens) - phrase_len + 1
    ):
        if (
            text_tokens[index:index + phrase_len]
            == phrase_tokens
        ):
            return True

    return False
```

Hoặc tối thiểu thêm biên khoảng trắng:

```python
padded_text = f" {text} "
padded_alias = f" {alias} "

return padded_alias in padded_text
```

---

# 10. Điểm `+0.35`, `+0.15`, `-0.40` có thể quá mạnh

Nếu base score nằm trong khoảng `0–1`, ontology adjustment:

```text
+0.35
-0.40
```

là rất lớn.

Nó có thể khiến:

- Alias override retrieval score.
- Alias override period score.
- OCR false match nhảy thẳng lên top-1.
- Negative term loại bỏ ứng viên đúng.

Với lần A4 đầu tiên, nên bảo thủ hơn:

```python
STRONG_BONUS = 0.18
WEAK_BONUS = 0.07
NEGATIVE_PENALTY = 0.20
```

Sau đó hiệu chỉnh trên local trace/dev.

Không nên để ontology trở thành yếu tố quyết định duy nhất.

---

# 11. Hàm nên trả kết quả có giải thích

Hiện tại hàm chỉ trả:

```python
float
```

Điều này khó debug.

Nên trả một object có cấu trúc:

```python
@dataclass(frozen=True, slots=True)
class OntologyMatch:
    score_adjustment: float
    metric_id: str | None
    match_type: str | None
    matched_alias: str | None
    matched_negative_term: str | None
```

Ví dụ log:

```json
{
  "metric_id": "net_revenue",
  "match_type": "strong",
  "matched_alias": "doanh thu thuan",
  "score_adjustment": 0.18
}
```

Như vậy mới biết A4 thay đổi top-1 vì lý do gì.

---

# 12. Những việc bắt buộc sửa trước khi chạy leaderboard

## P0 — Phải sửa

1. Xóa negative term `"thue"` khỏi `borrowings_total`.
2. Không `return -0.40` ngay khi gặp entry đầu tiên.
3. Cho phép positive match của một metric thắng negative match của metric khác.
4. Tách `total_equity` khỏi `equity_parent_shareholders`.
5. Không coi `vay ngắn hạn/dài hạn` trực tiếp là tổng vay.

## P1 — Nên sửa

6. Bỏ weak alias `"tai san"` quá rộng.
7. Tách gross revenue khỏi net revenue.
8. Dùng phrase/token matching thay substring.
9. Sử dụng `compatible_reports`.
10. Giảm biên độ bonus/penalty.

## P2 — Có thể bổ sung sau

11. Thêm nhiều metric hơn.
12. Dùng `expected_value_type`.
13. Trả structured result để logging.
14. Xây test tự động.

---

# 13. Bộ test tối thiểu trước khi nộp

```python
def test_borrowings_not_penalized():
    assert evaluate_ontology_match(
        "Tổng vay và nợ thuê tài chính",
        "Tổng vay và nợ thuê tài chính",
    ) > 0


def test_debt_equity_question_accepts_liabilities():
    assert evaluate_ontology_match(
        "Tỷ lệ nợ phải trả trên vốn chủ sở hữu",
        "Tổng nợ phải trả",
    ) > 0


def test_multi_revenue_question_accepts_financial_revenue():
    assert evaluate_ontology_match(
        "Chênh lệch doanh thu thuần và doanh thu tài chính",
        "Doanh thu hoạt động tài chính",
    ) > 0


def test_parent_equity_not_equal_total_equity():
    parent_score = evaluate_ontology_match(
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
    )

    total_score = evaluate_ontology_match(
        "Vốn chủ sở hữu thuộc cổ đông công ty mẹ",
        "Tổng vốn chủ sở hữu",
    )

    assert parent_score > total_score


def test_net_revenue_rejects_financial_revenue():
    assert evaluate_ontology_match(
        "Doanh thu thuần",
        "Doanh thu hoạt động tài chính",
    ) < 0
```

---

# Quyết định cuối

```text
A4 hiện tại: chưa an toàn để nộp
A4 sau khi sửa P0: có thể chạy ablation
A4 sau P0 + P1: đủ tốt làm baseline ontology
```

Đặc biệt:

> **Không thêm A5 vào lúc này.**

Hãy sửa A4, chạy riêng A4 trên baseline A1+A2+A3, rồi mới cân nhắc candidate beam.
