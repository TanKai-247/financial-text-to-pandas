# Tóm tắt đề bài cuộc thi Financial Table Retrieval & Text-to-Pandas Query Generation

## 1. Bối cảnh

Nhà đầu tư, chuyên viên phân tích và doanh nghiệp tại Việt Nam thường phải mất nhiều thời gian để tra cứu thủ công các chỉ số tài chính như:

- Doanh thu
- Lợi nhuận
- ROE
- ROA
- Tỷ lệ nợ/vốn chủ sở hữu
- Tăng trưởng theo giai đoạn
- Các chỉ số tài chính dẫn xuất khác

Các số liệu này nằm rải rác trong nhiều Báo cáo tài chính (BCTC) của các công ty niêm yết qua nhiều năm.

Cuộc thi hướng tới xây dựng một trợ lý AI có khả năng tự động tra cứu, tổng hợp và tính toán các chỉ số tài chính trực tiếp từ dữ liệu BCTC gốc.

---

## 2. Bài toán chính

Cuộc thi gồm hai nhiệm vụ cốt lõi:

### 2.1. Truy hồi bảng dữ liệu — Table Retrieval

Cho:

- Tập câu hỏi tài chính bằng ngôn ngữ tự nhiên tiếng Việt.
- Kho BCTC gồm nhiều công ty, nhiều năm và nhiều loại bảng.

Mỗi BCTC có thể bao gồm:

- Bảng cân đối kế toán
- Báo cáo kết quả kinh doanh
- Báo cáo lưu chuyển tiền tệ
- Thuyết minh báo cáo tài chính
- Các bảng dữ liệu tài chính liên quan khác

Hệ thống phải xác định đúng bảng hoặc tập hợp các bảng có chứa một phần hoặc toàn bộ dữ liệu cần thiết để trả lời câu hỏi.

Một bảng được coi là **liên quan** nếu bảng đó chứa số liệu cần thiết để trực tiếp trả lời hoặc tính ra câu trả lời.

Hệ thống cần xác định chính xác:

- Công ty
- Năm/kỳ báo cáo
- Báo cáo
- Bảng dữ liệu
- Vị trí của dữ liệu liên quan

---

### 2.2. Sinh truy vấn Pandas — Text-to-Pandas

Sau khi truy hồi được các bảng liên quan, hệ thống phải sinh câu lệnh Pandas có thể thực thi để:

- Truy xuất đúng dữ liệu
- Thực hiện các phép tính cần thiết
- Trả về đúng kết quả cho câu hỏi tài chính

Code Pandas phải:

- Chạy được
- Đúng schema dữ liệu
- Đúng logic tài chính
- Đúng công ty
- Đúng năm/kỳ báo cáo
- Đúng đơn vị
- Trả về đúng số liệu

Mục tiêu không chỉ là trả lời đúng mà còn phải đảm bảo kết quả có thể kiểm chứng và tái lập bằng code.

---

## 3. Các dạng câu hỏi hệ thống cần xử lý

Hệ thống phải có khả năng hiểu các câu hỏi tài chính bằng tiếng Việt, bao gồm:

- Tra cứu trực tiếp một chỉ tiêu tài chính
- So sánh nhiều công ty
- So sánh nhiều năm
- Tính tăng trưởng theo thời gian
- Tính các chỉ số dẫn xuất như ROE, ROA, tỷ lệ nợ/vốn chủ sở hữu
- Tổng hợp dữ liệu từ nhiều bảng hoặc nhiều kỳ báo cáo
- Thực hiện các phép tính tài chính dựa trên dữ liệu BCTC

---

## 4. Mục tiêu cuộc thi

### 4.1. Truy hồi dữ liệu chính xác

Hệ thống phải:

- Xác định đúng công ty
- Xác định đúng năm/kỳ
- Xác định đúng bảng chứa số liệu cần thiết
- Truy xuất chính xác vị trí dữ liệu từ kho BCTC
- Ưu tiên độ chính xác của retrieval và grounding trên dữ liệu dạng bảng

---

### 4.2. Hiểu truy vấn tài chính bằng tiếng Việt

Hệ thống phải:

- Hiểu thuật ngữ tài chính tiếng Việt
- Hiểu ý định của câu hỏi
- Xử lý câu hỏi nhiều công ty
- Xử lý câu hỏi nhiều năm
- Xử lý các chỉ số tài chính dẫn xuất
- Hiểu logic và công thức tính toán cần thiết

---

### 4.3. Sinh Pandas và tính toán chính xác

Hệ thống phải:

- Sinh code Pandas chạy được
- Sử dụng đúng schema dữ liệu
- Thực hiện đúng phép tính
- Trả về đúng số liệu
- Đảm bảo đúng đơn vị
- Đảm bảo đúng kỳ báo cáo được hỏi

---

### 4.4. Dẫn nguồn minh bạch

Kết quả cần có khả năng dẫn nguồn về dữ liệu gốc, bao gồm:

- Công ty
- Năm
- Tên báo cáo
- Tên bảng
- Vị trí trong tài liệu như trang hoặc mục

Mục tiêu là giúp người dùng có thể kiểm chứng được số liệu và hạn chế các câu trả lời không có căn cứ.

---

### 4.5. Kiểm soát nội dung sai lệch

Hệ thống cần:

- Hạn chế hallucination
- Không tự bịa số liệu
- Không bịa bảng dữ liệu
- Không bịa nguồn tham chiếu
- Chỉ trả lời dựa trên dữ liệu thực tế được cung cấp hoặc truy hồi
- Tăng độ tin cậy và khả năng kiểm chứng của kết quả

---

## 5. Yêu cầu về grounding và khả năng tái lập

Một câu trả lời tốt không chỉ cần đúng kết quả cuối cùng mà còn phải có thể truy ngược về:

1. Kết quả trả lời
2. Phép tính đã sử dụng
3. Các giá trị đầu vào
4. Dòng/cột chứa các giá trị đó
5. Bảng dữ liệu
6. Báo cáo tài chính gốc

Do đó, hệ thống phải đảm bảo dữ liệu được sử dụng có nguồn gốc rõ ràng và kết quả có thể được thực thi lại bằng Pandas.

---

## 6. Quy định về dữ liệu bên ngoài

Người tham gia được phép sử dụng dữ liệu từ các nguồn bên ngoài.

Tuy nhiên:

- Phải trích dẫn rõ nguồn
- Phải cung cấp đầy đủ thông tin về nguồn gốc dữ liệu
- Ban tổ chức phải có khả năng kiểm tra và xác minh khi cần

---

## 7. Quy định về mô hình ngôn ngữ

Người tham gia được phép sử dụng các mô hình ngôn ngữ huấn luyện trước và các LLM có mô hình/dữ liệu huấn luyện được công khai, ví dụ các mô hình được phát hành trên Hugging Face hoặc nền tảng tương tự.

### Không được phép

Không được sử dụng các LLM đóng, ví dụ:

- GPT-4o
- Gemini
- Các mô hình đóng tương tự

### Giới hạn mô hình

Mô hình sử dụng phải đồng thời đáp ứng:

- Được phát hành trước ngày **01/06/2026** theo giờ Việt Nam
- Kích thước **không vượt quá 14B tham số**

### Yêu cầu tái lập

Trong bài báo hoặc báo cáo kỹ thuật, đội thi phải cung cấp thông tin về cách lấy mô hình để Ban tổ chức có thể tái lập kết quả.

---

## 8. Các mốc thời gian

- **01/08/2026:** Mở hệ thống nộp bài cho Public Test
- **31/08/2026, 23:59:** Hạn chót Public Test
- **01/09/2026:** Mở hệ thống nộp bài cho Private Test
- **03/09/2026, 23:59:** Hạn chót Private Test
- **06/09/2026:** Công bố kết quả chung cuộc

Tất cả thời hạn tính theo giờ Việt Nam, **UTC+07:00**.

---

## 9. Tóm tắt ngắn gọn

Đầu vào:

**Câu hỏi tài chính bằng tiếng Việt + kho Báo cáo tài chính**

Hệ thống cần thực hiện:

**Hiểu câu hỏi → tìm đúng bảng dữ liệu → xác định số liệu cần dùng → sinh và thực thi Pandas → trả về kết quả chính xác → dẫn nguồn về BCTC gốc**

Hai nhiệm vụ trọng tâm của cuộc thi là:

1. **Financial Table Retrieval**
2. **Text-to-Pandas Query Generation**

Tiêu chí quan trọng gồm:

- Retrieval chính xác
- Hiểu đúng truy vấn tài chính
- Sinh Pandas đúng
- Tính toán đúng
- Dẫn nguồn minh bạch
- Hạn chế hallucination
- Đảm bảo khả năng kiểm chứng và tái lập
