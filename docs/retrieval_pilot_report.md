# Báo cáo pilot đánh giá truy hồi

## Phạm vi

Pilot này dùng 20 câu đã được đọc và gắn nhãn thủ công từ tập development, cộng với
1 câu bị loại có giải thích. 129 câu còn lại tiếp tục ở trạng thái `pending`; chúng
không tham gia tính điểm.

Phân bố 20 câu được chấm:

- 10 câu `lookup`
- 7 câu `ratio`
- 1 câu `difference`
- 1 câu `growth_rate`
- 1 câu `sum`

Nhãn ưu tiên báo cáo đúng năm và đúng phạm vi. Số so sánh trong báo cáo năm sau chỉ
được dùng khi nguồn đúng năm không có hoặc không đủ rõ. Một câu có thể cần nhiều
bảng, nhiều báo cáo và nhiều dòng; Recall được tính trên toàn bộ tập bằng chứng đó.

## Artifact

- Quyết định gắn nhãn: `data/development/pilot_review.csv`
- Tập nhãn đã kiểm tra với corpus: `data/development/retrieval_annotations_pilot.json`
- Kết quả grader: `data/development/retrieval_evaluation_pilot.json`

## Kết quả baseline

| Tầng | MRR | Recall@1 | Recall@3/5 | Recall@10 | Recall@20/30 |
|---|---:|---:|---:|---:|---:|
| Report | 0.731 | 0.483 | R@3 0.850; R@5 0.958 | - | - |
| Table | 0.567 | 0.250 | R@5 0.833 | 0.883 | R@20 0.883 |
| Row | 0.492 | 0.317 | R@5 0.650 | 0.700 | R@30 0.833 |

Độ trễ CPU/SQLite của lần chạy xác nhận: mean 735.3 ms, p50 728.9 ms, p95 952.1 ms
trên 20 câu.

Đây là pilot nhỏ để bắt lỗi thiết kế và tạo mốc hồi quy, chưa phải ước lượng cuối
cùng cho toàn bộ test set.

## Các lỗi có tính hệ thống

1. **Thiếu prior cho loại báo cáo/bảng.** Q152 hỏi tổng tài sản hợp nhất nhưng bảng
   cân đối đúng (`SGB ...|table_4`) không lọt top-20, trong khi nhiều thuyết minh có
   cụm từ tương tự được xếp cao hơn.
2. **Không bảo đảm đủ bằng chứng cho phép tính nhiều thành phần.** Q672 tìm được
   chi phí trả trước dài hạn nhưng bỏ sót phần ngắn hạn nằm ở bảng cân đối liền trước.
3. **Row ranking mất ngữ cảnh cha.** Q720 có nhãn dòng chung như `Số dư cuối năm`;
   nếu không kế thừa tiêu đề `Giá trị còn lại của TSCĐ vô hình`, cả hai gold row đều
   rớt khỏi top-30.
4. **Ngân sách report dùng chung làm mất công ty thứ hai.** Q801 lấy được VJC nhưng
   báo cáo riêng VSC đúng năm không lọt top-5 report.
5. **Ngân sách report dùng chung làm thiếu một năm.** Q843 lấy được 2020 và 2022
   nhưng bỏ sót báo cáo 2024, dù câu hỏi cần cộng cả ba năm.
6. **Top-1 còn yếu.** Table Recall@1 chỉ 0.250 và Row Recall@1 chỉ 0.317; chỉ tăng
   `top_k` sẽ làm context lớn hơn nhưng chưa giải quyết thứ tự bằng chứng.

## Bước lớn được đề xuất tiếp theo

Xây **coverage-aware evidence planner** trước neural reranker:

1. Tách câu hỏi thành các ô bắt buộc `(ticker, year, scope, metric)`.
2. Cấp quota report/table riêng cho từng ticker và từng năm thay vì một top-k chung.
3. Thêm prior cho loại bảng (bảng cân đối, kết quả kinh doanh, lưu chuyển tiền tệ,
   thuyết minh) dựa trên metric alias.
4. Mở rộng bảng liền kề khi một phép tính cần tử số/mẫu số hoặc bảng bị tách trang.
5. Khi xếp hạng dòng, ghép row label với tiêu đề bảng, section header và các dòng
   cha để xử lý nhãn chung như `Số dư cuối năm`.

Bước này vẫn chạy CPU. GPU chỉ đáng cân nhắc sau khi planner đã bảo đảm coverage,
khi huấn luyện hoặc chạy cross-encoder reranker trên một tập ứng viên nhỏ.

## Kết quả sau coverage-aware planner

Hai mốc evidence planning và multi-table calculation planning đã được triển khai. Trên
cùng 20 câu pilot:

| Chỉ tiêu coverage đầy đủ | Baseline cũ | Planner mới |
|---|---:|---:|
| Report recall | Recall@5 0.958 | 1.000 |
| Table recall | Recall@20 0.883 | 1.000 |
| Row recall | Recall@30 0.833 | 0.900 |
| Câu có đủ toàn bộ gold table | chưa đo | 20/20 |
| Câu tạo được direct calculation plan | chưa có | 20/20 |

Planner mới dùng quota theo từng slot và nhiều ứng viên hơn nên hai cột không phải phép
so sánh cùng ngân sách tuyệt đối. Độ trễ trung bình tăng từ khoảng 0,74 giây lên 1,50
giây/câu; đổi lại các ca thiếu công ty, thiếu năm và bảng tách trang trong pilot đã được
phủ đầy đủ.

## Chạy lại

```powershell
python -m finpandas apply-annotation-review `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --annotations data/development/retrieval_annotations.json `
  --review data/development/pilot_review.csv `
  --output data/development/retrieval_annotations_pilot.json

python -m finpandas evaluate-retrieval `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --annotations data/development/retrieval_annotations_pilot.json `
  --output data/development/retrieval_evaluation_pilot.json
```
