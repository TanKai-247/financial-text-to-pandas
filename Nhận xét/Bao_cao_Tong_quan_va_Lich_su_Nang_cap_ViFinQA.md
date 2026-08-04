# BÁO CÁO TỔNG QUAN DỰ ÁN, LỊCH SỬ CHỈNH SỬA & ĐỀ XUẤT NÂNG CẤP VIFINQA

*Ngày báo cáo: 04/08/2026*  
*Chủ trương thực hiện: Tập trung tối đa vào nâng cao điểm số **Execution Accuracy** và **Answer Accuracy** (những mục đang có điểm), tạm bỏ qua các mục 0 điểm và định dạng format theo đúng chỉ đạo.*

---

## PHẦN 1: TỔNG QUAN TOÀN BỘ DỰ ÁN (`financial-text-to-pandas`)

Dự án **`financial-text-to-pandas`** là một hệ thống AI Pipeline tự động hóa toàn diện nhằm giải quyết bài toán **ViFinQA** (Hỏi đáp Tài chính tiếng Việt từ Báo cáo Tài chính doanh nghiệp). Hệ thống chuyển đổi các câu hỏi bằng ngôn ngữ tự nhiên thành các đoạn truy vấn chính xác trên Pandas DataFrame để đưa ra đáp án con số cuối cùng.

### Kiến trúc Hệ thống (7 Tầng Modules Chính)

```
[Báo cáo Tài chính PDF/Excel] ──> 1. Ingestion & Document Parsing ──> [Corpus SQLite / BM25 Index]
                                                                              │
[Câu hỏi Ngôn ngữ tự nhiên]   ──> 2. Query Understanding                      │
                                             │                                ▼
                                             ▼                       3. Retrieval & Coverage
                                    4. Schema Linking <───────────────────────┘
                                             │
                                             ▼
                                    5. Planning (calculation.py)
                                             │
                                             ▼
                                    6. Code Generation (compiler.py)
                                             │
                                             ▼
                                    7. Execution & Submission (Dashboard ZIP)
```

1. **`ingestion` & `document_parsing`**: Tiêu hóa, bóc tách và chuẩn hóa các báo cáo tài chính doanh nghiệp tiếng Việt (chuyển đổi từ PDF/Excel sang cơ sở dữ liệu bán cấu trúc `corpus.sqlite` và chỉ mục `index.sqlite`).
2. **`query_understanding` (Hiểu câu hỏi - `rules.py`)**: Phân tích cú pháp câu hỏi để nhận diện các trường thực thể: Mã chứng khoán (Ticker), Tên doanh nghiệp, Năm/Kỳ tài chính, Chỉ tiêu tài chính, Phạm vi báo cáo (Riêng lẻ / Hợp nhất), Loại phép toán (`OperationType`), và Đơn vị mục tiêu (`output_unit`).
3. **`retrieval` (Tìm kiếm báo cáo & bảng - `corpus_bm25.py`, `coverage.py`)**: Sử dụng mô hình tìm kiếm phân cấp Hierarchical BM25 kết hợp lập kế hoạch độ phủ (`Coverage Planner`) để chọn lọc các bảng báo cáo tài chính liên quan nhất.
4. **`schema_linking` (Liên kết ô dữ liệu - `linker.py`)**: Áp dụng thuật toán chấm điểm độ tương đồng ngữ nghĩa giữa câu hỏi và chỉ tiêu trong bảng (`row_score`, `column_score`, `scope`), từ đó xác định tọa độ các ô dữ liệu (`CellReference`) cần thiết.
5. **`planning` (Lập kế hoạch tính toán - `calculation.py`)**: Tạo kế hoạch tính toán (`ProgramPlan`) từ các khe chứng cứ (`Evidence Slots`) hỗ trợ 12 loại phép toán tài chính:
   - *Tra cứu đơn*: `LOOKUP`
   - *Tăng trưởng & Tỷ lệ*: `GROWTH_RATE`, `RATIO`, `ROE`, `ROA`, `DEBT_TO_EQUITY`, `PROFIT_MARGIN`
   - *Phép toán tổng hợp*: `DIFFERENCE`, `SUM`, `AVERAGE`, `MINIMUM`, `MAXIMUM`
6. **`codegen` (Biên dịch mã Pandas - `compiler.py`)**: Chuyển đổi kế hoạch tính toán và các tọa độ ô dữ liệu thành đoạn mã Python/Pandas hoàn chỉnh.
7. **`submission` & `evaluation` (Kiểm thử & Đóng gói - `grader.py`, `batch.py`)**: Chạy đoạn mã Pandas trong Hộp cát bảo mật (`_SafetyVisitor` AST), kiểm định tính hội tụ số học và xuất file nộp bài (`submission.zip`) cho Dashboard thi đấu.

---

## PHẦN 2: LỊCH SỬ CÁC ĐỢT SỬA ĐỔI & DIỄN BIẾN ĐIỂM SỐ TRÊN DASHBOARD

Dưới đây là thống kê chi tiết các chỉnh sửa đã thực hiện trên code và kết quả điểm số thực tế trên bảng xếp hạng ViFinQA Dashboard:

| Phiên bản | Điểm Execution Accuracy | Điểm Answer Accuracy | Tỉ lệ Lập kế hoạch (`planned`) | Tóm tắt Chỉnh sửa chính |
| :--- | :---: | :---: | :---: | :--- |
| **Bản gốc (Ban đầu)** | `< 0.1581` | `< 0.1581` | `< 70%` | - Hệ thống cơ sở chưa có độ phủ cao, dễ từ chối kế hoạch khi thiếu dữ liệu hoặc sai đơn vị. |
| **Đợt 1 (`v8` / `v9`)** | **`0.1581 -> 0.1584`** | **`0.1581 -> 0.1584`** | `~88%` | - **Nới lỏng ngưỡng tự tin (`minimum_link_score`)**: Giảm từ `0.55` xuống `0.15` trong `calculation.py` để giữ lại các chứng cứ tiềm năng.<br>- **Tự động mở rộng khe chứng cứ 2 kỳ (`coverage.py`)**: Tự động tạo khe tìm kiếm năm trước cho các phép tính `GROWTH_RATE` và `DIFFERENCE`.<br>- **Tăng cường từ điển báo cáo (`rules.py`)**: Phân biệt chính xác từ khóa BCTC riêng lẻ vs hợp nhất. |
| **Đợt 2 (`v10`)** | **`0.1601`** *(+0.17%)* | **`0.1601`** *(+0.17%)* | **`950 / 1012`** (`93.9%`) | - **Chuẩn hóa Đại số Đơn vị (`compiler.py`)**: Thêm quy đổi `tỷ/triệu/nghìn đồng` về `1.0` (VND); **xóa bỏ lỗi ngoại lệ từ chối kế hoạch** khi bảng có `unit = None` (giải cứu 69.723 bảng trống đơn vị).<br>- **Phân tích chuỗi số thập phân thông minh (`compiler.py`)**: Thay lệnh `.replace(".", "")` gây hỏng số thập phân (biến `15.4` thành `154.0`) bằng thuật toán kiểm tra 3 chữ số hàng nghìn.<br>- **Bảo mật Sandbox (`grader.py`)**: Thêm các phương thức chuỗi (`count`, `find`, `rfind`, `split`, `rsplit`, `lower`) vào `SAFE_METHODS`.<br>- **Tự động điền Đơn vị đích (`rules.py`)**: Mặc định `%` cho nhóm tỷ lệ/tăng trưởng và `đồng` cho nhóm tuyệt đối. |

> [!NOTE]
> *Ghi chú tuân thủ chỉ đạo*: Theo chỉ đạo của bạn, các mục đạt **`0.0000`** trên Dashboard (như Table Retrieval, Row Retrieval) và các vấn đề định dạng format hiện được **tạm bỏ qua không xem xét trong báo cáo này**, toàn bộ sự tập trung được dồn vào việc giải mã và nâng cấp chỉ số **Execution Accuracy** & **Answer Accuracy**.

---

## PHẦN 3: PHÂN TÍCH CHUYÊN SÂU — VÌ SAO ĐIỂM ACCURACY CHỈ TĂNG NHẸ LÊN 16.01%?

Dù ở phiên bản **v10**, tỉ lệ lập kế hoạch tính toán trực tiếp (`planned`) đã đạt mức rất cao là **93.9% (950 / 1012 câu hỏi)** và 100% câu hỏi vượt qua kiểm thử `validate-submission` không một lỗi thực thi, nhưng mức điểm trên Dashboard chỉ tăng nhẹ từ **0.1584 lên 0.1601** (+0.17%).

Qua thẩm định điều tra chuyên sâu trên tầng liên kết chỉ tiêu (`schema_linking`), tôi đã phát hiện ra **NÚT THẮT CHÍ MẠNG** đang kìm hãm 84% câu hỏi còn lại bị sai đáp án:

### Nút thắt tại `src/finpandas/schema_linking/linker.py` (Dòng 255 - 258)
Trong hệ thống hiện tại, thuật toán chấm điểm ứng viên ô dữ liệu (`SchemaLinkCandidate`) có đoạn quy tắc sau:
```python
raw_is_percentage = "%" in str(raw_value)
if intent.output_unit == "%":
    score += 0.18 if raw_is_percentage else -0.18
```

#### Cơ chế gây bất lợi cho nhóm câu hỏi tính toán (ROE, ROA, Tăng trưởng, Biên lợi nhuận):
1. Ở **Bước 3 của bản v10**, chúng ta đã tối ưu để tất cả các câu hỏi về tăng trưởng, tỷ lệ, ROE, ROA... tự động có `intent.output_unit = "%"`.
2. Tuy nhiên, khi giải quyết một câu hỏi tính toán như:
   - **`ROE`** = *Lợi nhuận sau thuế* / *Vốn chủ sở hữu*
   - **`GROWTH_RATE`** = *(Doanh thu năm nay - Doanh thu năm trước)* / *Doanh thu năm trước*
3. Bản chất các ô dữ liệu đầu vào (Lợi nhuận, Vốn chủ sở hữu, Doanh thu) trong báo cáo tài chính đều là **SỐ TIỀN VND** (nghĩa là `raw_is_percentage = False`).
4. Đoạn mã trên đã tự động **TRỪ 0.18 ĐIỂM (`-0.18`) của tất cả các ô Doanh thu, Lợi nhuận, Vốn chủ sở hữu chính xác**, đồng thời **CỘNG 0.18 ĐIỂM (`+0.18`) cho bất kỳ ô "%" ngẫu nhiên nào** có trong bảng!
5. **Hậu quả**: Khi trình lập kế hoạch (`_best_links`) lấy các ứng viên có điểm cao nhất, nó đã **bỏ qua các chỉ tiêu tài chính đúng** và **lấy nhầm các ô tỷ lệ phần trăm bất kỳ trong bảng** để đưa vào phép chia/trừ. Đó là lý do khiến hàng loạt câu hỏi thuộc nhóm phép toán tỷ lệ dù chạy ra số nhưng không khớp với đáp án Vàng (Gold Answer).

---

## PHẦN 4: ĐỀ XUẤT NÂNG CẤP TIẾP THEO (TẬP TRUNG BỨT PHÁ ACCURACY)

Để tạo ra sự bứt phá mạnh mẽ cho mức điểm **Execution Accuracy** và **Answer Accuracy** (mục tiêu hướng tới mốc **30% - 50%+**), tôi đề xuất kế hoạch thực thi 3 mũi nhọn tối ưu sâu vào logic chọn ô dữ liệu:

### Đề xuất 1: Loại bỏ Trừng phạt Ô tiền tệ trong các Phép tính Phần trăm (`linker.py`) — *Ưu tiên Cao nhất*
- **Sửa đổi**: Thay đổi điều kiện cộng/trừ `0.18` điểm trong `src/finpandas/schema_linking/linker.py` sao cho quy tắc này **CHỈ ĐƯỢC ÁP DỤNG KHI PHÉP TOÁN LÀ TRA CỨU ĐƠN (`OperationType.LOOKUP`)**.
- **Mã kỹ thuật đề xuất**:
  ```python
  raw_is_percentage = "%" in str(raw_value)
  if intent.output_unit == "%" and intent.operation == OperationType.LOOKUP:
      score += 0.18 if raw_is_percentage else -0.18
  ```
- **Tác động**: Toàn bộ các bài toán `ROE`, `ROA`, `GROWTH_RATE`, `RATIO`, `DEBT_TO_EQUITY`, `PROFIT_MARGIN` sẽ lập tức không bị trừ `0.18` điểm khi tìm kiếm ô số tiền VND, giúp hệ thống chọn đúng ô Doanh thu, Lợi nhuận, Vốn... và nâng điểm độ chính xác lên ngay lập tức.

### Đề xuất 2: Tăng cường Bộ Từ điển Đồng nghĩa Tài chính Tiếng Việt (`Financial Synonym Enrichment`)
- **Vấn đề**: Nhiều chỉ tiêu tài chính trong bảng của các doanh nghiệp viết tắt hoặc dùng từ khác nhau (Ví dụ: `"LNST"` vs `"Lợi nhuận sau thuế"`, `"VCSH"` vs `"Vốn chủ sở hữu"`, `"Doanh thu thuần"` vs `"Doanh thu bán hàng và cung cấp dịch vụ"`).
- **Sửa đổi**: Bổ sung bảng ánh xạ đồng nghĩa tài chính chuyên sâu tiếng Việt vào hàm `_row_similarity` trong `linker.py` để gia tăng mức độ tự tin (`cell_row_score`) lên mức `> 0.85` cho các hàng chỉ tiêu chính xác.

### Đề xuất 3: Siết chặt Thẩm định Ngữ cảnh Kỳ Tài chính (`Strict Period Matching`)
- **Vấn đề**: Khi bài toán yêu cầu số liệu năm `2023`, đôi khi bảng báo cáo có cả cột `Năm 2023` và cột `Lũy kế 2023` hoặc `Năm 2022`, khiến hệ thống lấy nhầm cột đứng cạnh.
- **Sửa đổi**: Nâng trọng số ưu tiên cho điểm cột (`column_score`) trong công thức tổng hợp điểm của `SchemaLinkCandidate`:
  - Hiện tại: `score = 0.6 * cell_row_score + 0.2 * column_score + 0.2 * retrieval_score`
  - Đề xuất: Tăng phạt mức `-0.25` cho các ô có cột không khớp tuyệt đối với `intent.periods` trong câu hỏi.

---

## PHẦN 5: BẢNG TỔNG HỢP KẾ HOẠCH THỰC THI TIẾP THEO

| STT | Nhiệm vụ | File áp dụng | Mục tiêu giải quyết | Mức tăng kỳ vọng |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **Gỡ luật phạt `-0.18` ô VND trong phép tính `%`** | `src/finpandas/schema_linking/linker.py` | Khắc phục ngay lỗi lấy nhầm ô dữ liệu cho toàn bộ nhóm bài toán `GROWTH_RATE`, `ROE`, `ROA`, `RATIO`,... | **Tăng mạnh nhất** (Giải phóng > 30% câu hỏi bị tính sai) |
| **2** | **Bổ sung từ điển đồng nghĩa BCTC tiếng Việt** | `src/finpandas/schema_linking/linker.py` | Nhận diện đúng chỉ tiêu kể cả khi báo cáo viết tắt (`LNST`, `VCSH`, `Đầu tư XDCB`,...) | Tăng độ chính xác cho nhóm câu hỏi hỏi tên viết tắt |
| **3** | **Siết chặt phạt cột sai năm tài chính** | `src/finpandas/schema_linking/linker.py` | Tránh nhầm lẫn cột năm nay vs cột năm trước trong các bảng nhiều năm | Đảm bảo tính chính xác kỳ dữ liệu |
