# TỔNG HỢP BẰNG CHỨNG GỐC CHI TIẾT & EVIDENCE SLOT PLANNER — DEV SET 40 CÂU (STEP 4)
## Hồ sơ Kiểm chứng Báo cáo Tài chính Gốc, Trích xuất Bảng từ AI & Kiểm soát Slot

Tài liệu này tổng hợp đầy đủ 12 trường thông tin kiểm chứng và các thông số quản trị Evidence Slots theo 3 nhóm phân loại: `EVIDENCE_COMPLETE` (8 câu), `EVIDENCE_PARTIAL` (19 câu), và `EVIDENCE_INSUFFICIENT` (13 câu).

---

### Câu 13 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Tiền và các khoản tương đương tiền của công ty mẹ Tổng Công ty cổ phần Bia - Rượu - Nước giải khát Sài Gòn (SAB) vào cuối năm 2016 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `sum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `SAB` | Năm: `['2016']` | Scope: `separate`
4. **Primary candidate**: `SAB_financial_statements_2017_separate`
5. **Alternative candidates**: `SAB_financial_statements_2016_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: separate
candidate_documents_requested:
  - SAB_financial_statements_2016_separate
  - SAB_financial_statements_2017_separate
candidate_documents_found:
  - SAB_financial_statements_2017_separate
  - SAB_financial_statements_2016_separate

required_evidence_slots:
  - tien_va_tuong_duong_tien_2016
covered_evidence_slots:
  - tien_va_tuong_duong_tien_2016
missing_evidence_slots:[]

calculation_formula: tien_va_tuong_duong_tien_2016 / 1e9
calculation_inputs:
  tien_va_tuong_duong_tien_2016: 1880612291229

source_raw_value: 1.880.612.291.229
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: 1880.612291229
```

#### Candidate Report: `SAB_financial_statements_2017_separate` (Table ID: `SAB_financial_statements_2017_separate|table_1`)
- **7. Tiêu đề bảng và đơn vị**: `BẢNG CÂN ĐỐI KẾ TOÁN RIÊNG` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Tiền và các khoản tương đương tiền`
- **10. Giá trị AI chọn**: **`1.880.612.291.229`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\SAB\2017\SAB_financial_statements_2017_separate\SAB_financial_statements_2017_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `SAB_financial_statements_2017_separate|table_1` | Trang: `9` | Vị trí trong TXT: `Dòng 328-328`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | TÀI SẢN | Thuyết minh | Tại ngày 31 tháng 12 năm | Tại ngày 31 tháng 12 năm |
| Mã số | TÀI SẢN | Thuyết minh | 2017 VND | 2016 VND(Trình bày lại - Thuyết minh 40) |
| 100 | TÀI SẢN NGẮN HẠN |  | 11.323.011.283.213 | 7.197.862.235.245 |
| 110 | Tiền và các khoản tương đương tiền | 3 | 2.382.294.145.898 | 1.880.612.291.229 |
| 111 | Tiền |  | 262.294.145.898 | 180.612.291.229 |
| 112 | Các khoản tương đương tiền |  | 2.120.000.000.000 | 1.700.000.000.000 |
| 120 | Các khoản đầu tư tài chính ngắn hạn |  | 6.374.000.000.000 | 2.940.000.000.000 |
| 123 | Đầu tư nắm giữ đến ngày đáo hạn | 4(a) | 6.374.000.000.000 | 2.940.000.000.000 |
| 130 | Các khoản phải thu ngắn hạn |  | 2.156.246.766.937 | 1.323.984.478.709 |
| 131 | Phải thu ngắn hạn của khách hàng | 5 | 1.305.092.241.908 | 654.947.891.118 |
| 132 | Trả trước cho người bán ngắn hạn | 6 | 9.564.895.915 | 25.835.999.243 |
| 136 | Phải thu ngắn hạn khác | 7(a) | 867.877.020.095 | 669.487.979.329 |
| 137 | Dự phòng phải thu ngắn hạn khó đòi | 8(a) | (40.787.786.892) | (40.787.786.892) |
| 139 | Tài sản thiếu chờ xử lý | 9 | 14.500.395.911 | 14.500.395.911 |
| 140 | Hàng tồn kho | 10(a) | 388.093.755.215 | 395.709.326.162 |
| 141 | Hàng tồn kho |  | 414.420.214.598 | 410.266.010.507 |
| 149 | Dự phòng giảm giá hàng tồn kho |  | (26.326.459.383) | (14.556.684.345) |
| 150 | Tài sản ngắn hạn khác |  | 22.376.615.163 | 657.556.139.145 |
| 151 | Chi phí trả trước ngắn hạn | 11(a) | 1.491.233.083 | 7.330.467.472 |
| 152 | Thuế GTGT được khấu trừ | 18 | 20.885.169.356 | 9.424.137.131 |
| 153 | Thuế và các khoản khác phải thu Ngân sách Nhà nước | 12, 18 | 212.724 | 640.801.534.542 |

#### Candidate Report: `SAB_financial_statements_2017_separate` (Table ID: `SAB_financial_statements_2017_separate|table_8`)
- **7. Tiêu đề bảng và đơn vị**: `3 TIỀN VÀ CÁC KHOẢN TƯƠNG ĐƯƠNG TIỀN` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Tiền và các khoản tương đương tiền`
- **10. Giá trị AI chọn**: **`1.880.612.291.229`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\SAB\2017\SAB_financial_statements_2017_separate\SAB_financial_statements_2017_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `SAB_financial_statements_2017_separate|table_8` | Trang: `24` | Vị trí trong TXT: `Dòng 815-815`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2017VND | 2016VND |
| Tiền mặt | 402.517.400 | 437.903.500 |
| Tiền gửi ngân hàng (*) | 261.891.628.498 | 180.174.387.729 |
| Các khoản tương đương tiền (**) | 2.120.000.000.000 | 1.700.000.000.000 |
|  | 2.382.294.145.898 | 1.880.612.291.229 |

---

### Câu 55 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Vốn cổ phần của FTS cuối năm 2020 là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `FTS` | Năm: `['2020']` | Scope: `unknown`
4. **Primary candidate**: `FTS_financial_statements_2020`
5. **Alternative candidates**: `FTS_financial_statements_2021`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: separate
candidate_documents_requested:
  - FTS_financial_statements_2020
  - FTS_financial_statements_2021
candidate_documents_found:
  - FTS_financial_statements_2020
  - FTS_financial_statements_2021

required_evidence_slots:
  - von_co_phan_2020
covered_evidence_slots:
  - von_co_phan_2020
missing_evidence_slots:[]

calculation_formula: von_co_phan_2020 / 1e12
calculation_inputs:
  von_co_phan_2020: 1202440510000

source_raw_value: 1.202.440.510.000
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: 1.20244051
```

#### Candidate Report: `FTS_financial_statements_2020` (Table ID: `FTS_financial_statements_2020|table_19`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9`
- **9. Dòng AI chọn**: `1.1. Cổ phiếu phổ thông có quyền biểu quyết`
- **10. Giá trị AI chọn**: **`1.202.440.510.000`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\FTS\2020\FTS_financial_statements_2020\FTS_financial_statements_2020_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `FTS_financial_statements_2020|table_19` | Trang: `17` | Vị trí trong TXT: `Dòng 424-424`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHỈ TIÊU | TM | Số dư đầu năm | Số dư đầu năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số dư cuối năm | Số dư cuối năm |
| CHỈ TIÊU | TM | Năm trước | Năm nay | Năm trước | Năm trước | Năm nay | Năm nay | Năm trước | Năm nay |
| CHỈ TIÊU | TM | Năm trước | Năm nay | Tăng | Giảm | Tăng | Giảm | Năm trước | Năm nay |
| A | B | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| 1. Biến động vốn chủ sở hữu |  |  |  |  |  |  |  |  |  |
| 1. Vốn đầu tư của chủ sở hữu |  | 1.294.815.013.850 | 1.404.118.643.850 | 109.303.630.000 | - | 120.232.980.000 | 120.234.136.200 | 1.404.118.643.850 | 1.404.117.487.650 |
| 1.1. Cổ phiếu phổ thông có quyền biểu quyết |  | 1.093.136.880.000 | 1.202.440.510.000 | 109.303.630.000 |  | 120.232.980.000 |  | 1.202.440.510.000 | 1.322.673.490.000 |
| 1.2. Cổ phiếu ưu đãi |  | - |  |  |  |  |  | - | - |
| 1.3. Thặng dư vốn cổ phần (*) |  | 201.678.133.850 | 201.678.133.850 |  |  |  | 120.234.136.200 | 201.678.133.850 | 81.443.997.650 |
| 1.4.Quyền chọn chuyển đổi trái phiếu - cấu phần vốn |  |  |  |  |  |  |  | - | - |
| 1.5.Vốn khác của chủ sở hữu |  |  |  |  |  |  |  | - | - |
| 2. Cổ phiếu quỹ |  | (3.588.600) | (8.007.450) | (4.418.850) | - | (7.170.700) | (9.136.200) | (8.007.450) | (6.041.950) |
| 3. Quỹ dự trữ vốn điều lệ |  | 57.823.247.889 | 69.718.084.750 | 11.894.836.861 | - | 9.640.567.231 | - | 69.718.084.750 | 79.358.651.981 |
| 4. Quỹ dự phòng tài chính và rủi ro nghiệp vụ |  | 57.823.247.889 | 69.718.084.750 | 11.894.836.861 | - | 9.640.567.231 | 2.150.000 | 69.718.084.750 | 79.356.501.981 |
| 5.Chênh lệch đánh giá lại tài sản theo giá trị hợp lý |  |  |  |  |  |  |  | - | - |
| 6.Chênh lệch tỷ giá hối đoái |  |  |  |  |  |  |  | - | - |
| 7. Các Quỹ khác thuộc vốn chủ sở hữu |  |  |  |  |  |  |  | - | - |
| 8. Lợi nhuận chưa phân phối |  | 564.718.581.122 | 567.474.679.415 | 315.964.013.308 | 313.207.915.015 | 306.906.911.560 | 235.041.967.406 | 567.474.679.415 | 639.339.623.569 |
| 8.1. Lợi nhuận sau thuế đã thực hiện (**) |  | 312.553.706.851 | 293.825.405.027 | 192.811.344.619 | 211.539.646.443 | 200.196.696.216 | 98.684.294.424 | 293.825.405.027 | 395.337.806.819 |
| 8.2. Lợi nhuận chưa thực hiện |  | 252.164.874.271 | 273.649.274.388 | 123.152.668.689 | 101.668.268.572 | 106.710.215.344 | 136.357.672.982 | 273.649.274.388 | 244.001.816.750 |
| Cộng |  | 1.975.176.502.150 | 2.111.021.485.315 | 449.052.898.180 | 313.207.915.015 | 446.413.855.322 | 355.269.117.406 | 2.111.021.485.315 | 2.202.166.223.231 |
| II. Thu nhập toàn diện khác |  |  |  |  |  |  |  |  |  |
| Cộng |  |  |  |  |  |  |  |  |  |

#### Candidate Report: `FTS_financial_statements_2021` (Table ID: `FTS_financial_statements_2021|table_18`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9`
- **9. Dòng AI chọn**: `1.1. Cổ phiếu phổ thông có quyền biểu quyết`
- **10. Giá trị AI chọn**: **`1.202.440.510.000`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\FTS\2021\FTS_financial_statements_2021\FTS_financial_statements_2021_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `FTS_financial_statements_2021|table_18` | Trang: `17` | Vị trí trong TXT: `Dòng 448-448`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHỈ TIÊU | TM | Số dư đầu năm | Số dư đầu năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số tăng/ giảm trong năm | Số dư cuối năm | Số dư cuối năm |
| CHỈ TIÊU | TM | Năm trước | Năm nay | Năm trước | Năm trước | Năm nay | Năm nay | Năm trước | Năm nay |
| CHỈ TIÊU | TM | Năm trước | Năm nay | Tăng | Giảm | Tăng | Giảm | Năm trước | Năm nay |
| A | B | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| I. Biến động vốn chủ sở hữu |  |  |  |  |  |  |  |  |  |
| 1. Vốn đầu tư của chủ sở hữu |  | 1.404.110.636.400 | 1.404.111.445.700 | 120.225.809.300 | 120.225.000.000 | 152.614.248.250 | 81.144.837.650 | 1.404.111.445.700 | 1.475.580.856.300 |
| 1.1. Cổ phiếu phổ thông có quyền biểu quyết |  | 1.202.440.510.000 | 1.322.673.490.000 | 120.232.980.000 |  | 152.999.480.000 |  | 1.322.673.490.000 | 1.475.672.970.000 |
| 1.2. Cổ phiếu ưu đãi |  |  |  |  |  |  |  |  |  |
| 1.3. Thặng dư vốn cổ phần (*) |  | 201.678.133.850 | 81.443.997.650 |  | 120.234.136.200 | 162.820.000 | 81.443.997.650 | 81.443.997.650 | 162.820.000 |
| 1.4.Quyền chọn chuyển đổi trái phiếu - cấu phần vốn |  |  |  |  |  |  |  |  |  |
| 1.5.Vốn khác của chủ sở hữu |  |  |  |  |  |  |  |  |  |
| 1.6.Cổ phiếu quỹ |  | (8.007.450) | (6.041.950) | (7.170.700) | (9.136.200) | (548.051.750) | (299.160.000) | (6.041.950) | (254.933.700) |
| 2. Quỹ dự trữ vốn điều lệ |  | 69.718.084.750 | 79.358.651.981 | 9.640.567.231 |  | 10.009.834.811 |  | 79.358.651.981 | 89.368.486.792 |
| 3. Quỹ dự phòng tài chính và rủi ro nghiệp vụ |  | 69.718.084.750 | 79.356.501.981 | 9.640.567.231 | 2.150.000 | 10.009.834.811 |  | 79.356.501.981 | 89.366.336.792 |
| 4.Chênh lệch đánh giá lại tài sản theo giá trị hợp lý |  |  |  |  |  |  |  |  |  |
| 5.Chênh lệch tỷ giá hối đoái |  |  |  |  |  |  |  |  |  |
| 6.Các Quỹ khác thuộc vốn chủ sở hữu |  |  |  |  |  |  |  |  |  |
| 7. Lợi nhuận chưa phân phối |  | 567.474.679.415 | 639.339.623.569 | 306.906.911.560 | 235.041.967.406 | 878.321.063.801 | 189.332.479.993 | 639.339.623.569 | 1.328.328.207.377 |
| 7.1. Lợi nhuận sau thuế đã thực hiện (**) |  | 293.825.405.027 | 395.337.806.819 | 200.196.696.216 | 98.684.294.424 | 590.298.811.286 | 156.986.459.094 | 395.337.806.819 | 828.650.159.011 |
| 7.2. Lợi nhuận chưa thực hiện |  | 273.649.274.388 | 244.001.816.750 | 106.710.215.344 | 136.357.672.982 | 288.022.252.515 | 32.346.020.899 | 244.001.816.750 | 499.678.048.366 |
| Công |  | 2.111.021.485.315 | 2.202.166.223.231 | 446.413.855.322 | 355.269.117.406 | 1.050.954.981.673 | 270.477.317.643 | 2.202.166.223.231 | 2.982.643.887.261 |
| II. Thu nhập toàn diện khác |  |  |  |  |  |  |  |  |  |
| Công |  |  |  |  |  |  |  |  |  |

---

### Câu 60 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Lãi vay của công ty mẹ Tổng Công ty Lương thực Miền Nam - CTCP (VSF) năm 2022 là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `sum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `VSF` | Năm: `['2022']` | Scope: `separate`
4. **Primary candidate**: `VSF_financial_statements_2022_separate`
5. **Alternative candidates**: `VSF_financial_statements_2023_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: separate
candidate_documents_requested:
  - VSF_financial_statements_2022_separate
  - VSF_financial_statements_2023_separate
candidate_documents_found:
  - VSF_financial_statements_2022_separate
  - VSF_financial_statements_2023_separate

required_evidence_slots:
  - lai_vay_2022
covered_evidence_slots:
  - lai_vay_2022
missing_evidence_slots:[]

calculation_formula: lai_vay_2022 / 1e6
calculation_inputs:
  lai_vay_2022: 87611626420

source_raw_value: 87.611.626.420
source_unit: đồng
target_unit: triệu đồng
normalized_answer: 87611.62642
```

#### Candidate Report: `VSF_financial_statements_2022_separate` (Table ID: `VSF_financial_statements_2022_separate|table_7`)
- **7. Tiêu đề bảng và đơn vị**: `Cho năm tài chính kết thúc ngày 31/12/2022` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lãi vay`
- **10. Giá trị AI chọn**: **`87.611.626.420`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VSF\2022\VSF_financial_statements_2022_separate\VSF_financial_statements_2022_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VSF_financial_statements_2022_separate|table_7` | Trang: `14` | Vị trí trong TXT: `Dòng 519-519`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| CHỈ TIÊU | MS | TM | Năm 2022VND | Năm 2021VND |
| I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh |
| 1. Lợi nhuận trước thuế | 01 |  | 2.321.621.209 | (352.088.023.975) |
| 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản |
| - Khấu hao tài sản cố định và BĐS đầu tư | 02 |  | 97.114.505.062 | 224.642.191.033 |
| - Các khoản dự phòng | 03 |  | (38.805.994.850) | 77.132.313.873 |
| - Lãi, lỗ chênh lệch tỷ giá hối đoái chưa thực hiện | 04 |  | (4.645.529.698) | 4.461.220.748 |
| - Lãi, lỗ từ hoạt động đầu tư | 05 |  | (118.097.245.993) | (48.129.666.508) |
| - Chi phí lãi vay | 06 |  | 87.611.626.420 | 77.840.140.816 |
| Lợi nhuận từ hoạt động kinh doanh trước | Lợi nhuận từ hoạt động kinh doanh trước | Lợi nhuận từ hoạt động kinh doanh trước | Lợi nhuận từ hoạt động kinh doanh trước | Lợi nhuận từ hoạt động kinh doanh trước |
| thay đổi vốn lưu động | 08 |  | 25.498.982.150 | (16.141.824.013) |
| - Tăng, giảm các khoản phải thu | 09 |  | (1.447.925.525.857) | 112.760.106.499 |
| - Tăng, giảm hàng tồn kho | 10 |  | 45.432.597.755 | (251.898.734.734) |
| - Tăng, giảm các khoản phải trả | 11 |  | 1.389.798.842.385 | (64.661.241.120) |
| - Tăng, giảm chi phí trả trước | 12 |  | 842.060.679 | 26.001.246.386 |
| - Tiền lãi vay đã trả | 14 |  | (87.314.356.599) | (80.036.788.799) |
| Lưu chuyển tiền thuần từ hoạt động kinh doanh | 20 |  | (73.667.399.487) | (273.977.235.781) |
| II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư |
| Tiền chỉ để mua sắm, xây dựng TSCĐ và các tài sản dài hạn khác | 21 |  | (17.083.408.331) | (14.771.299.306) |
| Tiền thu từ thanh lý, nhượng bán TSCĐ và các tài sản dài hạn khác | 22 |  | 7.936.269.199 | 4.002.859.360 |
| 6. Tiền thu hồi đầu tư góp vốn vào đơn vị khác | 26 |  | 108.395.704.000 | - |
| 7. Tiền thu lãi cho vay, cổ tức và lợi nhuận được chia | 27 |  | 59.346.592.324 | 59.538.173.424 |
| Lưu chuyển tiền thuần từ hoạt động đầu tư | 30 |  | 158.595.157.192 | 48.769.733.478 |
| III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính |
| 3. Tiền thu từ đi vay | 33 |  | 4.866.465.129.085 | 4.083.413.074.948 |
| 4. Tiền chi trả nợ gốc vay | 34 |  | (4.256.614.820.572) | (3.972.563.805.027) |
| Lưu chuyển tiền thuần từ hoạt động tài chính | 40 |  | 609.850.308.513 | 110.849.269.921 |
| Lưu chuyển tiền thuần trong kỳ (50 = 20+30+40) | 50 |  | 694.778.066.218 | (114.358.232.382) |
| Tiền và tương đương tiền đầu kỳ | 60 |  | 182.261.402.845 | 297.113.323.985 |
| Ảnh hưởng của thay đổi tỷ giá hối đoái quy đổi ngoại tệ | 61 |  | (127.440.154) | (493.688.758) |
| Tiền và tương đương tiền cuối kỳ (70 = 50+60+61) | 70 | 5.1 | 876.912.028.909 | 182.261.402.845 |

#### Candidate Report: `VSF_financial_statements_2023_separate` (Table ID: `VSF_financial_statements_2023_separate|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `Cho năm tài chính kết thúc ngày 31/12/2023` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lãi vay`
- **10. Giá trị AI chọn**: **`87.611.626.420`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VSF\2023\VSF_financial_statements_2023_separate\VSF_financial_statements_2023_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VSF_financial_statements_2023_separate|table_5` | Trang: `13` | Vị trí trong TXT: `Dòng 478-478`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| CHỈ TIÊU | MS | TM | Năm 2023VND | Năm 2022VND |
| I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh | I. Lưu chuyển tiền từ hoạt động kinh doanh |
| 1. Lợi nhuận trước thuế | 01 |  | 3.567.542.452 | 2.321.621.209 |
| 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản | 2. Điều chỉnh cho các khoản |
| - Khấu hao tài sản cố định và BĐS đầu tư | 02 |  | 97.899.360.563 | 97.114.505.062 |
| - Các khoản dự phòng | 03 |  | 2.748.584.715 | (38.805.994.850) |
| - Lãi, lỗ chênh lệch tỷ giá hối đoái chưa thực hiện | 04 |  | (265.806.676) | (4.645.529.698) |
| - Lãi, lỗ từ hoạt động đầu tư | 05 |  | (49.839.123.140) | (118.097.245.993) |
| - Chi phí lãi vay | 06 |  | 114.239.624.645 | 87.611.626.420 |
| 3. Lợi nhuận từ hoạt động kinh doanh trước thay đổi vốn lưu động | 08 |  | 168.350.182.559 | 25.498.982.150 |
| - Tăng, giảm các khoản phải thu | 09 |  | 1.485.389.968.819 | (1.447.925.525.857) |
| - Tăng, giảm hàng tồn kho | 10 |  | 115.564.767.865 | 45.432.597.755 |
| - Tăng, giảm các khoản phải trả | 11 |  | (1.427.871.507.023) | 1.389.798.842.385 |
| - Tăng, giảm chi phí trả trước | 12 |  | (6.235.686.910) | 842.060.679 |
| - Tiền lãi vay đã trả | 14 |  | (114.740.199.629) | (87.314.356.599) |
| Lưu chuyển tiền thuần từ hoạt động kinh doanh | 20 |  | 220.457.525.681 | (73.667.399.487) |
| II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư | II. Lưu chuyển tiền từ hoạt động đầu tư |
| 1. Tiền chi đề mua sắm, xây dựng TSCĐ và các tài sản dài hạn khác | 21 |  | (46.695.679.964) | (17.083.408.331) |
| 2. Tiền thu từ thanh lý, nhượng bán TSCĐ và các tài sản dài hạn khác | 22 |  | 3.896.500.989 | 7.936.269.199 |
| 6. Tiền thu hồi đầu tư góp vốn vào đơn vị khác | 26 |  | - | 108.395.704.000 |
| 7. Tiền thu lãi cho vay, cổ tức và lợi nhuận được chia | 27 |  | 47.292.332.399 | 59.346.592.324 |
| Lưu chuyển tiền thuần từ hoạt động đầu tư | 30 |  | 4.493.153.424 | 158.595.157.192 |
| III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính | III. Lưu chuyển tiền từ hoạt động tài chính |
| 3. Tiền thu từ di vay | 33 |  | 7.230.533.142.136 | 4.866.465.129.085 |
| 4. Tiền chi trả nợ gốc vay | 34 |  | (8.113.803.195.746) | (4.256.614.820.572) |
| Lưu chuyển tiền thuần từ hoạt động tài chính | 40 |  | (883.270.053.610) | 609.850.308.513 |
| Lưu chuyển tiền thuần trong kỳ (50 = 20+30+40) | 50 |  | (658.319.374.505) | 694.778.066.218 |
| Tiền và tương đương tiền đầu kỳ | 60 |  | 876.912.028.909 | 182.261.402.845 |
| Ảnh hưởng của thay đổi tỷ giá hối đoái quy đổi ngoại tệ | 61 |  | (56.379.723) | (127.440.154) |
| Tiền và tương đương tiền cuối kỳ (70 = 50+60+61) | 70 | 5.1 | 218.536.274.681 | 876.912.028.909 |

---

### Câu 74 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Giá gốc khoản đầu tư tại CTCP Sài Gòn - Rạch Giá của công ty mẹ Ngân hàng TMCP Kiên Long (KLB) đến ngày 31/12/2017 là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `KLB` | Năm: `['2017']` | Scope: `separate`
4. **Primary candidate**: `KLB_financial_statements_2018_separate`
5. **Alternative candidates**: `KLB_financial_statements_2017_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: separate
candidate_documents_requested:
  - KLB_financial_statements_2017_separate
  - KLB_financial_statements_2018_separate
candidate_documents_found:
  - KLB_financial_statements_2018_separate
  - KLB_financial_statements_2017_separate

required_evidence_slots:
  - gia_goc_dau_tu_saigon_rachgia_2017
covered_evidence_slots:
  - gia_goc_dau_tu_saigon_rachgia_2017
missing_evidence_slots:[]

calculation_formula: gia_goc_dau_tu_saigon_rachgia_2017
calculation_inputs:
  gia_goc_dau_tu_saigon_rachgia_2017: 9271

source_raw_value: 9.271
source_unit: triệu đồng
target_unit: triệu đồng
normalized_answer: 9271.0
```

#### Candidate Report: `KLB_financial_statements_2018_separate` (Table ID: `KLB_financial_statements_2018_separate|table_36`)
- **7. Tiêu đề bảng và đơn vị**: `(ii) Các khoản đầu tư dài hạn khác của Ngân hàng là các khoản đầu tư có tỷ lệ phần vốn góp không lớn hơn 11% vốn điều lệ hoặc vốn cổ phần có quyền biểu quyết:` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8`
- **9. Dòng AI chọn**: `CTCP Sài Gòn - Rạch Giá (cột Giá gốc)`
- **10. Giá trị AI chọn**: **`9.271`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\KLB\2018\KLB_financial_statements_2018_separate\KLB_financial_statements_2018_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `KLB_financial_statements_2018_separate|table_36` | Trang: `43` | Vị trí trong TXT: `Dòng 1428-1428`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | 31/12/2018 | 31/12/2018 | 31/12/2018 | 31/12/2018 | 31/12/2017 | 31/12/2017 | 31/12/2017 | 31/12/2017 |
|  | Tỷ lệ sở hữu và quyền biểu quyết % | Giá gốc Triệu VND | Dự phòng Triệu VND | Giá trị hợp lý Triệu VND | Tỷ lệ sở hữu và quyền biểu quyết % | Giá gốc Triệu VND | Dự phòng Triệu VND | Giá trị hợp lý Triệu VND |
| Đầu tư vào các doanh nghiệp khácCTCP Đầu tư Xây dựng Hồng Phát CTCP Sài Gòn - Rạch Giá | 2,50% | 5.250 | - | (*) | 2,92% | 5.250 | - | (*) |
| Đầu tư vào các doanh nghiệp khácCTCP Đầu tư Xây dựng Hồng Phát CTCP Sài Gòn - Rạch Giá | 6,96% | 9.271 | - | (*) | 6,96% | 9.271 | - | (*) |
| Đầu tư vào các doanh nghiệp khácCTCP Đầu tư Xây dựng Hồng Phát CTCP Sài Gòn - Rạch Giá |  | 14.521 | - |  |  | 14.521 | - |  |

#### Candidate Report: `KLB_financial_statements_2017_separate` (Table ID: `KLB_financial_statements_2017_separate|table_32`)
- **7. Tiêu đề bảng và đơn vị**: `(ii) Các khoản đầu tư dài hạn khác của Ngân hàng là các khoản đầu tư có tỷ lệ phần vốn góp không lớn hơn 11% vốn điều lệ hoặc vốn cổ phần có quyền biểu quyết:` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `CTCP Sài Gòn - Rạch Giá (cột Giá gốc)`
- **10. Giá trị AI chọn**: **`9.271`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\KLB\2017\KLB_financial_statements_2017_separate\KLB_financial_statements_2017_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `KLB_financial_statements_2017_separate|table_32` | Trang: `40` | Vị trí trong TXT: `Dòng 1343-1343`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Tên | 31/12/2017 | 31/12/2017 | 31/12/2016 | 31/12/2016 |
| Tên | Tỷ lệnám giữ% | Giá gốcTriệu VND | Tỷ lệnám giữ% | Giá gốcTriệu VND |
| Đầu tư vào các doanhnghiệp khácCTCP Đầu tư Xây dựng HồngPhát | 2,92% | 5.250 | 2,92% | 5.250 |
| CTCP Sài Gòn - Rạch Giá | 6,96% | 9.271 | 6,96% | 9.271 |
|  |  | 14.521 |  | 14.521 |

---

### Câu 119 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Số dư trái phiếu phát hành đến Công ty Cổ phần Chứng khoán Thành Công của NVL cuối năm 2021 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `NVL` | Năm: `['2021']` | Scope: `unknown`
4. **Primary candidate**: `NVL_financial_statements_2022_consolidated`
5. **Alternative candidates**: `NVL_financial_statements_2021_separate, NVL_financial_statements_2022_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - NVL_financial_statements_2021_separate
  - NVL_financial_statements_2022_consolidated
candidate_documents_found:
  - NVL_financial_statements_2022_consolidated
  - NVL_financial_statements_2021_separate

required_evidence_slots:
  - trai_phieu_ctck_thanh_cong_2021
covered_evidence_slots:
  - trai_phieu_phat_hanh_2021_general
missing_evidence_slots:
  - trai_phieu_ctck_thanh_cong_2021

calculation_formula: trai_phieu_ctck_thanh_cong_2021
calculation_inputs:{}

source_raw_value: N/A
source_unit: tỷ đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung bảng có dòng chi tiết tên đối tác Công ty Cổ phần Chứng khoán Thành Công

#### Candidate Report: `NVL_financial_statements_2022_consolidated` (Table ID: `NVL_financial_statements_2022_consolidated|table_87`)
- **7. Tiêu đề bảng và đơn vị**: `(c) Số tiền đã thực trả gốc vay trong năm` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Thanh toán tiền trái phiếu phát hành`
- **10. Giá trị AI chọn**: **`(7.804.556.749.000)`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NVL\2022\NVL_financial_statements_2022_consolidated\NVL_financial_statements_2022_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NVL_financial_statements_2022_consolidated|table_87` | Trang: `92` | Vị trí trong TXT: `Dòng 2363-2363`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2022VND | 2021VND |
| Tiền trả nợ gốc vay theo khế ước thông thường | (16.345.679.268.769) | (17.630.156.136.016) |
| Thanh toán tiền trái phiếu phát hành | (11.691.776.600.000) | (7.804.556.749.000) |

#### Candidate Report: `NVL_financial_statements_2021_separate` (Table ID: `NVL_financial_statements_2021_separate|table_52`)
- **7. Tiêu đề bảng và đơn vị**: `(***) Chi tiết số dư cuối năm của các khoản trái phiếu phát hành được trình bày như sau: (tiếp theo)` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Thanh toán tiền trái phiếu phát hành`
- **10. Giá trị AI chọn**: **`(7.804.556.749.000)`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NVL\2021\NVL_financial_statements_2021_separate\NVL_financial_statements_2021_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NVL_financial_statements_2021_separate|table_52` | Trang: `52` | Vị trí trong TXT: `Dòng 1333-1333`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31.12.2021VND | 31.12.2020VND |
| Phát hành trái phiếu dài hạn | Phát hành trái phiếu dài hạn | Phát hành trái phiếu dài hạn |
| Loại phát hành theo mệnh giá | Loại phát hành theo mệnh giá | Loại phát hành theo mệnh giá |
| Ngân hàng TMCP Việt Nam Thịnh Vượng (ix) | 7.000.000.000.000 | 7.000.000.000.000 |
| Credit Suisse AG, Singapor Branch (x) | 6.876.000.000.000 | - |
| Công ty Cổ phần Chứng khoán MB (xì) | 1.000.000.000.000 | - |
| Công ty Cổ phần Chứng khoán Ngân hàng Đầu tư và Phát triển Việt Nam (xii) | 1.000.000.000.000 | - |
| Công ty Cổ phần Chứng khoán Dầu Khí (xiii) | 1.000.000.000.000 | - |
| Ngân hàng TMCP Đại chúng Việt Nam - Chi nhánh Sài Gòn (v) | 470.000.000.000 | 1.100.000.000.000 |
| Công ty TNHH Chứng khoán Yuanta (xiv) | 430.700.000.000 | - |
| Công ty Cổ phần Chứng khoán Ngân hàng Đầu tư và Phát triển Việt Nam (xv) | 300.000.000.000 | - |
| Công ty Cổ phần Chứng khoán Dầu Khí (xvi) | 290.159.200.000 | - |
| Công ty Cổ phần Chứng khoán Ngân hàng Đầu tư và Phát triển Việt Nam (xvii) | 250.000.000.000 | - |
| Công ty Cổ phần Chứng khoán Ngân hàng Đầu tư và Phát triển Việt Nam (xviii) | 220.000.000.000 | - |
| Ngân hàng TMCP Hàng Hải Việt Nam - Chi nhánh Thành phố Hồ Chí Minh (xix) | 137.600.000.000 | - |
| The Bank of New York Mellon - Chi nhánh London | - | 5.413.338.000.000 |
| Công ty TNHH Chứng khoán Kỹ Thương (i) | - | 1.290.000.000.000 |
| Công ty Cổ phần Chứng khoán Agribank (viii) | - | 200.000.000.000 |
| Công ty Cổ phần Chứng khoán Rồng Việt (vii) | - | 200.000.000.000 |
|  | 18.974.459.200.000 | 15.203.338.000.000 |

---

### Câu 130 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Tổng doanh thu thuần năm 2024 của CTCP Tập đoàn Dabaco Việt Nam là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DBC` | Năm: `['2024']` | Scope: `unknown`
4. **Primary candidate**: `DBC_financial_statements_2024_consolidated`
5. **Alternative candidates**: `DBC_financial_statements_2025_consolidated, DBC_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: consolidated
candidate_documents_requested:
  - DBC_financial_statements_2024_consolidated
  - DBC_financial_statements_2025_consolidated
candidate_documents_found:
  - DBC_financial_statements_2024_consolidated
  - DBC_financial_statements_2025_consolidated

required_evidence_slots:
  - tong_doanh_thu_thuan_2024
covered_evidence_slots:
  - tong_doanh_thu_thuan_2024
missing_evidence_slots:[]

calculation_formula: tong_doanh_thu_thuan_2024 / 1e12
calculation_inputs:
  tong_doanh_thu_thuan_2024: 13573523231898

source_raw_value: 13.573.523.231.898
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: 13.573523231898
```

#### Candidate Report: `DBC_financial_statements_2024_consolidated` (Table ID: `DBC_financial_statements_2024_consolidated|table_63`)
- **7. Tiêu đề bảng và đơn vị**: `Tại ngày 31 tháng 12 năm 2023 và cho năm tài chính kết thúc cùng ngày:` | Đơn vị: `nghìn tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Tổng doanh thu thuần (cột Tổng cộng)`
- **10. Giá trị AI chọn**: **`13.573.523.231.898`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DBC\2024\DBC_financial_statements_2024_consolidated\DBC_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DBC_financial_statements_2024_consolidated|table_63` | Trang: `52` | Vị trí trong TXT: `Dòng 1647-1647`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | Kinh doanh thức ăn chăn nuôi và nguyên vật liệu sản xuất thức ăn chăn nuôi | Kinh doanh bất động sản và dịch vụ xây lắp và các hoạt động khác | Kinh doanh con giống và chế biến thực phẩm | Điều chỉnh và loại trừ | Đơn vị tính: VND |
| Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần |
| Doanh thu thuần từ bán hàng và cung cấp dịch vụ ra bên ngoài | 5.610.442.965.726 | 769.284.985.421 | 4.730.272.805.665 | - | 11.110.000.756.812 |
| Doanh thu thuần từ bán hàng và cung cấp dịch vụ cho các bộ phận | 7.162.490.901.975 | 59.810.922.418 | 2.164.686.272.461 | (9.386.988.096.854) | - |
| Tổng doanh thu thuần | 12.772.933.867.701 | 829.095.907.839 | 6.894.959.078.126 | (9.386.988.096.854) | 11.110.000.756.812 |
| Kết quả | Kết quả | Kết quả | Kết quả | Kết quả | Kết quả |
| Lợi nhuận trước thuế | 242.366.549.684 | 210.911.252.647 | (515.463.875.398) | 159.935.284.419 | 97.749.211.352 |
| Chi phí thuế TNDN hiện hành | (29.747.440.974) | (42.182.250.530) | (812.325.633) | - | (72.742.017.137) |
| Lợi nhuận thuần sau thuế | 212.619.108.710 | 168.729.002.117 | (516.276.201.031) | 159.935.284.419 | 25.007.194.215 |
| Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác |
| Chi phí hình thành tài sản cố định | 192.057.795.650 | 9.978.050.614 | 297.971.410.671 | - | 500.007.256.935 |
| Khẩu hao | 210.217.013.965 | 10.921.483.287 | 326.144.846.067 | - | 547.283.343.319 |
| Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả |
| Tổng tài sản | 10.042.389.255.195 | 1.382.263.874.002 | 5.998.344.965.369 | (4.411.293.836.694) | 13.011.704.257.872 |
| Tài sản bộ phận | 10.042.389.255.195 | 1.382.263.874.002 | 5.998.344.965.369 | (5.612.875.059.862) | 11.810.123.034.704 |
| Tài sản không phân bổ (*) |  |  |  | 1.201.581.223.168 | 1.201.581.223.168 |
| Tổng nợ phải trả | 7.059.009.175.742 | 721.074.036.934 | 6.573.913.208.475 | (6.008.527.020.725) | 8.345.469.400.426 |
| Nợ phải trả bộ phận | 7.059.009.175.742 | 721.074.036.934 | 6.573.913.208.475 | (6.008.527.020.725) | 8.345.469.400.426 |

#### Candidate Report: `DBC_financial_statements_2024_consolidated` (Table ID: `DBC_financial_statements_2024_consolidated|table_62`)
- **7. Tiêu đề bảng và đơn vị**: `Tại ngày 31 tháng 12 năm 2024 và cho năm tài chính kết thúc cùng ngày:` | Đơn vị: `nghìn tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Tổng doanh thu thuần (cột Tổng cộng)`
- **10. Giá trị AI chọn**: **`13.573.523.231.898`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DBC\2024\DBC_financial_statements_2024_consolidated\DBC_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DBC_financial_statements_2024_consolidated|table_62` | Trang: `51` | Vị trí trong TXT: `Dòng 1627-1627`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | Kinh doanh thức ăn chăn nuôi và nguyên vật liệu sản xuất thức ăn chăn nuôi | Kinh doanh bất động sản và dịch vụ xây lắp và các hoạt động khác | Kinh doanh con giống và chế biến thực phẩm | Điều chỉnh và loại trừ | Đơn vị tính: VND |
| Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần | Doanh thu thuần |
| Doanh thu thuần từ bán hàng và cung cấp dịch vụ ra bên ngoài | 6.339.058.102.026 | 283.140.394.062 | 6.951.324.735.810 | - | 13.573.523.231.898 |
| Doanh thu thuần từ bán hàng và cung cấp dịch vụ cho các bộ phận | 7.802.823.896.276 | 49.325.114.296 | 2.223.249.422.982 | (10.075.398.433.554) | - |
| Tổng doanh thu thuần | 14.141.881.998.302 | 332.465.508.358 | 9.174.574.158.792 | (10.075.398.433.554) | 13.573.523.231.898 |
| Kết quả | Kết quả | Kết quả | Kết quả | Kết quả | Kết quả |
| Lợi nhuận trước thuế | 441.530.779.280 | 26.576.398.462 | 374.340.865.444 | 11.800.503.018 | 854.248.546.204 |
| Chi phí thuế TNDN hiện hành | (90.903.746.632) | (5.324.483.800) | (11.366.066.863) | - | (107.594.297.295) |
| Thu nhập thuế hoãn lại | 22.429.503.546 | - | - | - | 22.429.503.546 |
| Lợi nhuận thuần sau thuế | 373.056.536.194 | 21.251.914.662 | 362.974.798.581 | 11.800.503.018 | 769.083.752.455 |
| Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác | Các thông tin bộ phận khác |
| Chi phí hình thành tài sản cố định | 121.132.943.541 | 3.522.197.883 | 662.500.924.266 | - | 787.156.065.690 |
| Khấu hao | 210.098.579.794 | 12.104.909.893 | 417.004.253.891 | - | 639.207.743.578 |
| Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả | Tài sản và nợ phải trả |
| Tổng tài sản | 8.720.647.398.133 | 2.108.132.499.555 | 6.629.455.158.453 | (3.336.679.228.544) | 14.121.555.827.597 |
| Tài sản bộ phận | 8.720.647.398.133 | 2.108.132.499.555 | 6.629.455.158.453 | (5.263.032.120.557) | 12.195.202.935.584 |
| Tài sản không phân bổ (*) |  |  |  | 1.926.352.892.013 | 1.926.352.892.013 |
| Tổng nợ phải trả | 5.677.624.699.976 | 566.009.952.473 | 6.882.845.647.376 | (5.771.004.172.129) | 7.355.476.127.696 |
| Nợ phải trả bộ phận | 5.677.624.699.976 | 566.009.952.473 | 6.882.845.647.376 | (5.771.004.172.129) | 7.355.476.127.696 |

---

### Câu 146 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Chi phí trả trước của Công ty CP Tập đoàn Xây dựng Hòa Bình (HBC) đầu năm 2018 là bao nhiêu trăm tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `HBC` | Năm: `['2018']` | Scope: `unknown`
4. **Primary candidate**: `HBC_financial_statements_2018_separate`
5. **Alternative candidates**: `HBC_financial_statements_2018_consolidated, HBC_financial_statements_2019_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - HBC_financial_statements_2018_separate
  - HBC_financial_statements_2018_consolidated
candidate_documents_found:
  - HBC_financial_statements_2018_separate
  - HBC_financial_statements_2018_consolidated

required_evidence_slots:
  - chi_phi_tra_truoc_dau_nam_2018
covered_evidence_slots:
  - tang_chi_phi_tra_truoc_lctt
missing_evidence_slots:
  - chi_phi_tra_truoc_dau_nam_2018

calculation_formula: chi_phi_tra_truoc_dau_nam_2018 / 1e11
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: trăm tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần số dư chi phí trả trước đầu năm từ Bảng cân đối kế toán hoặc Thuyết minh, không phải số tăng chi phí trả trước trong lưu chuyển tiền

#### Candidate Report: `HBC_financial_statements_2018_separate` (Table ID: `HBC_financial_statements_2018_separate|table_7`)
- **7. Tiêu đề bảng và đơn vị**: `VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Tăng chi phí trả trước`
- **10. Giá trị AI chọn**: **`(26.370.521.647)`** (Đơn vị: `trăm tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\HBC\2018\HBC_financial_statements_2018_separate\HBC_financial_statements_2018_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `HBC_financial_statements_2018_separate|table_7` | Trang: `11` | Vị trí trong TXT: `Dòng 305-305`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | CHỈ TIÊU | Thuyết minh | Năm nay | Năm trước |
| 01 | I. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH Tổng lợi nhuận kế toán trước thuế Điều chỉnh cho các khoản:Khẩu hao tài sản cố định hữu hình và hao mòn tài sản cố định vô hình | 14, 15 | 862.679.760.318 | 1.044.861.565.434 |
| 02 | I. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH Tổng lợi nhuận kế toán trước thuế Điều chỉnh cho các khoản:Khẩu hao tài sản cố định hữu hình và hao mòn tài sản cố định vô hình | 14, 15 | 229.693.278.905 | 202.623.366.005 |
| 03 | Các khoản dự phòng |  | 171.248.434.800 | 111.920.984.267 |
| 04 | Lãi chênh lệch tỷ giá hối đoái do đánh giá lại các khoản mục tiền tệ có gốc ngoại tệ |  | (64.762.723) | 17.485.155) |
| 05 | Lãi từ hoạt động đầu tư |  | (112.015.241.177) | (148.148.760.895) |
| 06 | Chi phí lãi vay | 27 | 278.225.086.229 | 217.366.060.381 |
| 08 | Lợi nhuận từ hoạt động kinh doanh trước thay đổi vốn lưu động |  | 1.429.766.556.352 | 1.428.605.730.037 |
| 09 | Tăng các khoản phải thu |  | (2.258.674.062.323) | (2.318.852.699.191) |
| 10 | (Tăng) giảm hàng tồn kho |  | (590.666.024.261) | 97.770.337.036 |
| 11 | Tăng các khoản phải trả |  | 1.586.159.942.133 | 331.095.169.657 |
| 12 | Tăng chi phí trả trước |  | (26.370.521.647) | (141.580.989.351) |
| 14 | Tiền lãi vay đã trả |  | (278.490.910.638) | (211.382.615.823) |
| 15 | Thuế thu nhập doanh nghiệp đã nộp | 19 | (181.059.537.994) | (137.242.564.821) |
| 17 | Tiền chi khác cho hoạt động kinh doanh |  | (25.631.110.486) | (90.305.119.500) |
| 20 | Lưu chuyển tiền thuần sử dụng vào hoạt động kinh doanh |  | (344.965.668.864) | (1.041.892.751.956) |
| II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ |
| 21 | Tiền chi để mua sắm và xây dựng tài sản cố định |  | (194.263.562.527) | (550.273.015.075) |
| 22 | Tiền thu từ thanh lý tài sản cố định |  | 24.983.136.365 | 23.337.881.658 |
| 23 | Tiền gửi tiết kiệm, chi cho vay |  | (535.095.898.000) | (318.992.223.969) |
| 24 | Tiền thu hồi cho vay |  | 997.372.990.365 | 609.340.039.667 |
| 25 | Tiền chi đầu tư góp vốn vào đơn vị khác |  | (56.600.000.000) | (11.305.000.000) |
| 26 | Tiền thu hồi đầu tư góp vốn vào đơn vị khác |  | 56.522.783.279 | - |
| 27 | Tiền lãi và cổ tức nhận được |  | 47.302.897.866 | 147.635.934.486 |
| 30 | Lưu chuyển tiền thuần từ (sử dụng vào) hoạt động đầu tư |  | 340.222.347.348 | (100.256.383.233) |

#### Candidate Report: `HBC_financial_statements_2018_consolidated` (Table ID: `HBC_financial_statements_2018_consolidated|table_9`)
- **7. Tiêu đề bảng và đơn vị**: `VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Tăng chi phí trả trước`
- **10. Giá trị AI chọn**: **`(26.370.521.647)`** (Đơn vị: `trăm tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\HBC\2018\HBC_financial_statements_2018_consolidated\HBC_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `HBC_financial_statements_2018_consolidated|table_9` | Trang: `12` | Vị trí trong TXT: `Dòng 302-302`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | CHÍ TIÊU | Thuyết minh | Năm nay | Năm trước |
|  | I. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH |  |  |  |
| 01 | Tổng lợi nhuận kế toán trước thuế Điều chỉnh cho các khoản: |  | 794.883.163.424 | 1.073.726.541.450 |
| 02 | Khấu hao tài sản cố định hữu hình và hao mòn tài sản cố định vô hình (bao gồm phân bổ lợi thế thương mại) | 13, 14, 15, 17 | 245.794.599.491 | 211.049.410.459 |
| 03 | Dự phòng |  | 155.573.668.839 | 106.745.515.538 |
| 04 | Lãi chênh lệch tỷ giá hối đoái do đánh giá lại các khoản mục tiền tệ có gốc ngoại tệ |  | (84.878.689) | (17.485.155) |
| 05 | Lãi từ hoạt động đầu tư |  | (32.646.604.215) | (131.779.915.687) |
| 06 | Chỉ phí lãi vay | 29 | 306.437.744.108 | 265.822.089.374 |
| 08 | Lợi nhuận từ hoạt động kinh doanh trước thay đổi vốn lưu động |  | 1.469.957.692.958 | 1.525.546.155.979 |
| 09 | Tăng các khoản phải thu |  | (1.983.610.743.327) | (2.541.095.937.947) |
| 10 | (Tăng) giảm hàng tồn kho |  | (674.144.089.838) | 29.279.924.481 |
| 11 | Tăng các khoản phải trả |  | 1.591.757.580.182 | 567.202.301.151 |
| 12 | Tăng chi phí trả trước |  | (54.133.339.998) | (181.670.150.569) |
| 14 | Tiền lãi vay đã trả |  | (316.828.944.494) | (254.198.913.926) |
| 15 | Thuế thu nhập doanh nghiệp đã nộp |  | (186.684.525.365) | (150.062.361.165) |
| 17 | Tiền chi khác cho hoạt động kinh doanh |  | (28.763.878.742) | (91.468.569.795) |
| 20 | Lưu chuyển tiền thuần sử dụng vào hoạt động kinh doanh |  | (182.450.248.624) | (1.096.467.551.791) |
|  | II. LƯU CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ |  |  |  |
| 21 | Tiền chi để mua sắm, xây dựng tài sản cố định |  | (297.834.059.316) | (589.089.363.742) |
| 22 | Tiền thu từ thanh lý tài sản cố định |  | 25.303.417.691 | 23.337.881.658 |
| 23 | Tiền chi cho vay |  | (117.145.751.018) | (82.053.998.245) |
| 24 | Tiền thu hồi cho vay |  | 672.466.802.374 | 360.862.855.207 |
| 25 | Tiền chi đầu tư góp vốn vào đơn vị khác (trừ đi tiền thu về) |  | (5.937.513.912) | (170.196.608.890) |
| 26 | Tiền thu hồi đầu tư góp vốn vào đơn vị khác |  | - | 1.000.000.000 |
| 27 | Tiền lãi và cổ tức nhận được |  | 47.555.992.513 | 99.216.100.295 |
| 28 | Tiền thu hồi từ các cổ đông không kiểm soát |  | 1.176.742.117 | - |
| 30 | Lưu chuyển tiền thuần từ (sử dụng vào) hoạt động đầu tư |  | 325.585.630.449 | (356.923.133.717) |

---

### Câu 224 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Số dư phải trả người bán là bên thứ ba cuối năm 2024 của CTCP Tasco trên báo cáo hợp nhất là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `HUT` | Năm: `['2024']` | Scope: `consolidated`
4. **Primary candidate**: `HUT_financial_statements_2025_consolidated`
5. **Alternative candidates**: `HUT_financial_statements_2024_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: consolidated
candidate_documents_requested:
  - HUT_financial_statements_2024_consolidated
  - HUT_financial_statements_2025_consolidated
candidate_documents_found:
  - HUT_financial_statements_2025_consolidated
  - HUT_financial_statements_2024_consolidated

required_evidence_slots:
  - phai_tra_nguoi_ban_thu_ba_2024_audited_vs_restated
covered_evidence_slots:
  - phai_tra_nguoi_ban_thu_ba_2024
missing_evidence_slots:
  - giai_thich_chenh_lech_2024_vs_2025_comparative

calculation_formula: phai_tra_nguoi_ban_thu_ba_2024
calculation_inputs:
  phai_tra_nguoi_ban_thu_ba_2024: 1200498290074

source_raw_value: 1.200.498.290.074
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: 1200.498290074
```

> 💡 **Ghi chú kiểm duyệt**: Cần giải thích chênh lệch giữa số cuối 2024 trong báo cáo 2024 và số so sánh đầu năm trong báo cáo 2025

#### Candidate Report: `HUT_financial_statements_2025_consolidated` (Table ID: `HUT_financial_statements_2025_consolidated|table_42`)
- **7. Tiêu đề bảng và đơn vị**: `16. Phải trả người bán ngắn hạn` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Phải trả người bán là bên thứ ba`
- **10. Giá trị AI chọn**: **`1.200.498.290.074`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\HUT\2025\HUT_financial_statements_2025_consolidated\HUT_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `HUT_financial_statements_2025_consolidated|table_42` | Trang: `45` | Vị trí trong TXT: `Dòng 1661-1661`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | Số cuối năm | Số cuối năm | Số đầu năm | Số đầu năm |
|  | Giá trị | Số có khả năng trả nợ | Giá trị | Số có khả năng trả nợ |
| Phải trả người bán là bên thứ ba | 2.071.693.110.558 | 2.071.693.110.558 | 1.200.498.290.074 | 1.200.498.290.074 |
| Phải trả hoạt động kinh doanh BĐS | 88.314.956.696 | 88.314.956.696 | 65.214.106.519 | 65.214.106.519 |
| Phải trả hoạt động xây lắp | 193.896.033.597 | 193.896.033.597 | 294.399.380.258 | 294.399.380.258 |
| Công ty cổ phần Công nghệ - Viễn Thông ELCOM | 21.688.184.347 | 21.688.184.347 | 37.563.715.175 | 37.563.715.175 |
| Công ty cổ phần Công nghệ Tiên Phong | - | - | 54.174.512.852 | 54.174.512.852 |
| Các đối tượng khác | 172.207.849.250 | 172.207.849.250 | 202.661.152.231 | 202.661.152.231 |
| Phải trả hoạt động bán hàng hóa | 1.578.020.236.778 | 1.578.020.236.778 | 692.852.881.565 | 692.852.881.565 |
| Công ty TNHH Ô Tô Isuzu Việt Nam | 61.086.560.757 | 61.086.560.757 | 87.894.847.113 | 87.894.847.113 |
| Công ty TNHH Ford Việt Nam | 85.993.723.699 | 85.993.723.699 | 70.304.307.244 | 70.304.307.244 |
| Volvo Car Corporation | 274.571.618.893 | 274.571.618.893 | 249.864.572.786 | 249.864.572.786 |
| Công ty Cổ phần Liên doanh Ô tô Hyundai Thành Công Việt Nam | 108.519.803.152 | 108.519.803.152 | 31.824.191.462 | 31.824.191.462 |
| Các đối tượng khác | 1.047.848.530.277 | 1.047.848.530.277 | 252.964.962.960 | 252.964.962.960 |
| Phải trả hoạt động khác | 211.461.883.487 | 211.461.883.487 | 148.031.921.732 | 148.031.921.732 |
| Công ty TNHH Giải pháp thể vàng | 18.673.573.000 | 18.673.573.000 | 65.673.573.000 | 65.673.573.000 |
| Các đối tượng khác | 192.788.310.487 | 192.788.310.487 | 82.358.348.732 | 82.358.348.732 |
| Phải trả người bán là bên liên quan | 399.491.394.072 | 399.491.394.072 | 15.921.343.923 | 15.921.343.923 |
| Phải trả hoạt động bán hàng hóa | 399.069.229.332 | 399.069.229.332 | 13.985.908.402 | 13.985.908.402 |
| Phải trả hoạt động khác | 422.164.740 | 422.164.740 | 1.935.435.521 | 1.935.435.521 |
| (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) |
| Cộng | 2.471.184.504.630 | 2.471.184.504.630 | 1.216.419.633.997 | 1.216.419.633.997 |

#### Candidate Report: `HUT_financial_statements_2024_consolidated` (Table ID: `HUT_financial_statements_2024_consolidated|table_29`)
- **7. Tiêu đề bảng và đơn vị**: `13. Phải trả người bán ngắn hạn` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Phải trả người bán là bên thứ ba`
- **10. Giá trị AI chọn**: **`1.200.498.290.074`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\HUT\2024\HUT_financial_statements_2024_consolidated\HUT_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `HUT_financial_statements_2024_consolidated|table_29` | Trang: `31` | Vị trí trong TXT: `Dòng 1243-1243`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | Số cuối năm | Số cuối năm | Số đầu năm | Số đầu năm |
|  | Giá trị | Số có khả năng trả nợ | Giá trị | Số có khả năng trả nợ |
| Phải trả người bán là bên thứ ba | 181.538.275.253 | 181.538.275.253 | 118.341.733.066 | 118.341.733.066 |
| Phải trả hoạt động kinh doanh BĐS | 58.010.902.266 | 58.010.902.266 | 75.965.567.895 | 75.965.567.895 |
| Phải trả hoạt động xây lắp | 111.734.575.526 | 111.734.575.526 | 33.862.408.994 | 33.862.408.994 |
| Công ty cổ phần Đầu tư công nghiệp Việt Hưng | 49.953.877.008 | 49.953.877.008 | - | - |
| Công ty TNHH Xây dựng và Thương mại Hồng Hàn | 22.545.144.536 | 22.545.144.536 | - | - |
| Các đối tượng khác | 39.235.553.982 | 39.235.553.982 | 33.862.408.994 | 33.862.408.994 |
| Phải trả hoạt động khác | 11.792.797.461 | 11.792.797.461 | 8.513.756.177 | 8.513.756.177 |
| Phải trả người bán là bên liên quan | 3.526.772.592 | 3.526.772.592 | 4.665.650.719 | 4.665.650.719 |
| Phải trả hoạt động kinh doanh BĐS | - | - | 138.217.622 | 138.217.622 |
| Phải trả hoạt động khác | 3.526.772.592 | 3.526.772.592 | 4.527.433.097 | 4.527.433.097 |
| (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) | (Chi tiết phải trả người bán là bên liên quan được thuyết minh tại thuyết minh số VIII.2) |
| Cộng | 185.065.047.845 | 185.065.047.845 | 123.007.383.785 | 123.007.383.785 |

---

### Câu 339 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Lợi nhuận thuần phân bổ cho cổ đông của CTCP Tập đoàn Đầu tư Địa ốc No Va (NVL) năm 2018 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `NVL` | Năm: `['2018']` | Scope: `unknown`
4. **Primary candidate**: `NVL_financial_statements_2018_consolidated`
5. **Alternative candidates**: `NVL_financial_statements_2019_consolidated, NVL_financial_statements_2018_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: consolidated
candidate_documents_requested:
  - NVL_financial_statements_2018_consolidated
  - NVL_financial_statements_2019_consolidated
candidate_documents_found:
  - NVL_financial_statements_2018_consolidated
  - NVL_financial_statements_2019_consolidated

required_evidence_slots:
  - lnst_phan_bo_co_dong_2018
covered_evidence_slots:
  - lnst_phan_bo_co_dong_2018
missing_evidence_slots:[]

calculation_formula: lnst_phan_bo_co_dong_2018 / 1e9
calculation_inputs:
  lnst_phan_bo_co_dong_2018: 3227004714155

source_raw_value: 3.227.004.714.155
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: 3227.004714155
```

#### Candidate Report: `NVL_financial_statements_2018_consolidated` (Table ID: `NVL_financial_statements_2018_consolidated|table_90`)
- **7. Tiêu đề bảng và đơn vị**: `Lãi cơ bản trên cổ phiếu được tính bằng hiệu của số lợi nhuận thuần phân bổ cho các cổ đông và số trích quỹ khen thưởng, phúc lợi chia cho số lượng bình quân gia quyền của số cổ phiếu phổ thông đang lưu hành trong năm, không bao gồm các cổ phiếu phổ thông được Tập đoàn mua lại và giữ làm cổ phiếu quỹ.` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận thuần phân bổ cho các cổ đông (VND)`
- **10. Giá trị AI chọn**: **`3.227.004.714.155`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NVL\2018\NVL_financial_statements_2018_consolidated\NVL_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NVL_financial_statements_2018_consolidated|table_90` | Trang: `69` | Vị trí trong TXT: `Dòng 1793-1793`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2018 | 2017 |
| Lợi nhuận thuần phân bổ cho các cổ đông (VND) | 3.227.004.714.155 | 2.033.481.810.322 |
| Cổ tức cổ phiếu ưu đãi (VND) | (20.490.000.000) | (20.490.000.000) |
| Lợi nhuận tính lãi cơ bản trên mỗi cổ phiếu (VND) | 3.206.514.714.155 | 2.012.991.810.322 |
| Bình quân số cổ phiếu phổ thông đang lưu hành (cổ phiếu) | 887.112.850 | 794.745.443 |
| Số lượng cổ phiếu ưu đãi bắt buộc chuyển đổi (cổ phiếu) | 20.490.000 | 20.490.000 |
| Bình quân số cổ phiếu phổ thông bao gồm cổ phiếu ưu đãi bắt buộc chuyển đổi (cổ phiếu) | 907.602.850 | 815.235.443 |
| Lãi cơ bản trên mỗi cổ phiếu (VND) | 3.533 | 2.469 |

#### Candidate Report: `NVL_financial_statements_2018_consolidated` (Table ID: `NVL_financial_statements_2018_consolidated|table_91`)
- **7. Tiêu đề bảng và đơn vị**: `Lãi suy giảm trên cổ phiếu được tính bằng hiệu của số lợi nhuận phân bổ cho các cổ đông và số trích quỹ khen thưởng, phúc lợi chia cho tổng của số bình quân gia quyền cổ phiếu phổ thông đang lưu hành trong năm và số lượng cổ phiếu phổ thông dự kiến được phát hành thêm trong nằm đến từ việc chuyển đổi công cụ tài chính khác sang cổ phiếu phổ thông.` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận thuần phân bổ cho các cổ đông (VND)`
- **10. Giá trị AI chọn**: **`3.227.004.714.155`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NVL\2018\NVL_financial_statements_2018_consolidated\NVL_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NVL_financial_statements_2018_consolidated|table_91` | Trang: `70` | Vị trí trong TXT: `Dòng 1810-1810`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2018 | 2017 |
| Lợi nhuận thuần phân bổ cho các cổ đông (VND) | 3.227.004.714.155 | 2.033.481.810.322 |
| Cổ tức cổ phiếu ưu đãi (VND) | (20.490.000.000) | (20.490.000.000) |
| Các khoản điều chỉnh (VND) (*) | 129.145.431.230 | - |
| Lợi nhuận tính lãi suy giảm trên cổ phiếu (VND) | 3.335.660.145.385 | 2.012.991.810.322 |
| Bình quân số cổ phiếu phổ thông đang lưu hành | 887.112.850 | 794.745.443 |
| Số lượng cổ phiếu ưu đãi bắt buộc chuyển đổi (cổ phiếu) | 20.490.000 | 20.490.000 |
| Số lượng cổ phiếu phổ thông tiềm năng (cổ phiếu) (*) | 76.658.408 | - |
| Bình quân số cổ phiếu phổ thông bao gồm cổ phiếu tiềm năng (cổ phiếu) | 984.261.258 | 815.235.443 |
| Lãi suy giảm trên mỗi cổ phiếu (VND) | 3.389 | 2.469 |

---

### Câu 359 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Lãi thuần từ hoạt động mua bán chứng khoán của Ngân hàng TMCP Quốc tế Việt Nam trong năm 2024 là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `VIB` | Năm: `['2024']` | Scope: `unknown`
4. **Primary candidate**: `VIB_financial_statements_2025_consolidated`
5. **Alternative candidates**: `VIB_financial_statements_2025_separate, VIB_financial_statements_2024_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: consolidated
candidate_documents_requested:
  - VIB_financial_statements_2024_consolidated
  - VIB_financial_statements_2025_consolidated
candidate_documents_found:
  - VIB_financial_statements_2025_consolidated
  - VIB_financial_statements_2024_consolidated

required_evidence_slots:
  - lai_thuan_mua_ban_ck_2024
covered_evidence_slots:
  - lai_thuan_mua_ban_ck_2024
missing_evidence_slots:[]

calculation_formula: lai_thuan_mua_ban_ck_2024
calculation_inputs:
  lai_thuan_mua_ban_ck_2024: 247.967

source_raw_value: 247.967
source_unit: triệu đồng
target_unit: triệu đồng
normalized_answer: 247.967
```

#### Candidate Report: `VIB_financial_statements_2025_consolidated` (Table ID: `VIB_financial_statements_2025_consolidated|table_62`)
- **7. Tiêu đề bảng và đơn vị**: `30. LÃI THUÀN TỪ MUA BÁN CHỨNG KHOÁN ĐẦU TƯ` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lãi thuần từ mua bán chứng khoán đầu tư`
- **10. Giá trị AI chọn**: **`247.967`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VIB\2025\VIB_financial_statements_2025_consolidated\VIB_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VIB_financial_statements_2025_consolidated|table_62` | Trang: `51` | Vị trí trong TXT: `Dòng 1650-1650`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2025triệu đồng | 2024triệu đồng |
| Thu nhập từ mua bán chứng khoán đầu tư | 546.473 | 421.004 |
| Chi phí về mua bán chứng khoán đầu tư | (468.199) | (139.451) |
| Hoàn nhập dự phòng chung cho chứng khoán sẵn sàng để bán | 1.500 | - |
| Hoàn nhập dự phòng chung chứng khoán đầu tư giữ đến ngày đáo hạn | - | 318 |
| Trích lập dự phòng cụ thể cho chứng khoán đầu tư giữ đến ngày đáo hạn | - | (33.904) |
| Lãi thuần từ mua bán chứng khoán đầu tư | 79.774 | 247.967 |

#### Candidate Report: `VIB_financial_statements_2025_separate` (Table ID: `VIB_financial_statements_2025_separate|table_65`)
- **7. Tiêu đề bảng và đơn vị**: `30. LÃI THUẦN TỪ MUA BÁN CHỨNG KHOÁN ĐẦU TƯ` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lãi thuần từ mua bán chứng khoán đầu tư`
- **10. Giá trị AI chọn**: **`247.967`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VIB\2025\VIB_financial_statements_2025_separate\VIB_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VIB_financial_statements_2025_separate|table_65` | Trang: `53` | Vị trí trong TXT: `Dòng 1667-1667`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2025triệu đồng | 2024triệu đồng |
| Thu nhập từ mua bán chứng khoán đầu tư | 546.473 | 421.004 |
| Chi phí về mua bán chứng khoán đầu tư | (468.199) | (139.451) |
| Hoàn nhập dự phòng chung cho chứng khoán đầu tư sẵn sàng để bán | 1.500 | - |
| Hoàn nhập dự phòng chung cho chứng khoán đầu tư giữ đến ngày đáo hạn | - | 318 |
| Trích lập dự phòng cụ thể cho chứng khoán đầu tư giữ đến ngày đáo hạn | - | (33.904) |
| Lãi thuần từ mua bán chứng khoán đầu tư | 79.774 | 247.967 |

---

### Câu 369 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Trong nhóm HPG, HSG, MSR và NKG, xét các công ty có hệ số thanh toán nhanh năm 2022 thấp hơn trung vị của nhóm. Công ty có mức thay đổi biên lợi nhuận gộp cao nhất từ năm 2022 sang năm 2023 có hệ số khả năng thanh toán lãi vay năm 2023 là bao nhiêu lần?
2. **Operation dự đoán**: `profit_margin`
3. **Các ticker, năm và scope cần tìm**: Ticker: `HPG, HSG, MSR, NKG` | Năm: `['2022', '2022', '2023', '2023']` | Scope: `unknown`
4. **Primary candidate**: `HPG_financial_statements_2023_separate`
5. **Alternative candidates**: `MSR_financial_statements_2022_separate, NKG_financial_statements_2023_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - HPG
  - HSG
  - MSR
  - NKG
candidate_documents_found:
  - HPG_financial_statements_2023_separate
  - MSR_financial_statements_2022_separate

required_evidence_slots:
  - he_so_thanh_toan_nhanh_2022_HPG_HSG_MSR_NKG
  - bien_lng_2022_2023
  - he_so_thanh_toan_lai_vay_2023
covered_evidence_slots:
  - partial_HPG_MSR
missing_evidence_slots:
  - he_so_thanh_toan_nhanh_all_4_companies_2022
  - bien_lng_all_4_companies_2022_2023
  - lai_vay_2023

calculation_formula: he_so_thanh_toan_lai_vay_2023(target_company)
calculation_inputs:{}

source_raw_value: N/A
source_unit: lần
target_unit: lần
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Hỏi 4 công ty, nhiều chỉ số và hai năm; cần tạo lại section evidence theo từng công ty x chỉ tiêu x năm

#### Candidate Report: `HPG_financial_statements_2023_separate` (Table ID: `HPG_financial_statements_2023_separate|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `ngày 22/12/2014 của Bộ Tài chính)` | Đơn vị: `lần`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Tiền thu lãi tiền gửi, cho vay và lợi nhuận từ các công ty con`
- **10. Giá trị AI chọn**: **`6.474.573.696.735`** (Đơn vị: `lần`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\HPG\2023\HPG_financial_statements_2023_separate\HPG_financial_statements_2023_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `HPG_financial_statements_2023_separate|table_5` | Trang: `11` | Vị trí trong TXT: `Dòng 261-261`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | Mã số | Thuyết minh | 2023 VND | 2022 VND |
| LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG KINH DOANH |
| Lợi nhuận trước thuế | 01 |  | 2.506.268.194.942 | 5.549.136.058.218 |
| Điều chỉnh cho các khoản |  |  |  |  |
| Khấu hao và phân bổ | 02 |  | 45.308.133.675 | 34.388.297.496 |
| Lỗ chênh lệch tỷ giá do đánh giá lại các khoản mục tiền tệ có gốc ngoại tệ | 04 |  | - | 73.345.304.823 |
| Lãi từ hoạt động đầu tư | 05 |  | (2.803.442.699.157) | (6.026.894.793.150) |
| Chi phí lãi vay | 06 |  | 143.338.073.560 | 220.079.424.136 |
| Lợi nhuận từ hoạt động kinh doanh trước những thay đổi vốn lưu động | 08 |  | (108.528.296.980) | (149.945.708.477) |
| Biến động các khoản phải thu | 09 |  | 79.616.522.447 | (79.997.328.350) |
| Biến động hàng tồn kho | 10 |  | - | 35.000.000 |
| Biến động các khoản phải trả và nợ phải trả khác | 11 |  | 25.497.421.925 | (55.245.348.263) |
| Biến động chi phí trả trước | 12 |  | (5.182.657.492) | 20.457.842.450 |
|  |  |  | (8.597.010.100) | (264.695.542.640) |
| Tiền lãi vay đã trả | 14 |  | (157.293.449.116) | (197.777.824.816) |
| Thuế thu nhập doanh nghiệp đã nộp | 15 |  | (1.455.023.636) | (88.166.124.046) |
| Tiền chi khác cho hoạt động kinh doanh | 17 |  | (297.732.043.909) | (210.741.492.980) |
| Lưu chuyển tiền thuần từ hoạt động kinh doanh | 20 |  | (465.077.526.761) | (761.380.984.482) |
| LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ | LU'U CHUYÊN TIÊN TỪ HOẠT ĐỘNG ĐẦU TỪ |
| Tiền chi mua tài sản cố định và tài sản dài hạn khác | 21 |  | (23.651.952.126) | (59.989.041.078) |
| Tiền thu từ thanh lý, nhượng bán tài sản cố định | 22 |  | 144.338.649.013 | 2.000.000.000 |
| Tiền chi cho vay, mua các công cụ nợ của các đơn vị khác | 23 |  | (3.138.200.000.000) | (9.850.921.643.835) |
| Tiền thu hồi cho vay, bán lại các công cụ nợ của các đơn vị khác | 24 |  | 7.342.421.643.835 | 5.978.300.000.000 |
| Tiền chi đầu tư góp vốn vào các đơn vị khác | 25 |  | (6.500.000.000.000) | (4.617.000.000.000) |
| Tiền thu lãi tiền gửi, cho vay và lợi nhuận từ các công ty con | 27 |  | 6.474.573.696.735 | 10.042.360.888.951 |
| Lưu chuyển tiền thuần từ hoạt động đầu tư | 30 |  | 4.299.482.037.457 | 1.494.750.204.038 |

#### Candidate Report: `MSR_financial_statements_2022_separate` (Table ID: `MSR_financial_statements_2022_separate|table_16`)
- **7. Tiêu đề bảng và đơn vị**: `(a) Vay và trái phiếu ngắn hạn` | Đơn vị: `nghìn đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Tiền thu lãi tiền gửi, cho vay và lợi nhuận từ các công ty con`
- **10. Giá trị AI chọn**: **`6.474.573.696.735`** (Đơn vị: `lần`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MSR\2022\MSR_financial_statements_2022_separate\MSR_financial_statements_2022_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MSR_financial_statements_2022_separate|table_16` | Trang: `21` | Vị trí trong TXT: `Dòng 683-683`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | 1/1/2022 | 1/1/2022 | Biến động trong năm | Biến động trong năm | 31/12/2022Giá trị ghi sổ và sốcó khả năng trả nợ(Thuyết minh 2(c))Nghìn VND |
|  | Giá trị ghi sổ và sốcó khả năng trả nợNghìn VND | TăngNghìn VND | GiảmNghìn VND |  | 31/12/2022Giá trị ghi sổ và sốcó khả năng trả nợ(Thuyết minh 2(c))Nghìn VND |
| Vay ngắn hạn (*) | 21.200.000 | - | - | 21.200.000 |  |
| Trái phiếu dài hạn đến hạntrả (Thuyết minh 10(b)) | - | 1.500.000.000 | - | 1.500.000.000 |  |
|  | 21.200.000 | 1.500.000.000 | - | 1.521.200.000 |  |

---

### Câu 385 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Trong các doanh nghiệp ngành Thực phẩm (bao gồm các công ty DBC, MPC, MSN, OGC, QNS) có LNST dương và CFO dương liên tục trong hai năm 2023-2024, tốc độ tăng trưởng doanh thu thuần bình quân năm 2024 là bao nhiêu phần trăm?
2. **Operation dự đoán**: `growth_rate`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DBC, MPC, MSN, OGC, QNS` | Năm: `['2023', '2024', '2024']` | Scope: `unknown`
4. **Primary candidate**: `MPC_financial_statements_2023_consolidated`
5. **Alternative candidates**: `MPC_financial_statements_2024_consolidated, OGC_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - DBC
  - MPC
  - MSN
  - OGC
  - QNS
candidate_documents_found:
  - MPC_financial_statements_2023_consolidated
  - MPC_financial_statements_2024_consolidated

required_evidence_slots:
  - lnst_2023_2024_5_companies
  - cfo_2023_2024_5_companies
  - dtt_2023_2024_filtered_companies
covered_evidence_slots:
  - partial_MPC
missing_evidence_slots:
  - lnst_cfo_dtt_all_5_companies_2023_2024

calculation_formula: avg(growth_dtt_2024_i for i in filtered_companies)
calculation_inputs:{}

source_raw_value: N/A
source_unit: %
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Lọc 5 doanh nghiệp thực phẩm có LNST dương và CFO dương 2 năm 2023-2024

#### Candidate Report: `MPC_financial_statements_2023_consolidated` (Table ID: `MPC_financial_statements_2023_consolidated|table_16`)
- **7. Tiêu đề bảng và đơn vị**: `Tại ngày 31 tháng 12 năm 2023, Công ty có 16 công ty con và 2 công ty liên kết (1/1/2023: 16 công ty con và 2 công ty liên kết) chi tiết như sau:` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6`
- **9. Dòng AI chọn**: `Sản xuất, cung cấp và kinh doanh giống thủy sản; chế biến, bảo quản các sản phẩm thủy sản; kinh doanh thực phẩm và nguyên vật liệu phục vụ ngành chăn nuôi gia súc, gia cầm và nuôi trồng thủy sản.`
- **10. Giá trị AI chọn**: **`99,78%`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MPC\2023\MPC_financial_statements_2023_consolidated\MPC_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MPC_financial_statements_2023_consolidated|table_16` | Trang: `19` | Vị trí trong TXT: `Dòng 517-517`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 |
| --- | --- | --- | --- | --- | --- | --- |
| STT | Công ty con | Hoạt động chính | % quyền biểu quyết | % quyền biểu quyết | % lợi ích kinh tế | % lợi ích kinh tế |
| STT | Công ty con | Hoạt động chính | 31/12/2023 | 1/1/2023 | 31/12/2023 | 1/1/2023 |
| 1. | Mseafood Corporation | Kinh doanh các sản phẩm thủy sản. | 90,00% | 90,00% | 90,00% | 90,00% |
| 2. | Công ty Cổ phần Thủy sản Minh Phú Hậu Giang | Chế biến và kinh doanh bột cá, các sản phẩm thủy sản, đầu cá sinh học; kinh doanh hàng hóa, nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản; đầu tư và kinh doanh cơ sở hạ tầng; xây dựng các công trình công nghiệp và dân dụng. | 98,27% | 98,27% | 98,27% | 98,27% |
| 3. | Công ty TNHH Chế biến Thủy sản Minh Quí (i) | Chế biến và kinh doanh các sản phẩm thủy sản, nhập khẩu nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 97,50% | 97,50% | 97,50% | 97,50% |
| 4. | Công ty TNHH Chế biến Thủy sản Minh Phát (i) | Chế biến và kinh doanh các sản phẩm thủy sản, nhập khẩu nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 99,17% | 99,17% | 99,17% | 99,17% |
| 5. | Công ty TNHH Thủy hải sản Minh Phú – Kiên Giang (i) | Nuôi trồng thủy sản; chế biến, bảo quản các sản phẩm thủy sản; sản xuất giống thủy sản; kinh doanh máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 99,89% | 99,89% | 99,89% | 99,89% |
| 6. | Công ty TNHH Sản xuất giống thủy sản Minh Phú (i) | Sản xuất, cung cấp và kinh doanh giống thủy sản; chế biến, bảo quản các sản phẩm thủy sản; kinh doanh thực phẩm và nguyên vật liệu phục vụ ngành chăn nuôi gia súc, gia cầm và nuôi trồng thủy sản. | 99,78% | 99,78% | 99,78% | 99,78% |

#### Candidate Report: `MPC_financial_statements_2024_consolidated` (Table ID: `MPC_financial_statements_2024_consolidated|table_10`)
- **7. Tiêu đề bảng và đơn vị**: `Thuyết minh báo cáo tài chính hợp nhất cho năm kết thúc ngày 31 tháng 12 năm 2024 (tiếp theo)` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6`
- **9. Dòng AI chọn**: `Sản xuất, cung cấp và kinh doanh giống thủy sản; chế biến, bảo quản các sản phẩm thủy sản; kinh doanh thực phẩm và nguyên vật liệu phục vụ ngành chăn nuôi gia súc, gia cầm và nuôi trồng thủy sản.`
- **10. Giá trị AI chọn**: **`99,78%`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MPC\2024\MPC_financial_statements_2024_consolidated\MPC_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MPC_financial_statements_2024_consolidated|table_10` | Trang: `18` | Vị trí trong TXT: `Dòng 501-501`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 |
| --- | --- | --- | --- | --- | --- | --- |
| STT | Công ty con | Hoạt động chính | % quyền biểu quyết | % quyền biểu quyết | % lợi ích kinh tế | % lợi ích kinh tế |
| STT | Công ty con | Hoạt động chính | 31/12/2024 | 1/1/2024 | 31/12/2024 | 1/1/2024 |
| 1. | Mseafood Corporation | Kinh doanh các sản phẩm thủy sản. | 90,00% | 90,00% | 90,00% | 90,00% |
| 2. | Công ty Cổ phần Thủy sảnMinh Phú Hậu Giang | Chế biến và kinh doanh bột cá, các sản phẩm thủy sản, đầu cá sinh học; kinh doanh hàng hóa, nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản; đầu tư và kinh doanh cơ sở hạ tầng; xây dựng các công trình công nghiệp và dân dụng. | 98,27% | 98,27% | 98,27% | 98,27% |
| 3. | Công ty TNHH Chế biến Thủy sản Minh Quí (iii) | Chế biến và kinh doanh các sản phẩm thủy sản, nhập khẩu nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 99,50% | 97,50% | 99,50% | 97,50% |
| 4. | Công ty TNHH Chế biến Thủy sản Minh Phát | Chế biến và kinh doanh các sản phẩm thủy sản, nhập khẩu nguyên vật liệu, máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 99,17% | 99,17% | 99,17% | 99,17% |
| 5. | Công ty TNHH Thủy hải sảnMinh Phú – Kiên Giang | Nuôi trồng thủy sản; chế biến, bảo quản các sản phẩm thủy sản; sản xuất giống thủy sản; kinh doanh máy móc và thiết bị phục vụ ngành nuôi trồng thủy sản. | 99,89% | 99,89% | 99,89% | 99,89% |
| 6. | Công ty TNHH Sản xuất giống thủy sản Minh Phú (i) | Sản xuất, cung cấp và kinh doanh giống thủy sản; chế biến, bảo quản các sản phẩm thủy sản; kinh doanh thực phẩm và nguyên vật liệu phục vụ ngành chăn nuôi gia súc, gia cầm và nuôi trồng thủy sản. | 99,78% | 99,78% | 99,78% | 99,78% |

---

### Câu 406 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Trong năm 2024, các doanh nghiệp ngành thực phẩm (bao gồm các công ty DBC, MSN, OGC) có lợi nhuận sau thuế dương và hệ số chuyển đổi lợi nhuận (CFO/LNST) lớn hơn 1 đạt tốc độ tăng trưởng tài sản dài hạn bình quân là bao nhiêu phần trăm so với năm 2023?
2. **Operation dự đoán**: `growth_rate`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DBC, MSN, OGC` | Năm: `['2024', '2023']` | Scope: `unknown`
4. **Primary candidate**: `OGC_financial_statements_2025_consolidated`
5. **Alternative candidates**: `OGC_financial_statements_2024_consolidated, OGC_financial_statements_2024_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - DBC
  - MSN
  - OGC
candidate_documents_found:
  - OGC_financial_statements_2025_consolidated
  - OGC_financial_statements_2024_consolidated

required_evidence_slots:
  - lnst_2024_3_companies
  - cfo_2024_3_companies
  - tai_san_dai_han_2023_2024_3_companies
covered_evidence_slots:
  - partial_OGC
missing_evidence_slots:
  - lnst_cfo_tsdh_all_3_companies

calculation_formula: avg(growth_tsdh_2024_i for i in filtered_companies)
calculation_inputs:{}

source_raw_value: N/A
source_unit: %
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Lọc 3 doanh nghiệp thực phẩm có LNST > 0 và CFO/LNST > 1 năm 2024

#### Candidate Report: `OGC_financial_statements_2025_consolidated` (Table ID: `OGC_financial_statements_2025_consolidated|table_51`)
- **7. Tiêu đề bảng và đơn vị**: `Trong năm, Công ty thực hiện trình bày lại lãi cơ bản trên cổ phiếu cho năm tài chính kết thúc ngày 31/12/2024 do Công ty con gián tiếp của Công ty là Công ty Cổ phần Bánh Givral thực hiện phân phối quỹ khen thưởng phúc lợi, cụ thể thay đổi như sau:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế của cổ đông không kiểm soát`
- **10. Giá trị AI chọn**: **`95.849.463.177`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\OGC\2025\OGC_financial_statements_2025_consolidated\OGC_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `OGC_financial_statements_2025_consolidated|table_51` | Trang: `48` | Vị trí trong TXT: `Dòng 2044-2044`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 |
| --- | --- | --- | --- |
|  | Năm 2024VNDĐã trình bày | Năm 2024VND(Trình bày lại) | Chênh lệchVND |
| Lợi nhuận kế toán sau thuế thu nhập doanh nghiệp | 215.147.294.010 | 215.147.294.010 | - |
| Lợi nhuận sau thuế của cổ đông không kiểm soát | 95.849.463.177 | 95.849.463.177 | - |
| Các khoản điều chỉnh tăng | - | - | - |
| Các khoản điều chỉnh giảm | - | (1.063.341.823) | (1.063.341.823) |
| Trích quỹ khen thưởng, phúc lợi tại Công ty con | - | (1.063.341.823) | (1.063.341.823) |
| Lợi nhuận phân bổ cho Cổ đông Công ty mẹ sở hữu cổ phiếu phổ thông | 119.297.830.833 | 118.234.489.010 | (1.063.341.823) |
| Cổ phiếu phổ thông đang lưu hành bình quân trong kỳ (cổ phiếu) | 299.999.999 | 299.999.999 | - |
| Lãi cơ bản trên cổ phiếu (VND/cổ phiếu) | 398 | 394 | (4) |

#### Candidate Report: `OGC_financial_statements_2024_consolidated` (Table ID: `OGC_financial_statements_2024_consolidated|table_53`)
- **7. Tiêu đề bảng và đơn vị**: `Trong năm, Công ty thực hiện trình bày lại lãi cơ bản trên cổ phiếu cho năm tài chính kết thúc ngày 31/12/2023 do Công ty con của Công ty là Công ty Cổ phần Bánh Girval thực hiện phân phối quỹ khen thưởng phúc lợi, cụ thể thay đổi như sau:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế của cổ đông không kiểm soát`
- **10. Giá trị AI chọn**: **`95.849.463.177`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\OGC\2024\OGC_financial_statements_2024_consolidated\OGC_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `OGC_financial_statements_2024_consolidated|table_53` | Trang: `52` | Vị trí trong TXT: `Dòng 2059-2059`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 |
| --- | --- | --- | --- |
|  | Năm 2023VNDĐã trình bày | Năm 2023VND(Trình bày lại) | Chênh lệch |
| Lợi nhuận kế toán sau thuế thu nhập doanh nghiệp | 141.260.936.288 | 141.260.936.288 | - |
| Lợi nhuận sau thuế của cổ đông không kiểm soát | 47.180.493.964 | 47.180.493.964 | - |
| Các khoản điều chỉnh tăng |  | - |  |
| Các khoản điều chỉnh giảm | (7.841.978.256) | (9.216.611.166) | (1.374.632.910) |
| Điều chỉnh do thay đổi tỷ lệ lợi ích tại Công ty con | (7.841.978.256) | (7.841.978.256) | - |
| Trích quỹ khen thưởng, phúc lợi tại Công ty con | - | (1.374.632.910) | (1.374.632.910) |
| Lợi nhuận phân bổ cho Cổ đông Công ty mẹ sở hữu cổ phiếu phổ thông | 86.238.464.068 | 84.863.831.158 | (1.374.632.910) |
| Cổ phiếu phổ thông đang lưu hành bình quân trong kỳ (cổ phiếu) | 299.999.999 | 299.999.999 | - |
| Lãi cơ bản trên cổ phiếu (VND/cổ phiếu) | 287,46 | 282,88 | (4,58) |

---

### Câu 466 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Năm 2022, trong 10 mã cổ phiếu ASM, DBC, MCH, MML, MPC, MSN, OGC, QNS, VNM và VSF, các doanh nghiệp có tỷ lệ nợ phải trả trên vốn chủ sở hữu thấp hơn trung vị và có lợi nhuận sau thuế dương đóng góp bao nhiêu phần trăm vào tổng lợi nhuận sau thuế dương của toàn bộ nhóm?
2. **Operation dự đoán**: `ratio`
3. **Các ticker, năm và scope cần tìm**: Ticker: `ASM, DBC, MCH, MML, MPC, MSN, OGC, QNS, VNM, VSF` | Năm: `['2022']` | Scope: `unknown`
4. **Primary candidate**: `ASM_financial_statements_2023_consolidated`
5. **Alternative candidates**: `ASM_financial_statements_2023_separate, VSF_financial_statements_2022_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - ASM
  - DBC
  - MCH
  - MML
  - MPC
  - MSN
  - OGC
  - QNS
  - VNM
  - VSF
candidate_documents_found:
  - ASM_financial_statements_2023_consolidated
  - ASM_financial_statements_2023_separate

required_evidence_slots:
  - no_phai_tra_10_companies_2022
  - vcsh_10_companies_2022
  - lnst_10_companies_2022
covered_evidence_slots:
  - partial_ASM
missing_evidence_slots:
  - no_phai_tra_vcsh_lnst_all_10_companies_2022

calculation_formula: sum(lnst_i for i in filtered) / sum(lnst_j for j in all_positive) * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: %
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần nợ phải trả, vốn chủ sở hữu và LNST của 10 công ty năm 2022

#### Candidate Report: `ASM_financial_statements_2023_consolidated` (Table ID: `ASM_financial_statements_2023_consolidated|table_15`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `- Cổ tức, lợi nhuận đã trả cho chủ sở hữu`
- **10. Giá trị AI chọn**: **`(637.424.518.120)`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ASM\2023\ASM_financial_statements_2023_consolidated\ASM_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ASM_financial_statements_2023_consolidated|table_15` | Trang: `16` | Vị trí trong TXT: `Dòng 515-515`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | Chỉ tiêu | Thuyết minh | Năm nay | Năm 2022 |
|  | III. Lưu chuyển tiền từ hoạt động tài chính |  |  |  |
| 31 | - Tiền thu từ phát hành cổ phiếu, nhận vốn góp của chủ sở hữu |  |  | 15.500.000.000 |
| 32 | - Tiền chi trả vốn góp cho các chủ sở hữu, mua lại cổ phiếu của doanh nghiệp đã phát hành |  |  |  |
| 33 | - Tiền thu từ đi vay |  | 17.267.448.054.598 | 13.713.227.519.100 |
| 34 | - Tiền trả nợ gốc vay |  | (16.195.280.370.344) | (11.948.764.990.072) |
| 35 | - Tiền trả nợ gốc thuê tài chính |  | (89.959.031.467) | (93.538.359.309) |
| 36 | - Cổ tức, lợi nhuận đã trả cho chủ sở hữu |  | (32.966.778.849) | (637.424.518.120) |
| 40 | Lưu chuyển tiền thuần từ hoạt động tài chính |  | 949.241.873.938 | 1.048.999.651.599 |
| 50 | Lưu chuyển tiền thuần trong năm |  | 517.336.276.472 | 257.394.716.002 |
| 60 | Tiền và tương đương tiền đầu năm |  | 847.857.871.091 | 586.000.201.848 |
|  | Ảnh hưởng của thay đổi tỷ giá hối đoái quy đổi ngoại tệ |  | (170.706.816) | 4.462.953.241 |
| 70 | Tiền và tương đương tiền cuối năm |  | 1.365.023.440.747 | 847.857.871.091 |

#### Candidate Report: `ASM_financial_statements_2023_separate` (Table ID: `ASM_financial_statements_2023_separate|table_12`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `- Cổ tức, lợi nhuận đã trả cho chủ sở hữu`
- **10. Giá trị AI chọn**: **`(637.424.518.120)`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ASM\2023\ASM_financial_statements_2023_separate\ASM_financial_statements_2023_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ASM_financial_statements_2023_separate|table_12` | Trang: `16` | Vị trí trong TXT: `Dòng 471-471`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | Chỉ tiêu | Thuyết minh | Năm nay | Năm trước |
|  | III. Lưu chuyển tiền từ hoạt động tài chính |  |  |  |
| 31 | - Tiền thu từ phát hành cổ phiếu, nhận vốn góp của chủ sở hữu |  |  |  |
| 32 | - Tiền chỉ trả vốn góp cho các chủ sở hữu, mua lại cổ phiếu của doanh nghiệp đã phát hành |  |  |  |
| 33 | - Tiền thu từ đi vay |  | 7.532.313.995.054 | 5.654.711.216.386 |
| 34 | - Tiền trả nợ gốc vay |  | (7.069.246.926.648) | (4.030.266.574.950) |
| 35 | - Tiền trả nợ gốc thuê tài chính |  |  | (799.809.236) |
| 36 | - Cổ tức, lợi nhuận đã trả cho chủ sở hữu |  | (24.768.465.175) | (479.049.288.575) |
| 40 | Lưu chuyển tiền thuần từ hoạt động tài chính |  | 438.298.603.231 | 1.144.595.543.625 |
| 50 | Lưu chuyển tiền thuần trong năm |  | (14.292.593.466) | (20.106.186.565) |
| 60 | Tiền và tương đương tiền đầu năm |  | 150.889.520.623 | 170.982.479.052 |
| 61 | Ảnh hưởng của thay đổi tỷ giá hối đoái quy đổi ngoại tệ |  | 18.993.567 | 13.228.136 |
| 70 | Tiền và tương đương tiền cuối năm |  | 136.615.920.724 | 150.889.520.623 |

---

### Câu 471 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Năm 2016, trong bốn mã cổ phiếu AAA, DCM, DPM và GVR, tổng doanh thu thuần của các công ty có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10% là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `ratio`
3. **Các ticker, năm và scope cần tìm**: Ticker: `AAA, DCM, DPM, GVR` | Năm: `['2016']` | Scope: `unknown`
4. **Primary candidate**: `DCM_financial_statements_2016_consolidated`
5. **Alternative candidates**: `DCM_financial_statements_2016_separate, AAA_financial_statements_2016_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - AAA
  - DCM
  - DPM
  - GVR
candidate_documents_found:
  - DCM_financial_statements_2016_consolidated
  - DCM_financial_statements_2016_separate

required_evidence_slots:
  - lnst_4_companies_2016
  - dtt_4_companies_2016
covered_evidence_slots:
  - partial_DCM
missing_evidence_slots:
  - lnst_dtt_all_4_companies_2016

calculation_formula: sum(dtt_i for i in companies if lnst_i / dtt_i > 0.10) / 1e12
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần kiểm tra tỷ lệ LNST/DTT của 4 mã cổ phiếu năm 2016

#### Candidate Report: `DCM_financial_statements_2016_consolidated` (Table ID: `DCM_financial_statements_2016_consolidated|table_43`)
- **7. Tiêu đề bảng và đơn vị**: `32. LÃI CƠ BẢN TRÊN CỔ PHIẾU` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế thu nhập doanh nghiệp`
- **10. Giá trị AI chọn**: **`619.831.354.510`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DCM\2016\DCM_financial_statements_2016_consolidated\DCM_financial_statements_2016_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DCM_financial_statements_2016_consolidated|table_43` | Trang: `38` | Vị trí trong TXT: `Dòng 1161-1161`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Năm nay | Từ ngày 15/01/2015đến ngày 31/12/2015 |
|  | VND | VND |
| Lợi nhuận sau thuế thu nhập doanh nghiệp | 619.831.354.510 | 708.078.630.765 |
| - Trích Quỹ Khen thưởng, phúc lợi | (84.675.722.036) | (85.773.133.714) |
| Lợi nhuận để tính lãi cơ bản trên cổ phiếu | 535.155.632.474 | 622.305.497.051 |
| Số cổ phiếu phổ thông bình quân lưu hành trong năm | 529.400.000 | 529.400.000 |
| Lãi cơ bản trên cổ phiếu | 1.011 | 1.175 |

#### Candidate Report: `DCM_financial_statements_2016_separate` (Table ID: `DCM_financial_statements_2016_separate|table_41`)
- **7. Tiêu đề bảng và đơn vị**: `32. LÃI CƠ BẢN TRÊN CỔ PHIẾU` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế thu nhập doanh nghiệp`
- **10. Giá trị AI chọn**: **`619.831.354.510`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DCM\2016\DCM_financial_statements_2016_separate\DCM_financial_statements_2016_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DCM_financial_statements_2016_separate|table_41` | Trang: `37` | Vị trí trong TXT: `Dòng 1084-1084`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Năm nay | Từ ngày 15/01/2015đến ngày 31/12/2015 |
|  | VND | VND |
| Lợi nhuận sau thuế thu nhập doanh nghiệp | 619.298.648.713 | 706.845.129.637 |
| - Trích Quỹ Khen thưởng, phúc lợi | (83.884.863.773) | (84.821.415.556) |
| Lợi nhuận để tính lãi cơ bản trên cổ phiếu | 535.413.784.940 | 622.023.714.081 |
| Số cổ phiếu phổ thông bình quân lưu hành trong năm | 529.400.000 | 529.400.000 |
| Lãi cơ bản trên cổ phiếu | 1.011 | 1.175 |

---

### Câu 476 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng và chi phí quản lý doanh nghiệp tăng bao nhiêu %?
2. **Operation dự đoán**: `growth_rate`
3. **Các ticker, năm và scope cần tìm**: Ticker: `BSR, PLX, PVT` | Năm: `['2021', '2022']` | Scope: `unknown`
4. **Primary candidate**: `BSR_financial_statements_2021_consolidated`
5. **Alternative candidates**: `PVT_financial_statements_2023_consolidated, PLX_financial_statements_2023_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - BSR
  - PLX
  - PVT
candidate_documents_found:
  - BSR_financial_statements_2021_consolidated
  - PVT_financial_statements_2023_consolidated

required_evidence_slots:
  - dtt_2021_2022_3_companies
  - cp_bh_qldn_2021_2022_target_company
covered_evidence_slots:
  - partial_BSR_PVT
missing_evidence_slots:
  - dtt_cp_all_3_companies_2021_2022

calculation_formula: (cp_2022 - cp_2021) / cp_2021 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: %
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần so sánh tăng trưởng doanh thu thuần của BSR, PLX, PVT giai đoạn 2021-2022

#### Candidate Report: `BSR_financial_statements_2021_consolidated` (Table ID: `BSR_financial_statements_2021_consolidated|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Chi phí quản lý doanh nghiệp`
- **10. Giá trị AI chọn**: **`406.693.387.067`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\BSR\2021\BSR_financial_statements_2021_consolidated\BSR_financial_statements_2021_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `BSR_financial_statements_2021_consolidated|table_5` | Trang: `9` | Vị trí trong TXT: `Dòng 595-595`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | CHỈ TIÊU | Mã số | Thuyết minh | Năm nay | Năm trước |
| 1. | Doanh thu bán hàng và cung cấp dịch vụ | 01 | 24 | 101.114.077.419.627 | 57.959.112.673.412 |
| 2. | Các khoản giảm trừ doanh thu | 02 | 24 | 34.042.161.497 | - |
| 3. | Doanh thu thuần về bán hàng và cung cấp dịch vụ (10=01-02) | 10 | 24 | 101.080.035.258.130 | 57.959.112.673.412 |
| 4. | Giá vốn hàng bán và dịch vụ cung cấp | 11 | 25 | 93.381.313.715.080 | 60.183.939.693.526 |
| 5. | Lợi nhuận/(lỗ) gộp về bán hàng và cung cấp dịch vụ (20=10-11) | 20 |  | 7.698.721.543.050 | (2.224.827.020.114) |
| 6. | Doanh thu hoạt động tài chính | 21 | 27 | 1.014.896.787.839 | 666.178.306.758 |
| 7. | Chi phí tài chính | 22 | 28 | 619.255.475.339 | 497.659.186.225 |
|  | - Trong đó: Chi phí lãi vay | 23 |  | 406.811.371.357 | 325.082.824.759 |
| 8. | Chi phí bán hàng | 25 | 29 | 781.029.744.856 | 551.873.123.765 |
| 9. | Chi phí quản lý doanh nghiệp | 26 | 29 | 406.693.387.067 | 269.294.376.639 |
| 10. | Lợi nhuận/(lỗ) thuần từ hoạt động kinh doanh (30=20+(21-22)-(25+26)) | 30 |  | 6.906.639.723.627 | (2.877.475.399.985) |
| 11. | Thu nhập khác | 31 | 30 | 35.032.613.512 | 25.771.539.027 |
| 12. | Chi phí khác | 32 | 31 | 995.701.929 | 723.577.572 |
| 13. | Lợi nhuận khác (40=31-32) | 40 |  | 34.036.911.583 | 25.047.961.455 |
| 14. | Tổng lợi nhuận/(lỗ) kế toán trước thuế (50=30+40) | 50 |  | 6.940.676.635.210 | (2.852.427.438.530) |
| 15. | Chi phí thuế thu nhập doanh nghiệp hiện hành | 51 | 32 | 302.761.744.904 | 2.001.392.078 |
| 16. | (Thu nhập)/chi phí thuế thu nhập doanh nghiệp hoãn lại | 52 | 33 | (45.624.962.070) | 3.698.671.766 |
| 17. | Lợi nhuận/(lỗ) sau thuế thu nhập doanh nghiệp (60=50-51-52)Trong đó: | 60 |  | 6.683.539.852.376 | (2.858.127.502.374) |
| 17.1. | Lợi nhuận/(lỗ) sau thuế của cổ đông của Công ty mẹ | 61 |  | 6.715.504.313.658 | (2.818.841.515.440) |
| 17.2. | (Lỗ) sau thuế của cổ đông không kiểm soát | 62 |  | (31.964.461.282) | (39.285.986.934) |
| 18. | Lãi/(lỗ) cơ bản trên cổ phiếu | 70 | 34 |  | (910) |
|  |  |  |  |  |  |
| Lê Thị Hồng TrâmNgười lập biểu | Lê Thị Hồng TrâmNgười lập biểu | Bạch Đức LongKế toán trường | Bạch Đức LongKế toán trường | Bửi Ngọc DươngTổng Giám đốc | Bửi Ngọc DươngTổng Giám đốc |

#### Candidate Report: `PVT_financial_statements_2023_consolidated` (Table ID: `PVT_financial_statements_2023_consolidated|table_6`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Chi phí quản lý doanh nghiệp`
- **10. Giá trị AI chọn**: **`406.693.387.067`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\PVT\2023\PVT_financial_statements_2023_consolidated\PVT_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `PVT_financial_statements_2023_consolidated|table_6` | Trang: `10` | Vị trí trong TXT: `Dòng 313-313`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | CHỈ TIÊU | Mã số | Thuyết minh | Năm nay | Năm trước |
| 1. | Doanh thu bán hàng và cung cấp dịch vụ | 01 |  | 9.555.979.392.223 | 9.047.363.208.116 |
| 2. | Doanh thu thuần về bán hàng và cung cấp dịch vụ (10=01) | 10 | 26 | 9.555.979.392.223 | 9.047.363.208.116 |
| 3. | Giá vốn hàng bán và dịch vụ cung cấp | 11 | 27 | 7.717.483.802.689 | 7.392.334.482.981 |
| 4. | Lợi nhuận gộp về bán hàng và cung cấp dịch vụ (20=10-11) | 20 |  | 1.838.495.589.534 | 1.655.028.725.135 |
| 5. | Doanh thu hoạt động tài chính | 21 | 29 | 370.986.529.940 | 221.015.971.674 |
| 6. | Chi phí tài chính | 22 | 30 | 466.304.340.149 | 314.025.500.758 |
|  | - Trong đó: Chi phí lãi vay | 23 |  | 355.216.330.968 | 214.451.792.020 |
| 7. | Phần lãi trong công ty liên kết | 24 | 13 | 26.416.860.462 | 27.864.503.193 |
| 8. | Chi phí bán hàng | 25 | 31 | 13.386.162.080 | 12.873.930.300 |
| 9. | Chi phí quản lý doanh nghiệp | 26 | 31 | 410.025.680.845 | 407.652.508.769 |
| 10. | Lợi nhuận thuần từ hoạt động kinh doanh (30=20+24+(21-22)-(25+26)) | 30 |  | 1.346.182.796.862 | 1.169.357.260.175 |
| 11. | Thu nhập khác | 31 |  | 208.512.533.328 | 308.543.209.056 |
| 12. | Chi phí khác | 32 |  | 6.084.210.403 | 21.028.738.061 |
| 13. | Lợi nhuận khác (40=31-32) | 40 | 32 | 202.428.322.925 | 287.514.470.995 |
| 14. | Tổng lợi nhuận kế toán trước thuế (50=30+40) | 50 |  | 1.548.611.119.787 | 1.456.871.731.170 |
| 15. | Chi phí thuế thu nhập doanh nghiệp hiện hành | 51 | 33 | 310.113.727.002 | 288.761.717.516 |
| 16. | Chi phí thuế thu nhập doanh nghiệp hoãn lại | 52 | 15 | 16.996.697.214 | 12.262.929.912 |
| 17. | Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52) | 60 |  | 1.221.500.695.571 | 1.155.847.083.742 |
|  | Phân bổ cho: |  |  |  |  |
|  | - Lợi nhuận sau thuế của cổ đông của Công ty mẹ |  |  | 972.443.846.631 | 857.338.779.296 |
|  | - Lợi nhuận sau thuế của cổ đông không kiểm soát |  |  | 249.056.848.940 | 298.508.304.446 |
| 18. | Lãi cơ bản trên cổ phiếu | 70 | 34 | 2.829 | 2.494 |
| 19. | Lãi suy giảm trên cổ phiếu | 71 | 34 | 2.338 | 2.061 |

---

### Câu 481 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Trong giai đoạn 2022–2024 của CTCP Tập đoàn C.E.O, trong các năm có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10%, doanh thu thuần thấp nhất là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `minimum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `CEO` | Năm: `['2022', '2024']` | Scope: `unknown`
4. **Primary candidate**: `CEO_financial_statements_2023_consolidated`
5. **Alternative candidates**: `CEO_financial_statements_2022_separate, CEO_financial_statements_2023_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - CEO_financial_statements_2022_consolidated
  - CEO_financial_statements_2023_consolidated
  - CEO_financial_statements_2024_consolidated
candidate_documents_found:
  - CEO_financial_statements_2023_consolidated
  - CEO_financial_statements_2022_separate

required_evidence_slots:
  - dtt_2022
  - lnst_2022
  - dtt_2023
  - lnst_2023
  - dtt_2024
  - lnst_2024
covered_evidence_slots:
  - dtt_2023
  - lnst_2023
missing_evidence_slots:
  - dtt_2022
  - lnst_2022
  - dtt_2024
  - lnst_2024

calculation_formula: min(dtt_i for i in [2022, 2023, 2024] if lnst_i/dtt_i > 0.10)
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung bảng kết quả kinh doanh hợp nhất cho cả 3 năm 2022, 2023, 2024

#### Candidate Report: `CEO_financial_statements_2023_consolidated` (Table ID: `CEO_financial_statements_2023_consolidated|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `Cho năm tài chính kết thúc ngày 31/12/2023` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52)`
- **10. Giá trị AI chọn**: **`310.615.310.502`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\CEO\2023\CEO_financial_statements_2023_consolidated\CEO_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `CEO_financial_statements_2023_consolidated|table_4` | Trang: `9` | Vị trí trong TXT: `Dòng 300-300`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
| Chỉ tiêu | Chỉ tiêu | Mã số | Thuyết minh | Năm 2023 | Đơn vị tính: VND Năm 2022 |
| 1 | Doanh thu bán hàng và cung cấp dịch vụ | 01 | VI.1. | 1.393.477.022.200 | 2.549.015.672.158 |
| 2 | Các khoản giảm trừ doanh thu | 02 | VI.2. | 4.462.909 | 17.101.473 |
| 3 | Doanh thu thuần bán hàng và cung cấp dịch vụ (10=01-02) | 10 |  | 1.393.472.559.291 | 2.548.998.570.685 |
| 4 | Giá vốn hàng bán | 11 | VI.3. | 960.432.094.097 | 1.636.738.217.215 |
| 5 | Lợi nhuận gộp về bán hàng và cung cấp dịch vụ (20=10-11) | 20 |  | 433.040.465.194 | 912.260.353.470 |
| 6 | Doanh thu hoạt động tài chính | 21 | VI.4. | 34.822.255.885 | 51.734.978.990 |
| 7 | Chi phí tài chính | 22 | VI.5. | 48.011.321.902 | 129.368.665.552 |
|  | Trong đó: Chi phí lãi vay | 23 |  | 46.213.456.898 | 122.245.189.912 |
| 8 | Phần lãi hoặc lỗ trong công ty liên doanh, liên kết | 24 |  | - | - |
| 9 | Chi phí bán hàng | 25 | VI.8. | 122.608.818.719 | 272.693.690.778 |
| 10 | Chi phí quản lý doanh nghiệp | 26 | VI.8. | 101.910.510.304 | 97.575.228.385 |
| 11 | Lợi nhuận thuần từ hoạt động kinh doanh {30=20+(21-22)+24-(25+26)} | 30 |  | 195.332.070.154 | 464.357.747.745 |
| 12 | Thu nhập khác | 31 | VI.6. | 10.870.523.081 | 25.665.430.365 |
| 13 | Chi phí khác | 32 | VI.7. | 8.321.548.733 | 16.370.763.435 |
| 14 | Lợi nhuận khác (40=31-32) | 40 |  | 2.548.974.348 | 9.294.666.930 |
| 15 | Tổng lợi nhuận kế toán trước thuế (50=30+40) | 50 |  | 197.881.044.502 | 473.652.414.675 |
| 16 | Chi phí thuế TNDN hiện hành | 51 | VI.9. | 81.168.353.456 | 140.235.335.706 |
| 17 | Chi phí thuế TNDN hoãn lại | 52 | VI.10. | (4.485.506.350) | 22.801.768.467 |
| 18 | Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52) | 60 |  | 121.198.197.396 | 310.615.310.502 |
| 19 | Lợi nhuận sau thuế của Công ty mẹ | 61 |  | 150.763.712.353 | 278.907.151.756 |
| 20 | Lợi nhuận sau thuế của Cổ đông không kiểm soát | 62 |  | (29.565.514.957) | 31.708.158.746 |
| 21 | Lãi cơ bản trên cổ phiếu | 70 | VI.11. | 494,99 | 978,25 |

#### Candidate Report: `CEO_financial_statements_2023_consolidated` (Table ID: `CEO_financial_statements_2023_consolidated|table_47`)
- **7. Tiêu đề bảng và đơn vị**: `11. Lãi cơ bản trên cổ phiếu` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52)`
- **10. Giá trị AI chọn**: **`310.615.310.502`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\CEO\2023\CEO_financial_statements_2023_consolidated\CEO_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `CEO_financial_statements_2023_consolidated|table_47` | Trang: `44` | Vị trí trong TXT: `Dòng 1740-1740`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Năm 2023VND | Năm 2022VND |
| Lợi nhuận kế toán sau thuế thu nhập doanh nghiệp | 150.763.712.353 | 278.907.151.756 |
| Các khoản điều chỉnh tăng hoặc giảm lợi nhuận kế toán để xác định lợi nhuận hoặc lỗ phân bổ cho cổ đông sở hữu cổ phiếu phổ thông: | - | (27.164.687.990) |
| Các khoản điều chỉnh giảm | - | 27.164.687.990 |
| + Số trich quỹ khen thưởng, phúc lợi (*) | - | 27.164.687.990 |
| Lợi nhuận hoặc lỗ phân bổ cho cổ đông sở hữu cổ phiếu phổ thông | 150.763.712.353 | 251.742.463.766 |
| Cổ phiếu phổ thông đang lưu hành bình quân trong năm | 304.577.514 | 257.339.985 |
| Lãi cơ bản trên cổ phiếu (**) | 494,99 | 978,25 |

---

### Câu 490 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Trong nhóm HPG, HSG, MSR và NKG có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần dương trong cả ba năm 2020–2022, tổng doanh thu thuần năm 2022 của các công ty đó là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `ratio`
3. **Các ticker, năm và scope cần tìm**: Ticker: `HPG, HSG, MSR, NKG` | Năm: `['2020', '2022', '2022']` | Scope: `unknown`
4. **Primary candidate**: `NKG_financial_statements_2020_consolidated`
5. **Alternative candidates**: `NKG_financial_statements_2021_consolidated, NKG_financial_statements_2023_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - HPG
  - HSG
  - MSR
  - NKG
candidate_documents_found:
  - NKG_financial_statements_2020_consolidated
  - NKG_financial_statements_2021_consolidated

required_evidence_slots:
  - lnst_dtt_4_companies_2020_2021_2022
covered_evidence_slots:
  - partial_NKG
missing_evidence_slots:
  - lnst_dtt_all_4_companies_3_years

calculation_formula: sum(dtt_2022_i for i in companies_with_positive_margin_3_years) / 1e12
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần kiểm tra LNST/DTT > 0 liên tục 3 năm 2020-2022 cho HPG, HSG, MSR, NKG

#### Candidate Report: `NKG_financial_statements_2020_consolidated` (Table ID: `NKG_financial_statements_2020_consolidated|table_9`)
- **7. Tiêu đề bảng và đơn vị**: `BÁO CÁO KẾT QUẢ HOẠT ĐỘNG KINH DOANH HỢP NHẤT` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuê TNDN`
- **10. Giá trị AI chọn**: **`295.269.532.668`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NKG\2020\NKG_financial_statements_2020_consolidated\NKG_financial_statements_2020_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NKG_financial_statements_2020_consolidated|table_9` | Trang: `10` | Vị trí trong TXT: `Dòng 259-259`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số |  | Thuyết minh | Năm tài chính kết thúc ngày 31 tháng 12 năm | Năm tài chính kết thúc ngày 31 tháng 12 năm |
| Mã số |  | Thuyết minh | 2020 | 2019 |
| Mã số |  | Thuyết minh | VND | VND |
| 01 | Doanh thu bán hàng và cung cấp dịch vụ |  | 11.613.991.092.807 | 12.224.059.518.891 |
| 02 | Các khoản giảm trừ doanh thu |  | (54.316.572.647) | (47.262.604.234) |
| 10 | Doanh thu thuân về bán hàng và cung cấp dịch vụ | 22 | 11.559.674.520.160 | 12.176.796.914.657 |
| 11 | Giá vốn hàng bán và dịch vụ cung cấp | 23 | (10.690.464.691.531) | (11.835.048.249.482) |
| 20 | Lợi nhuận gộp về bán hàng và cung cấp dịch vụ |  | 869.209.828.629 | 341.748.665.175 |
| 21 | Doanh thu hoạt động tài chính | 24 | 89.088.163.360 | 106.993.222.393 |
| 22 | Chi phí tài chính | 25 | (281.258.215.062) | (275.044.712.627) |
| 23 | - Trong đó: Chi phí lãi vay |  | (222.154.457.661) | (237.062.837.775) |
| 25 | Chi phí bán hàng | 26 | (267.948.756.419) | (210.243.639.854) |
| 26 | Chi phí quản lý doanh nghiệp | 27 | (91.908.570.848) | (68.680.802.083) |
| 30 | Lợi nhuận/(lỗ) thuân từ hoạt động kinh doanh |  | 317.182.449.660 | (105.227.266.996) |
| 31 | Thu nhập khác |  | 3.795.441.330 | 197.608.346.357 |
| 32 | Chi phí khác |  | (165.774.826) | (2.272.295.965) |
| 40 | Lợi nhuận khác | 28 | 3.629.666.504 | 195.336.050.392 |
| 50 | Tổng lợi nhuận kê toán trước thuê |  | 320.812.116.164 | 90.108.783.396 |
| 51 | Chi phí thuê thu nhập doanh nghiệp (“TNDN”) hiện hành | 29 | (25.557.009.597) | (42.393.419.864) |
| 52 | Thu nhập/(chi phí) thuê TNDN hoãn lại | 29 | 14.426.101 | (381.649.068) |
| 60 | Lợi nhuận sau thuê TNDN |  | 295.269.532.668 | 47.333.714.464 |
|  | Phân bổ cho: |  |  |  |
| 61 | Lợi nhuận sau thuê của Công ty |  | 295.269.532.668 | 47.333.714.464 |
| 70 | Lãi cơ bản trên cổ phiếu | 20 |  | 252 |
| 71 | Lãi suy giảm trên cổ phiếu | 20 |  | 252 |

#### Candidate Report: `NKG_financial_statements_2021_consolidated` (Table ID: `NKG_financial_statements_2021_consolidated|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `BÁO CÁO KẾT QUÀ HOẠT ĐỘNG KINH DOANH HỢP NHẤT` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lợi nhuận sau thuê TNDN`
- **10. Giá trị AI chọn**: **`295.269.532.668`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NKG\2021\NKG_financial_statements_2021_consolidated\NKG_financial_statements_2021_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NKG_financial_statements_2021_consolidated|table_5` | Trang: `11` | Vị trí trong TXT: `Dòng 194-194`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số |  | Thuyết minh | Năm tài chính kết thúc ngày 31 tháng 12 năm | Năm tài chính kết thúc ngày 31 tháng 12 năm |
| Mã số |  | Thuyết minh | 2021 VND | 2020 VND |
| 01 | Doanh thu bán hàng và cung cấp dịch vụ |  | 28.206.149.855.751 | 11.613.991.092.807 |
| 02 | Các khoản giảm trừ doanh thu |  | (32.747.619.525) | (54.316.572.647) |
| 10 | Doanh thu thuần về bán hàng và cung cấp dịch vụ | 23 | 28.173.402.236.226 | 11.559.674.520.160 |
| 11 | Giá vốn hàng bán và dịch vụ cung cấp | 24 | (23.903.545.311.978) | (10.690.464.691.531) |
| 20 | Lợi nhuận gộp về bán hàng và cung cấp dịch vụ |  | 4.269.856.924.248 | 869.209.828.629 |
| 21 | Doanh thu hoạt động tài chính | 25 | 199.218.435.866 | 89.088.163.360 |
| 22 | Chi phí tài chính | 26 | (397.466.220.790) | (281.258.215.062) |
| 23 | - Trong đó: Chi phí lãi vay |  | (243.685.237.356) | (222.154.457.661) |
| 25 | Chi phí bán hàng | 27 | (1.397.951.232.015) | (267.948.756.419) |
| 26 | Chi phí quản lý doanh nghiệp | 28 | (122.720.788.853) | (91.908.570.848) |
| 30 | Lợi nhuận thuần từ hoạt động kinh doanh |  | 2.550.937.118.456 | 317.182.449.660 |
| 31 | Thu nhập khác |  | 10.744.953.120 | 3.795.441.330 |
| 32 | Chi phí khác |  | 346.908.979 | (165.774.826) |
| 40 | Lợi nhuận khác |  | 11.091.862.099 | 3.629.666.504 |
| 50 | Tổng lợi nhuận kế toán trước thuế |  | 2.562.028.980.555 | 320.812.116.164 |
| 51 | Chi phí thuế thu nhập doanh nghiệp (“TNDN”) hiện hành | 29 | (356.682.935.566) | (25.557.009.597) |
| 52 | Thu nhập thuế TNDN hoãn lại | 29 | 19.915.013.232 | 14.426.101 |
| 60 | Lợi nhuận sau thuế TNDN |  | 2.225.261.058.221 | 295.269.532.668 |
|  | Phân bổ cho: |  |  |  |
| 61 | Cổ đông của Công ty |  | 2.225.261.058.221 | 295.269.532.668 |
| 70 | Lãi cơ bản trên cổ phiếu | 21 | 10.419 | 1.345 |
| 71 | Lãi suy giảm trên cổ phiếu | 21 | 10.419 | 1.345 |

---

### Câu 508 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Trong năm 2021, trong số công ty mẹ Ngân hàng TMCP Phương Đông, Ngân hàng TMCP Á Châu và Ngân hàng TMCP Sài Gòn Thương Tín, lãi thuần từ hoạt động khác của ngân hàng có chi phí chờ phân bổ cuối năm cao nhất là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `maximum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `ACB, OCB` | Năm: `['2021']` | Scope: `separate`
4. **Primary candidate**: `ACB_financial_statements_2022_separate`
5. **Alternative candidates**: `ACB_financial_statements_2021_separate, OCB_financial_statements_2021_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: separate
candidate_documents_requested:
  - OCB
  - ACB
  - STB
candidate_documents_found:
  - ACB_financial_statements_2022_separate
  - ACB_financial_statements_2021_separate

required_evidence_slots:
  - chi_phi_cho_phan_bo_2021_3_banks
  - lai_thuan_hoat_dong_khac_2021_target_bank
covered_evidence_slots:
  - partial_ACB
missing_evidence_slots:
  - chi_phi_cho_phan_bo_OCB_ACB_STB_2021

calculation_formula: lai_thuan_hd_khac_2021[argmax(chi_phi_cho_phan_bo)]
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: triệu đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần so sánh chi phí chờ phân bổ cuối năm 2021 của 3 ngân hàng OCB, ACB, STB

#### Candidate Report: `ACB_financial_statements_2022_separate` (Table ID: `ACB_financial_statements_2022_separate|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `BÁO CÁO KẾT QUẢ HOẠT ĐỘNG RIÊNG` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lãi thuần từ hoạt động khác`
- **10. Giá trị AI chọn**: **`211.144`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ACB\2022\ACB_financial_statements_2022_separate\ACB_financial_statements_2022_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ACB_financial_statements_2022_separate|table_4` | Trang: `10` | Vị trí trong TXT: `Dòng 221-221`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  |  | Thuyết minh | Năm 2022 Triệu VND | Năm 2021 Triệu VND |
| 1 | Thu nhập lãi và các khoản thu nhập tương tự | 21 | 40.193.091 | 33.226.067 |
| 2 | Chi phí lãi và các chi phí tương tự | 22 | (17.086.337) | (14.613.171) |
| I | Thu nhập lãi thuần |  | 23.106.754 | 18.612.896 |
| 3 | Thu nhập từ hoạt động dịch vụ | 23 | 4.690.843 | 3.468.695 |
| 4 | Chi phí hoạt động dịch vụ | 24 | (1.433.136) | (994.682) |
| II | Lãi thuần từ hoạt động dịch vụ |  | 3.257.707 | 2.474.013 |
| III | Lãi thuần từ hoạt động kinh doanh ngoại hối | 25 | 1.047.204 | 872.089 |
| IV | (Lỗ)/lãi thuần từ mua bán chứng khoán kinh doanh | 26 | (48.381) | 101.706 |
| V | Lãi thuần từ mua bán chứng khoán đầu tư | 27 | 20.470 | 243.546 |
| 5 | Thu nhập từ hoạt động khác |  | 1.023.362 | 427.428 |
| 6 | Chi phí hoạt động khác |  | (158.543) | (216.284) |
| VI | Lãi thuần từ hoạt động khác | 28 | 864.819 | 211.144 |
| VII | Thu nhập từ góp vốn, mua cổ phần | 29 | 108.442 | 46.574 |
| VIII | Chi phí hoạt động | 30 | (11.261.725) | (7.887.931) |
| IX | Lợi nhuận thuần từ hoạt động kinh doanh trước chi phí dự phòng rủi ro tín dụng |  | 17.095.290 | 14.674.037 |
| X | Chi phí dự phòng rủi ro tín dụng | 31 | (73.443) | (3.320.001) |
| XI | Tổng lợi nhuận trước thuế |  | 17.021.847 | 11.354.036 |
| 7 | Chi phí thuế thu nhập doanh nghiệp hiện hành | 32.1 | (3.402.934) | (2.251.404) |
| 8 | Thu nhập/(chi phí) thuế thu nhập doanh nghiệp hoãn lại | 32.2 | 19.596 | (6.354) |
| XII | Chi phí thuế thu nhập doanh nghiệp | 32 | (3.383.338) | (2.257.758) |
| XIII | Lợi nhuận sau thuế |  | 13.638.509 | 9.096.278 |

#### Candidate Report: `ACB_financial_statements_2021_separate` (Table ID: `ACB_financial_statements_2021_separate|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `BÁO CÁO KẾT QUÀ HOẠT ĐỘNG KINH DOANH RIÊNG` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lãi thuần từ hoạt động khác`
- **10. Giá trị AI chọn**: **`211.144`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ACB\2021\ACB_financial_statements_2021_separate\ACB_financial_statements_2021_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ACB_financial_statements_2021_separate|table_4` | Trang: `10` | Vị trí trong TXT: `Dòng 337-337`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  |  | Thuyết minh | Cho năm tài chính kết thúc ngày 31 tháng 12 năm | Cho năm tài chính kết thúc ngày 31 tháng 12 năm |
|  |  | Thuyết minh | 2021 Triệu VND | 2020 Triệu VND |
| 1 | Thu nhập lãi và các khoản thu nhập tương tự | 20 | 33.226.067 | 31.576.778 |
| 2 | Chi phí lãi và các chi phí tương tự | 21 | (14.613.171) | (17.228.245) |
| I | Thu nhập lãi thuần |  | 18.612.896 | 14.348.533 |
| 3 | Thu nhập từ hoạt động dịch vụ | 22 | 3.468.695 | 2.597.137 |
| 4 | Chi phí hoạt động dịch vụ | 23 | (994.682) | (1.055.954) |
| II | Lãi thuần từ hoạt động dịch vụ |  | 2.474.013 | 1.541.183 |
| III | Lãi thuần từ hoạt động kinh doanh ngoại hồi | 24 | 872.089 | 687.297 |
| IV | Lãi thuần từ mua bán chứng khoán kinh doanh | 25 | 101.706 | 106.469 |
| V | Lãi thuần từ mua bán chứng khoán đầu tư | 26 | 243.546 | 732.115 |
| 5 | Thu nhập từ hoạt động khác |  | 427.428 | 461.714 |
| 6 | Chi phí hoạt động khác |  | (216.284) | (186.420) |
| VI | Lãi thuần từ hoạt động khác | 27 | 211.144 | 275.294 |
| VII | Thu nhập từ góp vốn, mua cố phần | 28 | 46.574 | 39.478 |
| VIII | Chi phí hoạt động | 29 | (7.887.931) | (7.423.285) |
| IX | Lợi nhuận thuần từ hoạt động kinh doanh trước chi phí dự phòng rủi ro tín dụng |  | 14.674.037 | 10.307.084 |
| X | Chi phí dự phòng rủi ro tín dụng | 30 | (3.320.001) | (949.770) |
| XI | Tổng lợi nhuận trước thuế |  | 11.354.036 | 9.357.314 |
| 7 | Chi phí thuế thu nhập doanh nghiệp hiện hành |  | (2.251.404) | (1.891.715) |
| 8 | Chi phí thuế thu nhập doanh nghiệp hoãn lại |  | (6.354) | 27.762 |
| XII | Chi phí thuế thu nhập doanh nghiệp | 31 | (2.257.758) | (1.863.953) |
| XIII | Lợi nhuận sau thuế |  | 9.096.278 | 7.493.361 |

---

### Câu 524 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `maximum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `OCB` | Năm: `['2017', '2018', '2021', '2022']` | Scope: `unknown`
4. **Primary candidate**: `OCB_financial_statements_2018_consolidated`
5. **Alternative candidates**: `OCB_financial_statements_2017_consolidated, OCB_financial_statements_2019_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - OCB_financial_statements_2017_consolidated
  - OCB_financial_statements_2018_consolidated
  - OCB_financial_statements_2021_consolidated
  - OCB_financial_statements_2022_consolidated
candidate_documents_found:
  - OCB_financial_statements_2018_consolidated
  - OCB_financial_statements_2017_consolidated

required_evidence_slots:
  - cho_vay_trong_nuoc_2017_2018_2021_2022
  - quy_khen_thuong_phuc_loi_2017_2018_2021_2022
covered_evidence_slots:
  - cho_vay_trong_nuoc_2017_2018
missing_evidence_slots:
  - cho_vay_trong_nuoc_2021_2022
  - quy_khen_thuong_phuc_loi_2017_2018_2021_2022

calculation_formula: quy_khen_thuong[argmax(cho_vay_trong_nuoc_i)]
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung bảng cho vay khách hàng và bảng vốn chủ sở hữu 2021, 2022

#### Candidate Report: `OCB_financial_statements_2018_consolidated` (Table ID: `OCB_financial_statements_2018_consolidated|table_20`)
- **7. Tiêu đề bảng và đơn vị**: `8. Cho vay khách hàng` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Cho vay các tổ chức kinh tế và cá nhân trong nước`
- **10. Giá trị AI chọn**: **`55.962.872.280.567`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\OCB\2018\OCB_financial_statements_2018_consolidated\OCB_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `OCB_financial_statements_2018_consolidated|table_20` | Trang: `38` | Vị trí trong TXT: `Dòng 1619-1619`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2018VND | 31/12/2017VND |
| Cho vay các tổ chức kinh tế và cá nhân trong nước | 55.962.872.280.567 | 47.893.069.902.809 |
| Cho vay bằng vốn tài trợ, ủy thác đầu tư | 300.315.277.738 | 208.286.573.976 |
| Cho vay chiết khấu công cụ chuyển nhượng và các giấy tờ có giá | 36.961.263.582 | 71.467.914.375 |
| Cho vay các tổ chức kinh tế, cá nhân nước ngoài | 8.973.042.050 | 6.979.142.665 |
| Nợ cho vay được khoanh và nợ chờ xử lý | 7.229.650.001 | 3.173.150.000 |
|  | 56.316.351.513.938 | 48.182.976.683.825 |

#### Candidate Report: `OCB_financial_statements_2017_consolidated` (Table ID: `OCB_financial_statements_2017_consolidated|table_24`)
- **7. Tiêu đề bảng và đơn vị**: `9. Cho vay khách hàng` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Cho vay các tổ chức kinh tế và cá nhân trong nước`
- **10. Giá trị AI chọn**: **`55.962.872.280.567`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\OCB\2017\OCB_financial_statements_2017_consolidated\OCB_financial_statements_2017_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `OCB_financial_statements_2017_consolidated|table_24` | Trang: `37` | Vị trí trong TXT: `Dòng 1409-1409`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2017VND | 31/12/2016VND |
| Cho vay các tổ chức kinh tế và cá nhân trong nước | 47.893.069.902.809 | 38.270.022.010.500 |
| Cho vay bằng vốn tài trợ, ủy thác đầu tư | 208.286.573.976 | 185.094.737.511 |
| Cho vay chiết khấu công cụ chuyển nhượng và các giấy tờ có giá | 71.467.914.375 | 45.942.609.244 |
| Các khoản trả thay khách hàng | - | 300.000.000 |
| Cho vay các tổ chức kinh tế, cá nhân nước ngoài | 6.979.142.665 | 2.190.620.000 |
| Nợ cho vay được khoanh và nợ chờ xử lý | 3.173.150.000 | 3.173.150.000 |
|  | 48.182.976.683.825 | 38.506.723.127.255 |

---

### Câu 534 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Tổng số phải trả sau 12 tháng của công ty có tỷ lệ quyền biểu quyết tại các đơn vị liên doanh, liên kết đạt từ 50% trở lên trong số CTCP Tập đoàn GELEX (GEX), CTCP Tập đoàn Xây dựng Hòa Bình (HBC) và CTCP Tập Đoàn PC1 (PC1) năm 2024 là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `ratio`
3. **Các ticker, năm và scope cần tìm**: Ticker: `GEX, HBC, PC1` | Năm: `['2024']` | Scope: `unknown`
4. **Primary candidate**: `GEX_financial_statements_2025_consolidated`
5. **Alternative candidates**: `GEX_financial_statements_2024_separate, PC1_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - GEX
  - HBC
  - PC1
candidate_documents_found:
  - GEX_financial_statements_2025_consolidated
  - GEX_financial_statements_2024_separate

required_evidence_slots:
  - ty_le_bieu_quye_ldlk_2024_3_companies
  - phai_tra_sau_12_thang_2024_target
covered_evidence_slots:
  - partial_GEX
missing_evidence_slots:
  - ty_le_bieu_quyets_GEX_HBC_PC1_2024

calculation_formula: sum(phai_tra_sau_12_thang_i for i in filtered)
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần kiểm tra tỷ lệ quyền biểu quyết tại LD/LK >= 50% của GEX, HBC, PC1

#### Candidate Report: `GEX_financial_statements_2025_consolidated` (Table ID: `GEX_financial_statements_2025_consolidated|table_57`)
- **7. Tiêu đề bảng và đơn vị**: `Các khoản vay và nợ thuê tài chính dài hạn, trái phiếu được hoàn trả theo lịch biểu sau:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Số phải trả sau 12 tháng`
- **10. Giá trị AI chọn**: **`8.306.581.259.300`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\GEX\2025\GEX_financial_statements_2025_consolidated\GEX_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `GEX_financial_statements_2025_consolidated|table_57` | Trang: `70` | Vị trí trong TXT: `Dòng 2117-2117`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Số cuối nămVND | Số đầu nămVND |
| Trong vòng một năm | 2.624.282.678.230 | 1.093.320.564.827 |
| Trong năm thứ hai | 5.104.214.090.130 | 1.590.954.569.278 |
| Từ năm thứ ba đến năm thứ năm | 7.146.176.515.470 | 4.725.716.447.549 |
| Sau năm năm | 4.417.999.224.251 | 1.989.910.242.473 |
|  | 19.292.672.508.081 | 9.399.901.824.127 |
| Trừ: số phải trả trong vòng 12 tháng | 2.624.282.678.230 | 1.093.320.564.827 |
| Số phải trả sau 12 tháng | 16.668.389.829.851 | 8.306.581.259.300 |

#### Candidate Report: `GEX_financial_statements_2024_separate` (Table ID: `GEX_financial_statements_2024_separate|table_6`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Số phải trả sau 12 tháng`
- **10. Giá trị AI chọn**: **`8.306.581.259.300`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\GEX\2024\GEX_financial_statements_2024_separate\GEX_financial_statements_2024_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `GEX_financial_statements_2024_separate|table_6` | Trang: `13` | Vị trí trong TXT: `Dòng 412-412`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | NGUỒN VỐN | Mã số | Thuyết minh | Số cuối năm | Số đầu năm |
| C. | NỘ PHẢI TRẢ | 300 |  | 8.831.208.078.774 | 6.255.997.057.186 |
| I. | Nợ ngắn hạn | 310 |  | 5.150.171.436.132 | 3.711.026.857.761 |
| 1. | Phải trả người bán ngắn hạn | 311 | 17 | 713.529.629.313 | 153.738.954.286 |
| 2. | Người mua trả tiền trước ngắn hạn | 312 |  | 193.978.358 | 210.178.371 |
| 3. | Thuế và các khoản phải nộp Nhà nước | 313 | 18 | 881.789.413 | 1.191.549.859 |
| 4. | Phải trả người lao động | 314 |  | 23.477.689.438 | 14.638.277.232 |
| 5. | Chỉ phí phải trả ngắn hạn | 315 | 19 | 14.505.610.065 | 21.641.702.288 |
| 6. | Doanh thu chưa thực hiện ngắn hạn | 318 | 20 | 16.035.324.998 | 13.670.168.416 |
| 7. | Phải trả ngắn hạn khác | 319 | 21 | 58.734.901.220 | 1.026.539.854.999 |
| 8. | Vay và nợ thuê tài chính ngắn hạn | 320 | 22 | 4.308.962.408.336 | 2.464.861.567.319 |
| 9. | Quỹ khen thưởng, phúc lợi | 322 |  | 13.850.104.991 | 14.534.604.991 |
| II. | Nợ dài hạn | 330 |  | 3.681.036.642.642 | 2.544.970.199.425 |
| 1. | Doanh thu chưa thực hiện dài hạn | 336 | 20 | 168.047.924.846 | 153.506.648.110 |
| 2. | Phải trả dài hạn khác | 337 | 21 | 17.203.072.853 | 17.735.456.318 |
| 3. | Vay và nợ thuê tài chính dài hạn | 338 | 22 | 3.495.785.644.943 | 2.373.728.094.997 |
| D. | VỐN CHỦ SỞ HỮU | 400 |  | 10.429.720.442.043 | 10.231.693.648.921 |
| I. | Vốn chủ sở hữu | 410 | 23 | 10.429.720.442.043 | 10.230.397.146.156 |
| 1. | Vốn góp của chủ sở hữu | 411 |  | 8.594.297.930.000 | 8.514.957.930.000 |
|  | - Cổ phiếu phố thông có quyền biểu quyết | 411a |  | 8.594.297.930.000 | 8.514.957.930.000 |
| 2. | Thặng dư vốn cổ phần | 412 |  | 663.003.856.718 | 663.218.256.718 |
| 3. | Lợi nhuận sau thuế chưa phân phối | 421 |  | 1.172.418.655.325 | 1.052.220.959.438 |
|  | - Lợi nhuận sau thuế chưa phân phối lũy kế đến cuối năm trước | 421a |  | 1.048.920.959.438 | 399.798.841.793 |
|  | - Lợi nhuận sau thuế chưa phân phối năm nay | 421b |  | 123.497.695.887 | 652.422.117.645 |
| II. | Nguồn kinh phí và quỹ khác | 430 |  | - | 1.296.502.765 |
| 1. | Nguồn kinh phí đã hình thành tài sản cổ định | 432 |  | - | 1.296.502.765 |
|  | TỔNG CỘNG NGUỒN VỐN (440=300+400) | 440 |  | 19.260.928.520.817 | 16.487.690.706.107 |

---

### Câu 545 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Năm 2017, trong ba công ty BSR, PLX và PVT có lợi nhuận thuần từ hoạt động kinh doanh dương, công ty có tỷ lệ lưu chuyển tiền thuần từ hoạt động kinh doanh trên lợi nhuận thuần từ hoạt động kinh doanh thấp nhất có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần là bao nhiêu %?
2. **Operation dự đoán**: `minimum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `BSR, PLX, PVT` | Năm: `['2017']` | Scope: `unknown`
4. **Primary candidate**: `PVT_financial_statements_2018_consolidated`
5. **Alternative candidates**: `BSR_financial_statements_2017_consolidated, PVT_financial_statements_2017_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - BSR
  - PLX
  - PVT
candidate_documents_found:
  - PVT_financial_statements_2018_consolidated
  - BSR_financial_statements_2017_consolidated

required_evidence_slots:
  - lntt_hdkd_2017_3_companies
  - cfo_2017_3_companies
  - lnst_dtt_2017_target
covered_evidence_slots:
  - partial_PVT_BSR
missing_evidence_slots:
  - lntt_cfo_lnst_dtt_all_3_companies_2017

calculation_formula: lnst_2017 / dtt_2017 * 100 for argmin(cfo/lntt_hdkd)
calculation_inputs:{}

source_raw_value: N/A
source_unit: %
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần tỷ lệ CFO / lợi nhuận kinh doanh của BSR, PLX, PVT năm 2017

#### Candidate Report: `PVT_financial_statements_2018_consolidated` (Table ID: `PVT_financial_statements_2018_consolidated|table_6`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Lợi nhuận trước thuế`
- **10. Giá trị AI chọn**: **`670.908.038.317`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\PVT\2018\PVT_financial_statements_2018_consolidated\PVT_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `PVT_financial_statements_2018_consolidated|table_6` | Trang: `11` | Vị trí trong TXT: `Dòng 361-361`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | CHỈ TIÊU | Mã số | Năm nay | Năm trước |
| I. | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH |
| 1. | Lợi nhuận trước thuế | 01 | 975.120.011.342 | 670.908.038.317 |
| 2. | Điều chỉnh cho các khoản: |  |  |  |
|  | Khẩu hao tài sản cố định và bất động sản đầu tư | 02 | 599.526.688.590 | 577.821.892.223 |
|  | Các khoản dự phòng | 03 | 87.688.096.794 | 50.948.114.719 |
|  | Lỗ/(lãi) chênh lệch tỷ giá hồi đoái do đánh giá lại các khoản mục tiền tệ có gốc ngoại tệ | 04 | 17.693.983.357 | (11.814.937.283) |
|  | Lãi từ hoạt động đầu tư | 05 | (271.422.166.210) | (186.299.464.673) |
|  | Chi phí lãi vay | 06 | 121.588.919.933 | 151.581.427.633 |
| 3. | Lợi nhuận từ hoạt động kinh doanh trước thay đổi vốn lưu động | 08 | 1.530.195.533.806 | 1.253.145.070.936 |
|  | Tăng các khoản phải thu | 09 | (268.881.533.600) | (157.285.725.106) |
|  | Tăng hàng tồn kho | 10 | (55.526.811.082) | (9.268.518.334) |
|  | Tăng các khoản phải trả | 11 | 377.365.198.245 | 60.997.880.674 |
|  | Tăng chỉ phí trả trước | 12 | (23.048.724.468) | (40.530.092.123) |
|  | Tiền lãi vay đã trả | 14 | (98.635.970.702) | (150.505.437.158) |
|  | Thuế thu nhập doanh nghiệp đã nộp | 15 | (231.841.745.462) | (115.802.951.786) |
|  | Tiền thu khác từ hoạt động kinh doanh | 16 | 1.349.682.982 | 2.185.808.333 |
|  | Tiền chi khác cho hoạt động kinh doanh | 17 | (300.079.235.888) | (97.802.665.654) |
|  | Lưu chuyển tiền thuần từ hoạt động kinh doanh | 20 | 930.896.393.831 | 745.133.369.782 |
| II. | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ |
| 1. | Tiền chỉ mua sắm, xây dựng tài sản cố định và các tài sản dài hạn khác | 21 | (1.398.670.850.765) | (425.955.055.340) |
| 2. | Tiền thu thanh lý, nhượng bán tài sản cố định và các tài sản dài hạn khác | 22 | 127.575.389.714 | 15.830.993.833 |
| 3. | Tiền chỉ cho vay, mua công cụ nợ của đơn vị khác | 23 | (2.705.095.530.000) | (926.028.495.000) |
| 4. | Tiền thu hồi cho vay, bán lại các công cụ nợ của đơn vị khác | 24 | 2.092.018.317.500 | 1.535.968.634.149 |
| 5. | Tiền thu hồi đầu tư vốn vào đơn vị khác | 26 | 51.896.122.347 | - |
| 6. | Tiền thu lãi cho vay, cổ tức và lợi nhuận được chia | 27 | 168.955.121.962 | 180.709.444.980 |
|  | Lưu chuyển tiền thuần từ hoạt động đầu tư | 30 | (1.663.321.429.242) | 380.525.522.622 |

#### Candidate Report: `BSR_financial_statements_2017_consolidated` (Table ID: `BSR_financial_statements_2017_consolidated|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3`
- **9. Dòng AI chọn**: `Lợi nhuận trước thuế`
- **10. Giá trị AI chọn**: **`670.908.038.317`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\BSR\2017\BSR_financial_statements_2017_consolidated\BSR_financial_statements_2017_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `BSR_financial_statements_2017_consolidated|table_4` | Trang: `10` | Vị trí trong TXT: `Dòng 326-326`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 |
| --- | --- | --- | --- |
| CHÌ TIÊU | Mã số | Năm nay | Năm trước |
| I. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | I. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | I. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH | I. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG KINH DOANH |
| 1. Lợi nhuận trước thuế | 01 | 8.110.069.333.150 | 4.703.823.773.651 |
| 2. Điều chỉnh cho các khoản: | 2. Điều chỉnh cho các khoản: | 2. Điều chỉnh cho các khoản: | 2. Điều chỉnh cho các khoản: |
| Khấu hao tài sản cố định | 02 | 2.579.294.084.519 | 2.529.304.982.446 |
| Các khoản dự phòng | 03 | 949.509.595.583 | 156.897.856.588 |
| (Lãi)/Lỗ chênh lệch tỷ giá hối đoái do đánh giá lại các khoản mục tiền tệ có gốc ngoại tệ | 04 | (68.272.863.971) | 105.795.135.510 |
| (Lãi) từ hoạt động đầu tư | 05 | (635.283.409.112) | (670.089.323.181) |
| Chỉ phí lãi vay | 06 | 530.351.284.309 | 646.911.907.686 |
| Các khoản điều chỉnh khác | 07 | 256.053.000.000 | 545.000.000.000 |
| 3. Lợi nhuận từ hoạt động kinh doanh trước thay đối vốn lưu động | 08 | 11.721.721.024.478 | 8.017.644.332.700 |
| (Tăng)/Giảm các khoản phải thu | 09 | (1.110.630.913.029) | (2.769.626.768.440) |
| (Tăng)/Giảm hàng tồn kho | 10 | (1.838.827.371.142) | (1.397.910.578.632) |
| Tăng/(Giảm) các khoản phải trả (Không kế lãi vay phải trả, thuế thu nhập doanh nghiệp phải nộp) | 11 | 1.432.610.774.892 | 175.052.927.610 |
| Tăng/(Giảm) chi phí trả trước | 12 | 87.534.431.592 | 46.258.210.466 |
| Tiền lãi vay đã trả | 14 | (492.705.661.358) | (605.291.409.283) |
| Thuế thu nhập doanh nghiệp đã nộp (*) | 15 | (543.256.152.000) | (93.235.239.996) |
| Tiền thu khác từ hoạt động kinh doanh | 16 | 198.470.000 | 3.727.650.496 |
| Tiền chi khác cho hoạt động kinh doanh | 17 | (154.191.471.328) | (69.079.265.998) |
| Lưu chuyển tiền thuần từ hoạt động kinh doanh | 20 | 9.102.453.132.105 | 3.307.539.858.923 |
| II. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | II. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | II. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ | II. LƯU CHUYỄN TIỀN TỪ HOẠT ĐỘNG ĐẦU TƯ |
| 1. Tiền chi mua sắm, xây dựng tài sản cố định và các tài sản dài hạn khác | 21 | (528.723.335.897) | (180.706.956.473) |
| 2. Tiền thu thanh lý, nhượng bán tài sản cố định và các tài sản dài hạn khác | 22 | 49.568.182 | 362.727.273 |
| 3. Tiền chi cho vay, mua công cụ nợ của đơn vị khác | 23 | - | (3.800.000.000) |
| 4. Tiền thu hồi cho vay, bán lại công cụ nợ của đơn vị khác | 24 | - | 1.500.000.000 |
| 5. Tiền thu hồi đầu tư vốn vào đơn vị khác | 26 | - | 23.250.000.000 |
| 6. Tiền thu lãi cho vay, cổ tức và lợi nhuận được chia | 27 | 654.815.304.986 | 659.294.840.349 |
| Lưu chuyển tiền thuần từ hoạt động đầu tư | 30 | 126.141.537.271 | 499.900.611.149 |

---

### Câu 582 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tăng trưởng khoản vay ngắn hạn của MCH từ cuối năm 2021 đến cuối năm 2023 là bao nhiêu %?
2. **Operation dự đoán**: `growth_rate`
3. **Các ticker, năm và scope cần tìm**: Ticker: `MCH` | Năm: `['2021', '2023']` | Scope: `unknown`
4. **Primary candidate**: `MCH_financial_statements_2023_consolidated`
5. **Alternative candidates**: `MCH_financial_statements_2024_consolidated, MCH_financial_statements_2021_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - MCH_financial_statements_2021_consolidated
  - MCH_financial_statements_2023_consolidated
candidate_documents_found:
  - MCH_financial_statements_2023_consolidated
  - MCH_financial_statements_2024_consolidated

required_evidence_slots:
  - vay_ngan_han_2021
  - vay_ngan_han_2023
covered_evidence_slots:
  - vay_dai_han_2023
missing_evidence_slots:
  - vay_ngan_han_2021
  - vay_ngan_han_2023

calculation_formula: (vay_ngan_han_2023 - vay_ngan_han_2021) / vay_ngan_han_2021 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung khoản vay ngắn hạn cuối năm 2021 và cuối năm 2023

#### Candidate Report: `MCH_financial_statements_2023_consolidated` (Table ID: `MCH_financial_statements_2023_consolidated|table_43`)
- **7. Tiêu đề bảng và đơn vị**: `(b) Vay dài hạn` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Khoản vay đến hạn trả sau 12 tháng`
- **10. Giá trị AI chọn**: **`227.387.827.971`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MCH\2023\MCH_financial_statements_2023_consolidated\MCH_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MCH_financial_statements_2023_consolidated|table_43` | Trang: `50` | Vị trí trong TXT: `Dòng 1325-1325`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2023VND | 1/1/2023VND |
| Vay dài hạn | 819.194.067.608 | 1.388.279.365.230 |
| Khoản vay đến hạn trả trong vòng 12 tháng | (591.806.239.637) | (613.530.368.335) |
| Khoản vay đến hạn trả sau 12 tháng | 227.387.827.971 | 774.748.996.895 |

#### Candidate Report: `MCH_financial_statements_2024_consolidated` (Table ID: `MCH_financial_statements_2024_consolidated|table_49`)
- **7. Tiêu đề bảng và đơn vị**: `(b) Vay dài hạn` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Khoản vay đến hạn trả sau 12 tháng`
- **10. Giá trị AI chọn**: **`227.387.827.971`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MCH\2024\MCH_financial_statements_2024_consolidated\MCH_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MCH_financial_statements_2024_consolidated|table_49` | Trang: `50` | Vị trí trong TXT: `Dòng 1352-1352`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2024VND | 1/1/2024VND |
| Vay dài hạn | 1.991.787.827.980 | 819.194.067.608 |
| Khoản vay đến hạn trả trong vòng 12 tháng | (227.387.827.980) | (591.806.239.637) |
| Khoản vay đến hạn trả sau 12 tháng | 1.764.400.000.000 | 227.387.827.971 |

---

### Câu 592 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Độ chênh lệch của chỉ tiêu số dư cuối năm dự phòng rủi ro cho vay khách hàng giữa năm 2024 và năm 2022 của Ngân hàng TMCP Đầu tư và Phát triển Việt Nam là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `BID` | Năm: `['2024', '2022']` | Scope: `unknown`
4. **Primary candidate**: `BID_financial_statements_2022_consolidated`
5. **Alternative candidates**: `BID_financial_statements_2023_consolidated, BID_financial_statements_2025_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - BID_financial_statements_2022_consolidated
  - BID_financial_statements_2024_consolidated
candidate_documents_found:
  - BID_financial_statements_2022_consolidated
  - BID_financial_statements_2023_consolidated

required_evidence_slots:
  - du_phong_cho_vay_khach_hang_2022
  - du_phong_cho_vay_khach_hang_2024
covered_evidence_slots:
  - du_phong_cho_vay_khach_hang_2022
missing_evidence_slots:
  - du_phong_cho_vay_khach_hang_2024

calculation_formula: du_phong_cho_vay_khach_hang_2024 - du_phong_cho_vay_khach_hang_2022
calculation_inputs:{}

source_raw_value: N/A
source_unit: triệu đồng
target_unit: triệu đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung số cuối năm 2024 từ báo cáo 2024/2025

#### Candidate Report: `BID_financial_statements_2022_consolidated` (Table ID: `BID_financial_statements_2022_consolidated|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: Triệu VND` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Dự phòng rủi ro cho vay khách hàng`
- **10. Giá trị AI chọn**: **`(38.225.891)`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\BID\2022\BID_financial_statements_2022_consolidated\BID_financial_statements_2022_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `BID_financial_statements_2022_consolidated|table_4` | Trang: `8` | Vị trí trong TXT: `Dòng 269-269`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| STT | CHỈ TIÊU | Thuyết minh | Số cuối năm | Số đầu năm |
| A | TÀI SẢN |  |  |  |
| I. | Tiền mặt, vàng bạc, đá quý | 6 | 13.745.228 | 12.660.583 |
| II. | Tiền gửi tại Ngân hàng Trung ương | 7 | 111.418.448 | 68.851.444 |
| III. | Tiền gửi tại và cho vay các TCTD khác | 8 | 221.177.798 | 135.940.229 |
| 1. | Tiền gửi tại TCTD khác |  | 203.466.918 | 112.042.988 |
| 2. | Cho vay các TCTD khác |  | 17.795.874 | 24.026.575 |
| 3. | Dự phòng rủi ro tiền gửi tại và cho vay các TCTD khác | 9 | (84.994) | (129.334) |
| IV. | Chứng khoán kinh doanh | 10 | 1.701.464 | 6.068.913 |
| 1. | Chứng khoán kinh doanh |  | 1.748.521 | 6.083.165 |
| 2. | Dự phòng rủi ro chứng khoán kinh doanh |  | (47.057) | (14.252) |
| V. | Các công cụ tài chính phải sinh và các tài sản tài chính khác | 11 | 1.038.214 | 192.282 |
| VI. | Cho vay khách hàng |  | 1.483.995.823 | 1.325.528.925 |
| 1. | Cho vay khách hàng | 12 | 1.522.221.714 | 1.354.632.643 |
| 2. | Dự phòng rủi ro cho vay khách hàng | 13 | (38.225.891) | (29.103.718) |
| VII. | Chứng khoán đầu tư | 14 | 235.636.449 | 177.088.795 |
| 1. | Chứng khoán đầu tư sẵn sàng để bán |  | 162.283.083 | 111.675.314 |
| 2. | Chứng khoán đầu tư giữ đến ngày đáo hạn |  | 73.734.542 | 65.711.393 |
| 3. | Dự phòng rủi ro chứng khoán đầu tư |  | (381.176) | (297.912) |
| VIII. | Gớp vốn, đầu tư dài hạn | 15 | 2.978.193 | 2.847.647 |
| 1. | Vốn góp liên doanh | 15.1 | 2.243.217 | 2.134.086 |
| 2. | Đầu tư vào công ty liên kết | 15.2 | 628.324 | 595.596 |
| 3. | Gớp vốn, đầu tư dài hạn khác |  | 215.076 | 215.617 |
| 4. | Dự phòng giảm giá đầu tư dài hạn | 15.3 | (108.424) | (97.652) |
| IX. | Tài sản cố định | 16 | 10.534.119 | 10.741.232 |
| 1. | Tài sản cố định hữu hình | 16.1 | 6.097.956 | 6.338.050 |
| a. | Nguyên giá tài sản cố định |  | 14.594.234 | 14.264.308 |
| b. | Hao mòn tài sản cố định |  | (8.496.278) | (7.926.258) |
| 2. | Tài sản cố định vô hình | 16.2 | 4.436.163 | 4.403.182 |
| a. | Nguyên giá tài sản cố định |  | 6.639.598 | 6.407.788 |
| b. | Hao mòn tài sản cố định |  | (2.203.435) | (2.004.606) |
| X. | Tài sản Có khác | 17 | 38.383.648 | 21.775.742 |
| 1. | Các khoản phải thu |  | 22.728.033 | 7.838.680 |
| 2. | Các khoản lãi, phí phải thu |  | 13.016.124 | 10.901.959 |
| 3. | Tài sản thuế thu nhập doanh nghiệp hoãn lại |  | 35.542 | 36.588 |
| 4. | Tài sản Có khác |  | 3.212.892 | 3.567.089 |
| 5. | Dự phòng rủi ro cho các tài sản Có nội bằng khác |  | (608.943) | (568.574) |
|  | TỔNG TÀI SẢN |  | 2.120.609.384 | 1.761.695.792 |

#### Candidate Report: `BID_financial_statements_2023_consolidated` (Table ID: `BID_financial_statements_2023_consolidated|table_4`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: Triệu VND` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Dự phòng rủi ro cho vay khách hàng`
- **10. Giá trị AI chọn**: **`(38.225.891)`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\BID\2023\BID_financial_statements_2023_consolidated\BID_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `BID_financial_statements_2023_consolidated|table_4` | Trang: `8` | Vị trí trong TXT: `Dòng 281-281`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| STT | CHỈ TIÊU | Thuyết minh | Số cuối năm | Số đầu năm (Trình bày lại) |
| A | TÀI SẢN |  |  |  |
| I. | Tiền mặt, vàng bạc, đá quý | 6 | 11.029.204 | 13.745.228 |
| II. | Tiền gửi tại Ngân hàng Trung ương | 7 | 51.615.657 | 111.418.448 |
| III. | Tiền gửi tại và cho vay các TCTD khác | 8 | 211.812.201 | 221.177.798 |
| 1. | Tiền gửi tại TCTD khác |  | 197.333.127 | 203.466.918 |
| 2. | Cho vay các TCTD khác |  | 14.564.284 | 17.795.874 |
| 3. | Dự phòng rủi ro tiền gửi tại và cho vay các TCTD khác | 9 | (85.210) | (84.994) |
| IV. | Chứng khoán kinh doanh | 10 | 6.972.474 | 1.701.464 |
| 1. | Chứng khoán kinh doanh |  | 7.003.656 | 1.748.521 |
| 2. | Dự phòng rủi ro chứng khoán kinh doanh |  | (31.182) | (47.057) |
| V. | Các công cụ tài chính phải sinh và các tài sản tài chính khác | 11 | - | 1.038.214 |
| VI. | Cho vay khách hàng |  | 1.737.195.822 | 1.484.168.975 |
| 1. | Cho vay khách hàng | 12 | 1.777.664.882 | 1.522.221.714 |
| 2. | Dự phòng rủi ro cho vay khách hàng | 13 | (40.469.060) | (38.052.739) |
| VII. | Chứng khoán đầu tư | 14 | 222.393.123 | 235.636.449 |
| 1. | Chứng khoán đầu tư sẵn sàng để bán | 14.1 | 127.572.432 | 162.283.083 |
| 2. | Chứng khoán đầu tư giữ đến ngày đáo hạn | 14.2 | 95.722.385 | 73.734.542 |
| 3. | Dự phòng rủi ro chứng khoán đầu tư | 14.4 | (901.694) | (381.176) |
| VIII. | Góp vốn, đầu tư dài hạn | 15 | 3.113.075 | 2.968.160 |
| 1. | Vốn góp liên doanh | 15.1 | 2.314.557 | 2.243.217 |
| 2. | Đầu tư vào công ty liên kết | 15.2 | 697.727 | 628.324 |
| 3. | Góp vốn, đầu tư dài hạn khác |  | 214.888 | 215.076 |
| 4. | Dự phòng giảm giá đầu tư dài hạn | 15.3 | (114.097) | (118.457) |
| IX. | Tài sản cố định | 16 | 11.096.141 | 10.539.477 |
| 1. | Tài sản cố định hữu hình | 16.1 | 6.401.362 | 6.103.314 |
| a. | Nguyên giá tài sản cố định |  | 15.608.346 | 14.599.661 |
| b. | Hao mòn tài sản cố định |  | (9.206.984) | (8.496.347) |
| 2. | Tài sản cố định vô hình | 16.2 | 4.694.779 | 4.436.163 |
| a. | Nguyên giá tài sản cố định |  | 7.153.285 | 6.639.598 |
| b. | Hao mòn tài sản cố định |  | (2.458.506) | (2.203.435) |
| X. | Tài sản Có khác | 17 | 45.641.031 | 38.282.498 |
| 1. | Các khoản phải thu |  | 25.922.204 | 22.734.826 |
| 2. | Các khoản lãi, phí phải thu |  | 15.552.516 | 12.906.178 |
| 3. | Tài sản thuế thu nhập doanh nghiệp hoãn lại | 34.2 | 36.982 | 35.542 |
| 4. | Tài sản Có khác |  | 4.451.584 | 3.214.895 |
| 5. | Dự phòng rủi ro cho các tài sản Có nôi bằng khác |  | (322.255) | (608.943) |
|  | TỔNG TÀI SẢN |  | 2.300.868.728 | 2.120.676.711 |

---

### Câu 609 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tổng tài sản, GTCG nhận thế chấp, cầm cố và chiết khấu, tái chiết khấu của ACB tăng bao nhiêu phần trăm từ cuối năm 2022 đến cuối năm 2025?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `ACB` | Năm: `['2022', '2025']` | Scope: `unknown`
4. **Primary candidate**: `ACB_financial_statements_2022_separate`
5. **Alternative candidates**: `ACB_financial_statements_2025_consolidated, ACB_financial_statements_2023_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - ACB_financial_statements_2022_consolidated
  - ACB_financial_statements_2025_consolidated
candidate_documents_found:
  - ACB_financial_statements_2022_separate
  - ACB_financial_statements_2025_consolidated

required_evidence_slots:
  - gtcg_the_chap_2022_same_scope
  - gtcg_the_chap_2025_same_scope
covered_evidence_slots:
  - gtcg_the_chap_2022_separate
  - gtcg_the_chap_2025_consolidated
missing_evidence_slots:
  - gtcg_the_chap_2022_and_2025_aligned_scope

calculation_formula: (gtcg_2025 - gtcg_2022) / gtcg_2022 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Giá trị 2022 và 2025 phải cùng scope (cùng hợp nhất hoặc cùng riêng lẻ)

#### Candidate Report: `ACB_financial_statements_2022_separate` (Table ID: `ACB_financial_statements_2022_separate|table_88`)
- **7. Tiêu đề bảng và đơn vị**: `36.1 Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tái chiết khấu` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Tổng tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu`
- **10. Giá trị AI chọn**: **`870.326.453`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ACB\2022\ACB_financial_statements_2022_separate\ACB_financial_statements_2022_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ACB_financial_statements_2022_separate|table_88` | Trang: `64` | Vị trí trong TXT: `Dòng 2073-2073`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31.12.2022Triệu VND | 31.12.2021Triệu VND |
| Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng |
| Bất động sản | 769.521.588 | 676.049.972 |
| Hàng tồn kho | 312.293 | 569.280 |
| Máy móc, thiết bị | 3.698.194 | 4.305.861 |
| Giấy tờ có giá | 28.542.216 | 23.927.788 |
| Trong đó: | Trong đó: | Trong đó: |
| - GTCG do doanh nghiệp phát hành | 28.542.216 | 23.927.788 |
| Tài sản khác | 20.794.373 | 14.153.147 |
|  | 822.868.664 | 719.006.048 |
| Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác |
| Bất động sản | 791.922 | 694.569 |
| Giấy tờ có giá | 5.521.500 | 5.991.000 |
| Tài sản khác | 41.144.367 | 16.262.143 |
|  | 47.457.789 | 22.947.712 |
| Tổng tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu | 870.326.453 | 741.953.760 |

#### Candidate Report: `ACB_financial_statements_2025_consolidated` (Table ID: `ACB_financial_statements_2025_consolidated|table_98`)
- **7. Tiêu đề bảng và đơn vị**: `38.1 Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tái chiết khấu` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Tổng tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu`
- **10. Giá trị AI chọn**: **`870.326.453`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ACB\2025\ACB_financial_statements_2025_consolidated\ACB_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ACB_financial_statements_2025_consolidated|table_98` | Trang: `74` | Vị trí trong TXT: `Dòng 2420-2420`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31.12.2025Triệu VND | 31.12.2024Triệu VND |
| Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu của khách hàng |
| Bất động sản | 1.067.681.534 | 1.050.007.290 |
| Hàng tồn kho | 3.508.908 | 785.201 |
| Máy móc, thiết bị | 6.201.234 | 4.006.319 |
| Giấy tờ có giá | 115.564.606 | 179.447.364 |
| Trong đó: | Trong đó: | Trong đó: |
| - GTCG do doanh nghiệp phát hành | 115.564.606 | 179.447.364 |
| Tài sản khác | 53.360.504 | 35.516.569 |
|  | 1.246.316.786 | 1.269.762.743 |
| Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác | Tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu của các tổ chức tín dụng khác |
| Tiền gửi của các TCTD khác | 50.250.000 | 58.054.300 |
| Bất động sản | - | 836.222 |
| Giấy tờ có giá | - | 100.000 |
|  | 50.250.000 | 58.990.522 |
| Tổng tài sản, GTCG nhận thế chấp, cảm cố và chiết khấu, tải chiết khấu | 1.296.566.786 | 1.328.753.265 |

---

### Câu 616 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Chênh lệch giá trị còn lại Tài sản cố định hữu hình của VJC giữa cuối năm 2018 và cuối năm 2015 là bao nhiêu nghìn tỷ đồng?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `VJC` | Năm: `['2018', '2015']` | Scope: `unknown`
4. **Primary candidate**: `VJC_financial_statements_2018_consolidated`
5. **Alternative candidates**: `VJC_financial_statements_2019_consolidated, VJC_financial_statements_2015_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - VJC_financial_statements_2015_consolidated
  - VJC_financial_statements_2018_consolidated
candidate_documents_found:
  - VJC_financial_statements_2018_consolidated
  - VJC_financial_statements_2019_consolidated

required_evidence_slots:
  - tscd_huu_hinh_2015
  - tscd_huu_hinh_2018
covered_evidence_slots:
  - tscd_huu_hinh_2018
missing_evidence_slots:
  - tscd_huu_hinh_2015

calculation_formula: tscd_huu_hinh_2018 - tscd_huu_hinh_2015
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: nghìn tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần đảm bảo đúng chỉ tiêu TSCĐ hữu hình (không phải vô hình) cho năm 2015 và 2018

#### Candidate Report: `VJC_financial_statements_2018_consolidated` (Table ID: `VJC_financial_statements_2018_consolidated|table_30`)
- **7. Tiêu đề bảng và đơn vị**: `13. Tài sản cố định vô hình` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1`
- **9. Dòng AI chọn**: `Số dư cuối năm`
- **10. Giá trị AI chọn**: **`3.181.862.601`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VJC\2018\VJC_financial_statements_2018_consolidated\VJC_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VJC_financial_statements_2018_consolidated|table_30` | Trang: `33` | Vị trí trong TXT: `Dòng 978-978`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 |
| --- | --- |
|  | Phần mềm máy vi tính VND |
| Nguyên giá | Nguyên giá |
| Số dư đầu năm | 29.680.011.655 |
| Tăng trong năm | 272.000.000 |
| Số dư cuối năm | 29.952.011.655 |
| Giá trị hao mòn lũy kế | Giá trị hao mòn lũy kế |
| Số dư đầu năm | 24.497.692.150 |
| Phân bổ trong năm | 2.272.456.904 |
| Số dư cuối năm | 26.770.149.054 |
| Giá trị còn lại | Giá trị còn lại |
| Số dư đầu năm | 5.182.319.505 |
| Số dư cuối năm | 3.181.862.601 |

#### Candidate Report: `VJC_financial_statements_2019_consolidated` (Table ID: `VJC_financial_statements_2019_consolidated|table_24`)
- **7. Tiêu đề bảng và đơn vị**: `12. Tài sản cố định vô hình` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1`
- **9. Dòng AI chọn**: `Số dư cuối năm`
- **10. Giá trị AI chọn**: **`3.181.862.601`** (Đơn vị: `nghìn tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VJC\2019\VJC_financial_statements_2019_consolidated\VJC_financial_statements_2019_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VJC_financial_statements_2019_consolidated|table_24` | Trang: `31` | Vị trí trong TXT: `Dòng 928-928`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 |
| --- | --- |
|  | Phần mềm máy vi tính VND |
| Nguyên giá | Nguyên giá |
| Số dư đầu năm | 29.952.011.655 |
| Tăng trong năm | 866.099.000 |
| Số dư cuối năm | 30.818.110.655 |
| Giá trị hao mòn lũy kế | Giá trị hao mòn lũy kế |
| Số dư đầu năm | 26.770.149.054 |
| Khấu hao trong năm | 1.760.923.990 |
| Số dư cuối năm | 28.531.073.044 |
| Giá trị còn lại | Giá trị còn lại |
| Số dư đầu năm | 3.181.862.601 |
| Số dư cuối năm | 2.287.037.611 |

---

### Câu 650 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tỷ suất tăng trưởng doanh thu hoạt động tài chính của SSI từ năm 2020 đến năm 2023 là bao nhiêu %?
2. **Operation dự đoán**: `growth_rate`
3. **Các ticker, năm và scope cần tìm**: Ticker: `SSI` | Năm: `['2020', '2023']` | Scope: `unknown`
4. **Primary candidate**: `SSI_financial_statements_2023_separate`
5. **Alternative candidates**: `SSI_financial_statements_2023_consolidated, SSI_financial_statements_2020_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - SSI_financial_statements_2020_separate
  - SSI_financial_statements_2023_separate
candidate_documents_found:
  - SSI_financial_statements_2023_separate
  - SSI_financial_statements_2023_consolidated

required_evidence_slots:
  - doanh_thu_tc_2020
  - doanh_thu_tc_2023
covered_evidence_slots:
  - doanh_thu_tc_2023
missing_evidence_slots:
  - doanh_thu_tc_2020

calculation_formula: (doanh_thu_tc_2023 - doanh_thu_tc_2020) / doanh_thu_tc_2020 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung tổng doanh thu hoạt động tài chính năm 2020

#### Candidate Report: `SSI_financial_statements_2023_separate` (Table ID: `SSI_financial_statements_2023_separate|table_21`)
- **7. Tiêu đề bảng và đơn vị**: `Tăng lợi nhuận sau thuế do:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1`
- **9. Dòng AI chọn**: `9. Doanh thu hoạt động tư vấn tài chính`
- **10. Giá trị AI chọn**: **`54.335.094.105`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\SSI\2023\SSI_financial_statements_2023_separate\SSI_financial_statements_2023_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `SSI_financial_statements_2023_separate|table_21` | Trang: `28` | Vị trí trong TXT: `Dòng 689-689`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 |
| --- | --- |
| Tăng lãi từ các tài sản tài chính FVTPL và AFS | 1.155.621.051.749 |
| Giảm lãi từ các khoản cho vay và phải thu | (232.438.303.709) |
| Giảm doanh thu nghiệp vụ môi giới chứng khoán | (205.077.787.177) |
| Tăng từ các chỉ tiêu doanh thu hoạt động khác, doanh thu hoạt động tài chính và thu nhập khác | 11.065.900.394 |
| Giảm lỗ từ các tài sản tài chính FVTPL và AFS | 240.937.984.548 |
| Giảm chỉ phí nghiệp vụ môi giới chứng khoán | 20.268.693.304 |
| Tăng các chỉ phí hoạt động khác, chỉ phí quản lý và chỉ phí tài chính | (287.818.655.310) |
| Tăng chỉ phí thuế TNDN | (135.062.737.295) |
| Tăng lợi nhuận sau thuế | 567.496.146.504 |

#### Candidate Report: `SSI_financial_statements_2023_consolidated` (Table ID: `SSI_financial_statements_2023_consolidated|table_21`)
- **7. Tiêu đề bảng và đơn vị**: `Tăng lợi nhuận sau thuế do:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1`
- **9. Dòng AI chọn**: `9. Doanh thu hoạt động tư vấn tài chính`
- **10. Giá trị AI chọn**: **`54.335.094.105`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\SSI\2023\SSI_financial_statements_2023_consolidated\SSI_financial_statements_2023_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `SSI_financial_statements_2023_consolidated|table_21` | Trang: `28` | Vị trí trong TXT: `Dòng 690-690`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 |
| --- | --- |
| Tăng lãi từ các tài sản tài chính FVTPL và AFS | 1.149.746.317.713 |
| Giảm lãi từ các khoản cho vay và phải thu | (232.438.303.709) |
| Giảm doanh thu nghiệp vụ môi giới chứng khoán | (204.467.616.868) |
| Tăng từ các chỉ tiêu doanh thu hoạt động khác, doanh thu hoạt động tài chính và thu nhập khác | 43.083.421.671 |
| Giảm lỗ từ các tài sản tài chính FVTPL và AFS | 279.598.134.411 |
| Giảm chi phí nghiệp vụ môi giới chứng khoán | 20.268.693.304 |
| Tăng các chi phí hoạt động khác, chi phí quản lý và chi phí tài chính | (316.927.068.106) |
| Tăng chi phí thuế TNDN | (142.083.925.657) |
| Tăng lợi nhuận sau thuế | 596.779.652.759 |

---

### Câu 686 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tỷ suất lợi nhuận trước thuế của VNM năm 2023 là bao nhiêu phần trăm?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `VNM` | Năm: `['2023']` | Scope: `unknown`
4. **Primary candidate**: `VNM_financial_statements_2024_separate`
5. **Alternative candidates**: `VNM_financial_statements_2024_consolidated, VNM_financial_statements_2023_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - VNM_financial_statements_2023_consolidated
candidate_documents_found:
  - VNM_financial_statements_2024_separate
  - VNM_financial_statements_2024_consolidated

required_evidence_slots:
  - lntt_2023
  - doanh_thu_thuan_2023
covered_evidence_slots:[]
missing_evidence_slots:
  - lntt_2023
  - doanh_thu_thuan_2023

calculation_formula: lntt_2023 / doanh_thu_thuan_2023 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung lợi nhuận trước thuế và doanh thu thuần năm 2023 của VNM

#### Candidate Report: `VNM_financial_statements_2024_separate` (Table ID: `VNM_financial_statements_2024_separate|table_59`)
- **7. Tiêu đề bảng và đơn vị**: `(b) Đối chiếu thuế suất thực tế` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận kế toán trước thuế`
- **10. Giá trị AI chọn**: **`10.543.545.529.354`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VNM\2024\VNM_financial_statements_2024_separate\VNM_financial_statements_2024_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VNM_financial_statements_2024_separate|table_59` | Trang: `50` | Vị trí trong TXT: `Dòng 1564-1564`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2024VND | 2023VND |
| Lợi nhuận kế toán trước thuế | 11.243.489.707.213 | 10.543.545.529.354 |
| Thuế tính theo thuế suất của Công ty | 2.248.697.941.443 | 2.108.709.105.871 |
| Ảnh hưởng của chênh lệch thuế suất của các chi nhánh và nhà máy của Công ty | (58.311.949.336) | (52.320.569.557) |
| Thu nhập không chịu thuế | (121.453.484.964) | (42.290.416.814) |
| Thuế chuyển lợi nhuận từ công ty con ở nước ngoài | 22.348.883.102 | - |
| Chi phí không được khấu trừ thuế | 9.567.219.082 | 9.759.235.338 |
| Ưu đãi thuế | (120.612.233.211) | (195.855.653.227) |
| Thay đổi tài sản thuế thu nhập hoãn lại chưa được ghi nhận | (21.244.158.141) | 33.329.882.203 |
| Chi phí/(lợi ích) thuế hiện hành liên quan đến thu nhập chịu thuế của các năm trước | 22.083.666.289 | (28.231.794.683) |
| Chi phí thuế thu nhập | 1.981.075.884.264 | 1.833.099.789.131 |

#### Candidate Report: `VNM_financial_statements_2024_consolidated` (Table ID: `VNM_financial_statements_2024_consolidated|table_68`)
- **7. Tiêu đề bảng và đơn vị**: `(b) Đối chiếu thuế suất thực tế` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Lợi nhuận kế toán trước thuế`
- **10. Giá trị AI chọn**: **`10.543.545.529.354`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VNM\2024\VNM_financial_statements_2024_consolidated\VNM_financial_statements_2024_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VNM_financial_statements_2024_consolidated|table_68` | Trang: `59` | Vị trí trong TXT: `Dòng 1984-1984`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2024VND | 2023VND |
| Lợi nhuận kế toán trước thuế | 11.599.653.741.335 | 10.967.899.391.486 |
| Thuế theo thuế suất của Công ty | 2.319.930.748.267 | 2.193.579.878.298 |
| Ảnh hưởng của chênh lệch thuế suất của các công ty con,các chi nhánh và các nhà máy của Công ty | (89.044.529.566) | (76.642.661.751) |
| Thu nhập không chịu thuế | (1.802.609.678) | (1.263.935.680) |
| Chi phí không được khấu trừ thuế | 14.388.792.656 | 14.305.648.993 |
| Ưu đãi thuế | (167.508.781.967) | (262.068.460.614) |
| Thuế chuyển lợi nhuận từ công ty con ở nước ngoài | 22.348.883.102 | - |
| Thay đổi tài sản thuế thu nhập hoãn lại chưa được ghi nhận | 3.246.064.741 | 108.762.039.890 |
| Chi phí/(lợi ích) thuế thu nhập hiện hành liên quan đếnthu nhập chịu thuế của các năm trước | 45.202.183.832 | (28.127.282.701) |
| Chi phí thuế thu nhập | 2.146.760.751.387 | 1.948.545.226.435 |

---

### Câu 688 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tỷ trọng khoản phải thu ngắn hạn khác trong tổng khoản phải thu khác của CTCP Bluemarq Group cuối năm 2018 là bao nhiêu %?
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DXG` | Năm: `['2018']` | Scope: `unknown`
4. **Primary candidate**: `DXG_financial_statements_2018_separate`
5. **Alternative candidates**: `DXG_financial_statements_2018_consolidated, DXG_financial_statements_2019_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - DXG_financial_statements_2018_consolidated
candidate_documents_found:
  - DXG_financial_statements_2018_separate
  - DXG_financial_statements_2018_consolidated

required_evidence_slots:
  - phai_thu_ngan_han_khac_2018
  - tong_phai_thu_khac_2018
covered_evidence_slots:
  - phai_thu_ngan_han_khac_2018
missing_evidence_slots:
  - tong_phai_thu_khac_2018

calculation_formula: phai_thu_ngan_han_khac_2018 / tong_phai_thu_khac_2018 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần bổ sung đúng dòng tổng khoản phải thu khác và phải thu ngắn hạn khác

#### Candidate Report: `DXG_financial_statements_2018_separate` (Table ID: `DXG_financial_statements_2018_separate|table_15`)
- **7. Tiêu đề bảng và đơn vị**: `9. PHẢI THU NGÁN HẠN KHÁC` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `7. Phải trả ngắn hạn khác`
- **10. Giá trị AI chọn**: **`1.989.989.640.969`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DXG\2018\DXG_financial_statements_2018_separate\DXG_financial_statements_2018_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DXG_financial_statements_2018_separate|table_15` | Trang: `22` | Vị trí trong TXT: `Dòng 1195-1195`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Số cuối năm | VND Số đầu năm |
| Vốn góp cửa các hợp đồng hợp tác kinh doanh ("HĐHTKD") (i) | 780.967.875.024 | 995.146.493.163 |
| - Công ty Cổ phần Vina Holdings | 71.000.000.000 | 175.000.000.000 |
| - Công ty Cổ phần Bất động sản LinkGroup | 23.025.188.000 | 23.025.188.000 |
| - Công ty Cổ phần Địa ốc Sài Gòn | - | 100.000.000.000 |
| - Khác | 6.283.419.826 | - |
| - Các bên liên quan | 680.659.267.198 | 697.121.305.163 |
| Tạm ứng góp vốn (ii) | 303.594.480.000 | - |
| Tạm ứng đầu tư | 54.683.618.750 | 105.163.564.000 |
| - Công ty Cổ phần Đầu tư và Thương mại Việt Tín | 48.600.000.000 | 48.600.000.000 |
| - Tổng Công ty Cổ phần Xây lắp Dầu khí Việt Nam | - | 29.251.650.000 |
| - Khác | 6.083.618.750 | 27.311.914.000 |
| Tạm ứng nhân viên | 18.261.038.083 | 30.174.016.311 |
| Ký quý, ký cược | 14.642.035.232 | 12.882.867.492 |
| Phải thu lãi cho vay | 5.843.029.492 | 1.545.625.150 |
| Cổ tức | 2.125.818.182 | 1.160.250.000 |
| Khác | 4.706.380.899 | 7.420.006.106 |
| TỔNG CỘNG | 1.184.824.275.662 | 1.153.492.822.222 |
| Dự phòng phải thu ngắn hạn khác(Thuyết minh số 10) | (9.124.886.323) | (9.124.886.323) |
| GIÁ TRỊ THUÀN | 1.175.699.389.339 | 1.144.367.935.899 |
| Trong đó: |  |  |
| Phải thu bên liên quan (Thuyết minh số 31) | 970.687.349.862 | 706.342.204.629 |
| Phải thu bên khác | 214.136.925.800 | 447.150.617.593 |

#### Candidate Report: `DXG_financial_statements_2018_consolidated` (Table ID: `DXG_financial_statements_2018_consolidated|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `7. Phải trả ngắn hạn khác`
- **10. Giá trị AI chọn**: **`1.989.989.640.969`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DXG\2018\DXG_financial_statements_2018_consolidated\DXG_financial_statements_2018_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DXG_financial_statements_2018_consolidated|table_5` | Trang: `8` | Vị trí trong TXT: `Dòng 287-287`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | NGUỒN VỐN | Thuyết minh | Số cuối năm | Số đầu năm |
| 300 | C. NỘ PHẢI TRẢ |  | 7.529.620.654.558 | 5.610.557.388.547 |
| 310 | I. Nợ ngắn hạn |  | 5.117.630.826.276 | 3.726.609.085.491 |
| 311 | 1. Phải trả người bán ngắn hạn | 20 | 580.973.842.865 | 315.689.857.194 |
| 312 | 2. Người mua trả tiền trước ngắn hạn | 21 | 1.029.005.405.207 | 1.396.383.701.852 |
| 313 | 3. Thuế và các khoản phải nộp Nhà nước | 22 | 465.584.800.083 | 272.628.162.229 |
| 314 | 4. Phải trả người lao động |  | 83.334.564.108 | 68.309.329.648 |
| 315 | 5. Chi phí phải trả ngắn hạn | 23 | 435.598.701.994 | 211.531.450.834 |
| 318 | 6. Doanh thu chưa thực hiện ngắn hạn | 24 | 19.338.862.336 | 12.103.692.885 |
| 319 | 7. Phải trả ngắn hạn khác | 25 | 1.989.989.640.969 | 753.085.073.805 |
| 320 | 8. Vay ngắn hạn | 26 | 471.425.076.235 | 658.181.022.456 |
| 321 | 9. Dự phòng phải trả ngắn hạn |  | 381.395.323 | 1.393.447.186 |
| 322 | 10. Quỹ khen thưởng, phúc lợi |  | 41.998.537.156 | 37.303.347.402 |
| 330 | II. Nợ dài hạn |  | 2.411.989.828.282 | 1.883.948.303.056 |
| 336 | 1. Doanh thu chưa thực hiện dài hạn | 24 | - | 1.607.604.898 |
| 337 | 2. Phải trả dài hạn khác |  | 8.741.045.131 | 8.701.662.484 |
| 338 | 3. Vay dài hạn | 26 | 2.394.395.462.491 | 1.871.223.631.512 |
| 342 | 4. Dự phòng phải trả dài hạn |  | 8.853.320.660 | 2.415.404.162 |
| 400 | D. VỐN CHỦ SỞ HỮU |  | 6.199.094.085.983 | 4.653.845.177.565 |
| 410 | I. Vốn chủ sở hữu | 27.1 | 6.199.094.085.983 | 4.653.845.177.565 |
| 411 | 1. Vốn cổ phần |  | 3.500.714.120.000 | 3.031.926.860.000 |
| 411a | - Cổ phiếu phổ thông có quyền biểu quyết |  | 3.500.714.120.000 | 3.031.926.860.000 |
| 412 | 2. Thặng dư vốn cổ phần |  | 10.867.980.806 | 10.867.980.806 |
| 415 | 3. Cổ phiếu quỹ |  | (2.500.560.000) | (2.500.560.000) |
| 418 | 4. Quỹ đầu tư phát triển |  | 35.018.748.857 | 27.527.428.669 |
| 421 | 5. Lợi nhuận sau thuế chưa phân phối |  | 1.455.564.086.735 | 745.716.430.895 |
| 421a | - Lợi nhuận sau thuế chưa phân phối lũy kế đến cuối năm trước |  | 277.367.297.157 | - |
| 421b | - Lợi nhuận sau thuế chưa phân phối năm nay |  | 1.178.196.789.578 | 745.716.430.895 |
| 429 | 6. Lợi ích cổ đông không kiểm soát |  | 1.199.429.709.585 | 840.307.037.195 |
| 440 | TỔNG CỘNG NGUỒN VỐN |  | 13.728.147.46.541 | 10.264.402.566.112 |

---

### Câu 701 — 🟢 EVIDENCE_COMPLETE (Đủ evidence - Sửa hoàn chỉnh)

1. **Câu hỏi đầy đủ**: Tỷ lệ chi phí bán hàng trên doanh thu thuần của công ty mẹ Công ty CP Phát triển Hạ tầng Kỹ thuật năm 2020 là bao nhiêu %?
2. **Operation dự đoán**: `ratio`
3. **Các ticker, năm và scope cần tìm**: Ticker: `IJC` | Năm: `['2020']` | Scope: `separate`
4. **Primary candidate**: `IJC_financial_statements_2021_separate`
5. **Alternative candidates**: `IJC_financial_statements_2020_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_COMPLETE
scope_resolution: separate
candidate_documents_requested:
  - IJC_financial_statements_2020_separate
  - IJC_financial_statements_2021_separate
candidate_documents_found:
  - IJC_financial_statements_2021_separate
  - IJC_financial_statements_2020_separate

required_evidence_slots:
  - chi_phi_ban_hang_2020
  - doanh_thu_thuan_2020
covered_evidence_slots:
  - chi_phi_ban_hang_2020
  - doanh_thu_thuan_2020
missing_evidence_slots:[]

calculation_formula: chi_phi_ban_hang_2020 / doanh_thu_thuan_2020 * 100
calculation_inputs:
  chi_phi_ban_hang_2020: 31609505169
  doanh_thu_thuan_2020: 1973219114988

source_raw_value: 31.609.505.169 / 1.973.219.114.988
source_unit: đồng
target_unit: %
normalized_answer: 1.6019257531
```

#### Candidate Report: `IJC_financial_statements_2021_separate` (Table ID: `IJC_financial_statements_2021_separate|table_8`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Chi phí bán hàng / Doanh thu thuần`
- **10. Giá trị AI chọn**: **`31.609.505.169 / 1.973.219.114.988`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\IJC\2021\IJC_financial_statements_2021_separate\IJC_financial_statements_2021_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `IJC_financial_statements_2021_separate|table_8` | Trang: `12` | Vị trí trong TXT: `Dòng 428-428`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
| CHỈ TIÊU | CHỈ TIÊU | Mã số | Thuyết minh | Năm nay | Năm trước |
| 1. | Doanh thu bán hàng và cung cấp dịch vụ | 01 | VI.1 | 2.431.732.731.594 | 1.994.702.399.459 |
| 2. | Các khoản giảm trừ doanh thu | 02 | VI.2 | 11.291.785.008 | 21.483.284.471 |
| 3. | Doanh thu thuần về bán hàng và cung cấp dịch vụ | 10 |  | 2.420.440.946.586 | 1.973.219.114.988 |
| 4. | Giá vốn hàng bán | 11 | VI.3 | 1.458.610.413.310 | 1.327.256.343.886 |
| 5. | Lợi nhuận gộp về bán hàng và cung cấp dịch vụ | 20 |  | 961.830.533.276 | 645.962.771.102 |
| 6. | Doanh thu hoạt động tài chính | 21 | VI.4 | 10.441.019.974 | 11.303.534.178 |
| 7. | Chi phí tài chính | 22 | VI.5 | 115.063.311.539 | 130.938.404.250 |
| 7. | Trong đó: chi phí lãi vay | 23 |  | 102.900.730.009 | 72.794.957.781 |
| 8. | Chi phí bán hàng | 25 | VI.6 | 38.345.232.191 | 31.609.505.169 |
| 9. | Chi phí quản lý doanh nghiệp | 26 | VI.7 | 44.694.379.443 | 31.836.686.206 |
| 10. | Lợi nhuận thuần từ hoạt động kinh doanh | 30 |  | 774.168.630.077 | 462.881.709.655 |
| 11. | Thu nhập khác | 31 | VI.8 | 21.009.705.656 | 24.201.398.435 |
| 12. | Chi phí khác | 32 | VI.9 | 15.182.299.051 | 16.875.383.726 |
| 13. | Lợi nhuận khác | 40 |  | 5.827.406.605 | 7.326.014.709 |
| 14. | Tổng lợi nhuận kế toán trước thuế | 50 |  | 779.996.036.682 | 470.207.724.364 |
| 15. | Chi phí thuế thu nhập doanh nghiệp hiện hành | 51 | V.16 | 156.432.803.874 | 84.227.997.954 |
| 16. | Chi phí thuế thu nhập doanh nghiệp hoãn lại | 52 |  | - | - |
| 17. | Lợi nhuận sau thuế thu nhập doanh nghiệp | 60 |  | 623.563.232.808 | 385.979.726.410 |
| 18. | Lãi cơ bản trên cổ phiếu | 70 | VI.10 | - | - |
| 19. | Lãi suy giảm trên cổ phiếu | 71 | VI.10 | - | - |

#### Candidate Report: `IJC_financial_statements_2020_separate` (Table ID: `IJC_financial_statements_2020_separate|table_7`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị tính: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Chi phí bán hàng / Doanh thu thuần`
- **10. Giá trị AI chọn**: **`31.609.505.169 / 1.973.219.114.988`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\IJC\2020\IJC_financial_statements_2020_separate\IJC_financial_statements_2020_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `IJC_financial_statements_2020_separate|table_7` | Trang: `12` | Vị trí trong TXT: `Dòng 439-439`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| CHỈ TIÊU | Mã số | Thuyết minh | Năm nay | Năm trước |
| 1. Doanh thu bán hàng và cung cấp dịch vụ | 01 | VI.1 | 1.994.702.399.459 | 1.352.493.907.236 |
| 2. Các khoản giảm trừ doanh thu | 02 | VI.2 | 21.483.284.471 | 56.144.436.786 |
| 3. Doanh thu thuần về bán hàng và cung cấp dịch vụ | 10 |  | 1.973.219.114.988 | 1.296.349.470.450 |
| 4. Giá vốn hàng bán | 11 | VI.3 | 1.327.256.343.886 | 877.651.627.117 |
| 5. Lợi nhuận gộp về bán hàng và cung cấp dịch vụ | 20 |  | 645.962.771.102 | 418.697.843.333 |
| 6. Doanh thu hoạt động tài chính | 21 | VI.4 | 11.303.534.178 | 49.790.387.314 |
| 7. Chi phí tài chính | 22 | VI.5 | 130.938.404.250 | 76.733.017.247 |
| Trong đó: chi phí lãi vay | 23 |  | 72.794.957.781 | 34.144.011.575 |
| 8. Chi phí bán hàng | 25 | VI.6 | 31.609.505.169 | 35.368.850.309 |
| 9. Chi phí quản lý doanh nghiệp | 26 | VI.7 | 31.836.686.206 | 26.054.122.199 |
| 10. Lợi nhuận thuần từ hoạt động kinh doanh | 30 |  | 462.881.709.655 | 330.332.240.892 |
| 11. Thu nhập khác | 31 | VI.8 | 24.201.398.435 | 21.109.695.404 |
| 12. Chi phí khác | 32 | VI.9 | 16.875.383.726 | 13.506.556.795 |
| 13. Lợi nhuận khác | 40 |  | 7.326.014.709 | 7.603.138.609 |
| 14. Tổng lợi nhuận kế toán trước thuế | 50 |  | 470.207.724.364 | 337.935.379.501 |
| 15. Chi phí thuế thu nhập doanh nghiệp hiện hành | 51 | V.16 | 84.227.997.954 | 50.326.418.830 |
| 16. Chi phí thuế thu nhập doanh nghiệp hoãn lại | 52 |  | - | - |
| 17. Lợi nhuận sau thuế thu nhập doanh nghiệp | 60 |  | 385.979.726.410 | 287.608.960.671 |
| 18. Lãi cơ bản trên cổ phiếu | 70 | VI.10 | - | - |
| 19. Lãi suy giảm trên cổ phiếu | 71 | VI.10 | - | - |

---

### Câu 712 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tỉ trọng chi phí tài chính trên doanh thu thuần của CTCP Điện Gia Lai năm 2025 là bao nhiêu (%)
2. **Operation dự đoán**: `lookup`
3. **Các ticker, năm và scope cần tìm**: Ticker: `GEG` | Năm: `['2025']` | Scope: `unknown`
4. **Primary candidate**: `GEG_financial_statements_2025_separate`
5. **Alternative candidates**: `GEG_financial_statements_2025_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - GEG_financial_statements_2025_separate
  - GEG_financial_statements_2025_consolidated
candidate_documents_found:
  - GEG_financial_statements_2025_separate
  - GEG_financial_statements_2025_consolidated

required_evidence_slots:
  - chi_phi_tc_2025
  - doanh_thu_thuan_2025
covered_evidence_slots:
  - chi_phi_tc_2025_separate
  - doanh_thu_thuan_2025_separate
missing_evidence_slots:
  - chot_scope_separate_or_consolidated

calculation_formula: chi_phi_tc_2025 / doanh_thu_thuan_2025 * 100
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần chốt separate hay consolidated vì hai tỷ lệ khác nhau

#### Candidate Report: `GEG_financial_statements_2025_separate` (Table ID: `GEG_financial_statements_2025_separate|table_7`)
- **7. Tiêu đề bảng và đơn vị**: `VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `5. Chi phí tài chính`
- **10. Giá trị AI chọn**: **`58.191.308.042`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\GEG\2025\GEG_financial_statements_2025_separate\GEG_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `GEG_financial_statements_2025_separate|table_7` | Trang: `13` | Vị trí trong TXT: `Dòng 457-457`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | CHỈ TIÊU | Thuyết minh | Năm nay | Năm trước |
| 10 | 1. Doanh thu thuần về bán hàng và cung cấp dịch vụ | 22.1 | 705.631.480.921 | 587.263.122.066 |
| 11 | 2. Giá vốn hàng bán và dịch vụ cung cấp | 23 | (390.579.205.709) | (276.325.648.265) |
| 20 | 3. Lợi nhuận gộp về bán hàng và cung cấp dịch vụ |  | 315.052.275.212 | 310.937.473.801 |
| 21 | 4. Doanh thu hoạt động tài chính | 22.2 | 305.944.464.029 | 229.792.536.299 |
| 22 | 5. Chi phí tài chính | 24 | 58.191.308.042 | (359.422.135.386) |
| 23 | Trong đó: Chi phí lãi vay |  | (133.621.728.681) | (219.866.767.192) |
| 26 | 6. Chi phí quản lý doanh nghiệp | 25 | (131.551.406.198) | (104.976.051.505) |
| 30 | 7. Lợi nhuận thuần từ hoạt động kinh doanh |  | 547.636.641.085 | 76.331.823.209 |
| 31 | 8. Thu nhập khác |  | 1.296.353.363 | 1.749.223.930 |
| 32 | 9. Chi phí khác |  | (1.160.558.427) | (1.248.039.780) |
| 40 | 10. Lợi nhuận khác |  | 135.794.936 | 501.184.150 |
| 50 | 11. Tổng lợi nhuận kế toán trước thuế |  | 547.772.436.021 | 76.833.007.359 |
| 51 | 12. Chi phí thuế TNDN hiện hành | 27.2 | (34.910.923.265) | (713.356.776) |
| 60 | 13. Lợi nhuận sau thuế TNDN |  | 512.861.512.756 | 76.119.650.583 |

#### Candidate Report: `GEG_financial_statements_2025_consolidated` (Table ID: `GEG_financial_statements_2025_consolidated|table_9`)
- **7. Tiêu đề bảng và đơn vị**: `VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `5. Chi phí tài chính`
- **10. Giá trị AI chọn**: **`58.191.308.042`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\GEG\2025\GEG_financial_statements_2025_consolidated\GEG_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `GEG_financial_statements_2025_consolidated|table_9` | Trang: `15` | Vị trí trong TXT: `Dòng 454-454`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
| Mã số | CHỈ TIÊU | Thuyết minh | Năm nay | Năm trước |
| 10 | 1. Doanh thu thuần về bán hàng và cung cấp dịch vụ | 24.1 | 2.998.867.342.581 | 2.325.314.422.750 |
| 11 | 2. Giá vốn hàng bán và dịch vụ cung cấp | 25 | (1.284.499.646.212) | (1.252.130.796.010) |
| 20 | 3. Lợi nhuận gộp về bán hàng và cung cấp dịch vụ |  | 1.714.367.696.369 | 1.073.183.626.740 |
| 21 | 4. Doanh thu hoạt động tài chính | 24.2 | 141.973.185.102 | 38.028.122.572 |
| 22 | 5. Chỉ phí tài chính | 26 | (683.259.056.290) | (801.100.868.886) |
| 23 | Trong đó: Chỉ phí lãi vay |  | (664.973.670.829) | (785.725.023.247) |
| 24 | 6. Phần lãi trong công ty liên kết | 16 | 4.986.976.457 | 5.367.117.999 |
| 25 | 7. Chỉ phí bán hàng |  | - | (25.000.000) |
| 26 | 8. Chỉ phí quản lý doanh nghiệp | 27 | (200.053.742.755) | (135.489.654.026) |
| 30 | 9. Lợi nhuận thuần từ hoạt động kinh doanh |  | 978.015.058.883 | 179.963.344.399 |
| 31 | 10. Thu nhập khác |  | 2.464.065.959 | 4.866.550.788 |
| 32 | 11. Chỉ phí khác |  | (1.814.529.453) | (3.299.299.015) |
| 40 | 12. Lợi nhuận khác |  | 649.536.506 | 1.567.251.773 |
| 50 | 13. Tổng lợi nhuận kế toán trước thuế |  | 978.664.595.389 | 181.530.596.172 |
| 51 | 14. Chỉ phí thuế TNDN hiện hành | 29.1 | (71.152.947.253) | (55.371.388.939) |
| 52 | 15. Thu nhập (chỉ phí) thuế thu nhập hoãn lại | 29.3 | 39.267.204.984 | (34.085.817.151) |
| 60 | 16. Lợi nhuận sau thuế TNDN |  | 946.778.853.120 | 92.073.390.082 |

---

### Câu 742 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Cuối năm 2019, số dư dự phòng rủi ro cho vay cụ thể của Ngân hàng TMCP Hàng hải Việt Nam chênh lệch bao nhiêu triệu đồng so với Ngân hàng TMCP Ngoại thương Việt Nam ?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `MSB, VCB` | Năm: `['2019']` | Scope: `unknown`
4. **Primary candidate**: `MSB_financial_statements_2020_consolidated`
5. **Alternative candidates**: `MSB_financial_statements_2020_separate, MSB_financial_statements_2019_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - MSB_financial_statements_2019_consolidated
  - VCB_financial_statements_2019_consolidated
candidate_documents_found:
  - MSB_financial_statements_2020_consolidated
  - MSB_financial_statements_2020_separate

required_evidence_slots:
  - du_phong_msb_2019
  - du_phong_vcb_2019
covered_evidence_slots:
  - du_phong_msb_2019
missing_evidence_slots:
  - du_phong_vcb_2019

calculation_formula: du_phong_msb_2019 - du_phong_vcb_2019
calculation_inputs:{}

source_raw_value: N/A
source_unit: triệu đồng
target_unit: triệu đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần đủ bảng dự phòng rủi ro cho vay của cả MSB và VCB năm 2019

#### Candidate Report: `MSB_financial_statements_2020_consolidated` (Table ID: `MSB_financial_statements_2020_consolidated|table_35`)
- **7. Tiêu đề bảng và đơn vị**: `Dự phòng rủi ro cho vay khách hàng bao gồm:` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Dự phòng cụ thể (ii)`
- **10. Giá trị AI chọn**: **`443.312`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MSB\2020\MSB_financial_statements_2020_consolidated\MSB_financial_statements_2020_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MSB_financial_statements_2020_consolidated|table_35` | Trang: `41` | Vị trí trong TXT: `Dòng 1612-1612`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2020Triệu VND | 31/12/2019Triệu VND |
| Dự phòng chung (i) | 555.137 | 442.735 |
| Dự phòng cụ thể (ii) | 287.874 | 443.312 |
|  | 843.011 | 886.047 |

#### Candidate Report: `MSB_financial_statements_2020_separate` (Table ID: `MSB_financial_statements_2020_separate|table_37`)
- **7. Tiêu đề bảng và đơn vị**: `Dự phòng rủi ro cho vay khách hàng bao gồm:` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Dự phòng cụ thể (ii)`
- **10. Giá trị AI chọn**: **`443.312`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\MSB\2020\MSB_financial_statements_2020_separate\MSB_financial_statements_2020_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `MSB_financial_statements_2020_separate|table_37` | Trang: `40` | Vị trí trong TXT: `Dòng 1496-1496`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2020Triệu VND | 31/12/2019Triệu VND |
| Dự phòng chung (i) | 552.874 | 440.529 |
| Dự phòng cụ thể (ii) | 279.217 | 437.623 |
|  | 832.091 | 878.152 |

---

### Câu 760 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Chênh lệch chi phí cho nhân viên năm 2024 của Ngân hàng TMCP Bắc Á so với Ngân hàng TMCP Quốc Dân là bao nhiêu triệu đồng?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `BAB, NVB` | Năm: `['2024']` | Scope: `unknown`
4. **Primary candidate**: `BAB_financial_statements_2025_consolidated`
5. **Alternative candidates**: `NVB_financial_statements_2024_separate, NVB_financial_statements_2024_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - BAB_financial_statements_2024_consolidated
  - NVB_financial_statements_2024_consolidated
candidate_documents_found:
  - BAB_financial_statements_2025_consolidated
  - NVB_financial_statements_2024_separate

required_evidence_slots:
  - chi_phi_nhan_vien_bab_2024
  - chi_phi_nhan_vien_nvb_2024
covered_evidence_slots:
  - chi_phi_nhan_vien_nvb_2024
missing_evidence_slots:
  - chi_phi_nhan_vien_bab_2024

calculation_formula: chi_phi_nhan_vien_bab_2024 - chi_phi_nhan_vien_nvb_2024
calculation_inputs:{}

source_raw_value: N/A
source_unit: triệu đồng
target_unit: triệu đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần đủ bảng chi phí nhân viên cho cả BAB và NVB năm 2024

#### Candidate Report: `BAB_financial_statements_2025_consolidated` (Table ID: `BAB_financial_statements_2025_consolidated|table_69`)
- **7. Tiêu đề bảng và đơn vị**: `Cho năm tài chính kết thúc ngày 31 tháng 12 năm 2025` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9`
- **9. Dòng AI chọn**: `07. Tiền chi trả cho nhân viên và hoạt động quản lý, công vụ`
- **10. Giá trị AI chọn**: **`(1.201.223)`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\BAB\2025\BAB_financial_statements_2025_consolidated\BAB_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `BAB_financial_statements_2025_consolidated|table_69` | Trang: `44` | Vị trí trong TXT: `Dòng 1469-1469`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Quá hạn | Không bị ảnh hưởng do định lại lãi suất | Đến 01 tháng | Từ 01 đến 03 tháng | Từ 03 đến 06 tháng | Từ 06 đến 12 tháng | Từ 01 đến 05 năm | Trên 5 năm | Tổng |
|  | Triệu VND | Triệu VND | Triệu VND | Triệu VND | Triệu VND | Triệu VND | Triệu VND | Triệu VND | Triệu VND |
| NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ | NỘ PHẢI TRẢ |
| I Tiền gửi và vay từ NHNN và các TCTD khác | - | - | 26.378.794 | 12 | 145 | 642 | 133 | - | 26.379.726 |
| II Tiền gửi của khách hàng | - | 392.873 | 24.429.626 | 27.283.506 | 35.187.047 | 31.253.016 | 8.477.567 | - | 127.023.635 |
| III Vốn tài trợ, ủy thác đầu tư, cho vay tổ chức tín dụng chịu rủi ro | - | - | - | - | - | - | 63.579 | - | 63.579 |
| IV Phát hành giấy tờ có giá | - | - | - | - | 2.000.000 | 3.000.000 | 15.734.955 | 4.165.400 | 24.900.355 |
| V Các khoản nợ khác | - | 4.144.103 | - | - | - | - | - | - | 4.144.103 |
|  | - | 4.536.976 | 50.808.420 | 27.283.518 | 37.187.192 | 34.253.658 | 24.276.234 | 4.165.400 | 182.511.398 |
| Mức chênh lệch nhạy cảm với lãi suất nội bằng | 1.824.486 | 3.668.919 | 3.348.486 | 66.253.428 | (30.649.740) | (12.292.916) | (15.426.013) | (1.817.914) | 14.908.736 |
| Các cam kết ngoại bằng có tác động tới mức độ nhạy cảm với lãi suất của các tài sản và công nợ (ròng) | - | - | - | - | - | - | - | - | - |
| Mức chênh lệch nhạy cảm với lãi suất nội, ngoại bằng | 1.824.486 | 3.668.919 | 3.348.486 | 66.253.428 | (30.649.740) | (12.292.916) | (15.426.013) | (1.817.914) | 14.908.736 |

#### Candidate Report: `NVB_financial_statements_2024_separate` (Table ID: `NVB_financial_statements_2024_separate|table_55`)
- **7. Tiêu đề bảng và đơn vị**: `Băng dưới đây tóm tắt rủi ro lãi suất của Ngân hàng tại ngày 31 tháng 12 năm 2024:` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9`
- **9. Dòng AI chọn**: `07. Tiền chi trả cho nhân viên và hoạt động quản lý, công vụ`
- **10. Giá trị AI chọn**: **`(1.201.223)`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\NVB\2024\NVB_financial_statements_2024_separate\NVB_financial_statements_2024_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `NVB_financial_statements_2024_separate|table_55` | Trang: `49` | Vị trí trong TXT: `Dòng 1686-1686`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 | column_9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chỉ tiêu | Quá hạn | Không chịu lãi | Đến 01 tháng | Từ 01 đến 03 tháng | Từ 03 đến 06 tháng | Từ 06 đến 12 tháng | Từ 1 đến 5 năm | Trên 5 năm | Tổng |
| Tiền mặt, vàng bạc, đá quý | - | 296.645 | - | - | - | - | - | - | 296.645 |
| Tiền gửi tại NHNN | - | - | 3.507.305 | - | - | - | - | - | 3.507.305 |
| Tiền gửi và cho vay các TCTD khác (*) | - | - | 15.073.929 | - | - | - | - | - | 15.073.929 |
| Cho vay khách hàng (*) | 10.608.555 | - | 12.641.886 | 36.132.504 | 2.506.986 | 1.295.618 | 7.554.251 | 434.920 | 71.174.720 |
| Chứng khoán đầu tư (*) | 31.554 | - | - | - | 90.655 | 3.133.049 | 13.637.271 | 1.983.264 | 18.875.793 |
| Góp vốn, đầu tư dài hạn (*) | - | - | - | - | - | - | - | 919.600 | 919.600 |
| Tài sản cố định | - | 920.869 | - | - | - | - | - | - | 920.869 |
| Tài sản Có khác (*) | - | 6.656.571 | 159.480 | 67.830 | 8.901 | 2.045.285 | 2.063.351 | 146.457 | 11.147.875 |
| Tổng Tài sản | 10.640.109 | 7.874.085 | 31.382.600 | 36.200.334 | 2.606.542 | 6.473.952 | 23.254.873 | 3.484.241 | 121.916.736 |
| Nợ phải trả |  |  |  |  |  |  |  |  |  |
| Tiền gửi và vay từ NHNN và các TCTD khác | - | - | 10.036.450 | - | - | - | - | - | 10.036.450 |
| Tiền gửi của khách hàng | - | - | 18.500.403 | 12.568.924 | 16.139.921 | 9.728.223 | 39.246.798 | 321 | 96.184.590 |
| Các công cụ tài chính phải sinh và các khoản nợ tài chính khác | - | - | 26.844 | 78.732 | (15.971) | (3.292) | - | - | 86.313 |
| Vốn tài trợ, ủy thác đầu tư, cho vay TCTD chịu rủi ro | - | - | - | - | - | - | - | 11.150 | 11.150 |
| Phát hành giấy tờ có giá | - | - | - | - | - | 267.420 | 2.486.867 | 1.550.356 | 4.304.643 |
| Các khoản nợ khác | - | 660.417 | 668.457 | 193.050 | 94.055 | 50.657 | 167.725 | 12.067 | 1.846.428 |
| Tổng Nợ phải trả | - | 660.417 | 29.232.154 | 12.840.706 | 16.218.005 | 10.043.008 | 41.901.390 | 1.573.894 | 112.469.574 |
| Mức chênh lệch nhạy cảm với lãi suất nội bảng | 10.640.109 | 7.213.668 | 2.150.446 | 23.359.628 | (13.611.463) | (3.569.056) | (18.646.517) | 1.910.347 | 9.447.162 |
| Các cam kết ngoại bảng có tác động tới mức độ nhạy cảm với lãi suất của các tài sản và công nợ (ròng) | - | 14.755.617 | - | - | - | - | - | - | 14.755.617 |
| Mức chênh lệch nhạy cảm với lãi suất nội, ngoại bảng | 10.640.109 | 21.969.285 | 2.150.446 | 23.359.628 | (13.611.463) | (3.569.056) | (18.646.517) | 1.910.347 | 24.202.779 |

---

### Câu 766 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Sự chênh lệch số dư phải thu khách hàng từ các bên liên quan cuối năm 2017 giữa Tổng Công ty cổ phần Vận tải Dầu khí và Tổng Công ty Lọc hóa dầu Việt Nam là bao nhiêu tỷ đồng ?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `BSR, PVT` | Năm: `['2017']` | Scope: `unknown`
4. **Primary candidate**: `PVT_financial_statements_2018_separate`
5. **Alternative candidates**: `PVT_financial_statements_2017_consolidated, BSR_financial_statements_2018_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - BSR_financial_statements_2017_consolidated
  - PVT_financial_statements_2017_consolidated
candidate_documents_found:
  - PVT_financial_statements_2018_separate
  - PVT_financial_statements_2017_consolidated

required_evidence_slots:
  - phai_thu_khach_hang_lien_quan_bsr_2017
  - phai_thu_khach_hang_lien_quan_pvt_2017
covered_evidence_slots:
  - phai_thu_khach_hang_lien_quan_pvt_2017
missing_evidence_slots:
  - phai_thu_khach_hang_lien_quan_bsr_2017

calculation_formula: abs(phai_thu_bsr_2017 - phai_thu_pvt_2017)
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần đủ bảng phải thu bên liên quan cho cả BSR và PVT cuối 2017

#### Candidate Report: `PVT_financial_statements_2018_separate` (Table ID: `PVT_financial_statements_2018_separate|table_9`)
- **7. Tiêu đề bảng và đơn vị**: `6. PHÀI THU NGĂN HẠN CỦA KHÁCH HÀNG` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `b. Phải thu khách hàng các bên liên quan(Thuyết minh số 34)`
- **10. Giá trị AI chọn**: **`357.295.836.772`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\PVT\2018\PVT_financial_statements_2018_separate\PVT_financial_statements_2018_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `PVT_financial_statements_2018_separate|table_9` | Trang: `15` | Vị trí trong TXT: `Dòng 900-900`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Số cuối nămVND | Số đầu nămVND |
| a. Phải thu ngắn hạn của khách hàng không phải là bên liên quan | a. Phải thu ngắn hạn của khách hàng không phải là bên liên quan | a. Phải thu ngắn hạn của khách hàng không phải là bên liên quan |
| Premier Oil Vietnam Offshore B.V | 68.481.099.726 | 48.290.061.926 |
| Các khoản phải thu khách hàng khác | 63.878.596.650 | 40.573.004.158 |
| b. Phải thu khách hàng các bên liên quan(Thuyết minh số 34) | 474.729.891.601 | 357.295.836.772 |
|  | 607.089.587.977 | 446.158.902.856 |

#### Candidate Report: `PVT_financial_statements_2017_consolidated` (Table ID: `PVT_financial_statements_2017_consolidated|table_13`)
- **7. Tiêu đề bảng và đơn vị**: `6. PHÀI THU NGĂN HẠN CỦA KHÁCH HÀNG` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `b. Phải thu khách hàng các bên liên quan(Thuyết minh số 34)`
- **10. Giá trị AI chọn**: **`357.295.836.772`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\PVT\2017\PVT_financial_statements_2017_consolidated\PVT_financial_statements_2017_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `PVT_financial_statements_2017_consolidated|table_13` | Trang: `19` | Vị trí trong TXT: `Dòng 716-716`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Số cuối nămVND | Số đầu nămVND |
| a) Phải thu khách hàng là bên thứ ba | a) Phải thu khách hàng là bên thứ ba | a) Phải thu khách hàng là bên thứ ba |
| Công ty TNHH Sellan Gas | 9.276.705.184 | 88.266.053.114 |
| Công ty TNHH Dầu khí Thanh Hóa | 94.153.406.560 | - |
| Premier Oil Vietnam Offshore B.V | 48.290.061.926 | 47.402.573.908 |
| Các đối tượng khác | 148.954.056.348 | 190.264.557.996 |
| b) Phải thu khách hàng là các bên liên quan (Thuyết minh số 37) | 416.469.830.532 | 320.654.452.921 |
|  | 717.144.060.550 | 646.587.637.939 |

---

### Câu 784 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Chênh lệch cam kết thuê hoạt động ngắn hạn trên báo cáo tài chính công ty mẹ của Tập đoàn Dệt May Việt Nam và Tập đoàn Kỹ nghệ gỗ Trường Thành tại ngày 31/12/2023 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `difference`
3. **Các ticker, năm và scope cần tìm**: Ticker: `TTF, VGT` | Năm: `['2023']` | Scope: `separate`
4. **Primary candidate**: `TTF_financial_statements_2024_separate`
5. **Alternative candidates**: `VGT_financial_statements_2023_separate, VGT_financial_statements_2024_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: separate
candidate_documents_requested:
  - TTF_financial_statements_2023_separate
  - VGT_financial_statements_2023_separate
candidate_documents_found:
  - TTF_financial_statements_2024_separate
  - VGT_financial_statements_2023_separate

required_evidence_slots:
  - cam_ket_thue_ttf_2023_separate
  - cam_ket_thue_vgt_2023_separate
covered_evidence_slots:
  - cam_ket_thue_vgt_2023_separate
missing_evidence_slots:
  - cam_ket_thue_ttf_2023_separate

calculation_formula: abs(cam_ket_thue_vgt_2023 - cam_ket_thue_ttf_2023)
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần đủ bảng cam kết thuê hoạt động cho cả VGT và TTF trên báo cáo riêng 2023

#### Candidate Report: `TTF_financial_statements_2024_separate` (Table ID: `TTF_financial_statements_2024_separate|table_48`)
- **7. Tiêu đề bảng và đơn vị**: `Công ty được phép chuyển các khoản lỗ tính thuế sang năm sau để bù trừ với lợi nhuận thu được trong vòng 5 năm liên tục kể từ sau năm phát sinh khoản lỗ đó. Tại ngày kết thúc ký kế toán, Công ty có khoản lỗ thuế lũy kế với tổng giá trị là 91.724.469.991 VND (ngày 31 tháng 12 năm 2023: 47.946.015.361 VND) có thể sử dụng để bù trừ với lợi nhuận phát sinh trong tương lai. Chỉ tiết như sau:` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `Các chênh lệch tạm thời Lỗ tính thuế`
- **10. Giá trị AI chọn**: **`2.490.279.485`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\TTF\2024\TTF_financial_statements_2024_separate\TTF_financial_statements_2024_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `TTF_financial_statements_2024_separate|table_48` | Trang: `41` | Vị trí trong TXT: `Dòng 1169-1169`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
| Năm phát sinh | Có thể chuyển lỗ đến năm | Lỗ tính thuế | Đã chuyển lỗ đến ngày 31/12/2024 | Không được chuyển lỗ | VNDChưa chuyển lỗ tại ngày 31/12/2024 |
| 2021 (*) | 2026 | 47.946.015.361 | - | - | 47.946.015.361 |
| 2024 | 2029 | 43.778.454.630 | - | - | 43.778.454.630 |
| TỔNG CỘNG | TỔNG CỘNG | 91.724.469.991 | - | - | 91.724.469.991 |

#### Candidate Report: `VGT_financial_statements_2023_separate` (Table ID: `VGT_financial_statements_2023_separate|table_55`)
- **7. Tiêu đề bảng và đơn vị**: `Tài sản thuế thu nhập hoãn lại chưa được ghi nhận đối với các khoản mục sau:` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Các chênh lệch tạm thời Lỗ tính thuế`
- **10. Giá trị AI chọn**: **`2.490.279.485`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VGT\2023\VGT_financial_statements_2023_separate\VGT_financial_statements_2023_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VGT_financial_statements_2023_separate|table_55` | Trang: `54` | Vị trí trong TXT: `Dòng 1594-1594`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | 31/12/2023 | 31/12/2023 | 1/1/2023 | 1/1/2023 |
|  | Chênh lệch tạm thời VND | Giá trị thuế VND | Chênh lệch tạm thời VND | Giá trị thuế VND |
| Các chênh lệch tạm thời Lỗ tính thuế | 2.490.279.485 | 498.055.897 | (4.390.776.425) | (878.155.285) |
| Các chênh lệch tạm thời Lỗ tính thuế | 384.174.518.005 | 76.834.903.601 | 145.571.572.694 | 29.114.314.539 |
| Các chênh lệch tạm thời Lỗ tính thuế | 386.664.797.490 | 77.332.959.498 | 141.180.796.269 | 28.236.159.254 |

---

### Câu 857 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Số dư cuối năm Quỹ khen thưởng và phúc lợi cao nhất của EIB trong giai đoạn từ năm 2016 đến năm 2018 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `maximum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `EIB` | Năm: `['2016', '2018']` | Scope: `unknown`
4. **Primary candidate**: `EIB_financial_statements_2019_consolidated`
5. **Alternative candidates**: `EIB_financial_statements_2019_separate, EIB_financial_statements_2018_consolidated`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - EIB_financial_statements_2016_consolidated
  - EIB_financial_statements_2017_consolidated
  - EIB_financial_statements_2018_consolidated
candidate_documents_found:
  - EIB_financial_statements_2019_consolidated
  - EIB_financial_statements_2019_separate

required_evidence_slots:
  - quy_khen_thuong_2016
  - quy_khen_thuong_2017
  - quy_khen_thuong_2018
covered_evidence_slots:
  - quy_khen_thuong_2018
missing_evidence_slots:
  - quy_khen_thuong_2016
  - quy_khen_thuong_2017

calculation_formula: max(quy_khen_thuong_2016, quy_khen_thuong_2017, quy_khen_thuong_2018)
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần số dư quỹ khen thưởng phúc lợi đủ cả 3 năm 2016, 2017, 2018

#### Candidate Report: `EIB_financial_statements_2019_consolidated` (Table ID: `EIB_financial_statements_2019_consolidated|table_53`)
- **7. Tiêu đề bảng và đơn vị**: `18. Các khoản nợ khác` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Quỹ khen thưởng và phúc lợi (i)`
- **10. Giá trị AI chọn**: **`40.580`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\EIB\2019\EIB_financial_statements_2019_consolidated\EIB_financial_statements_2019_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `EIB_financial_statements_2019_consolidated|table_53` | Trang: `57` | Vị trí trong TXT: `Dòng 2069-2069`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2019Triệu VND | 31/12/2018Triệu VND |
| Các khoản lãi, phí phải trả | 3.039.261 | 2.190.807 |
| Các khoản phải trả nội bộ |  |  |
| ▪ Các khoản phải trả nhân viên | 44.285 | 7.071 |
| ▪ Các khoản phải trả nội bộ khác | 662 | 1.246 |
| Các khoản phải trả bên ngoài |  |  |
| ▪ Các khoản phải trả liên quan đến dịch vụ thanh toán thẻ | 262.830 | 217.448 |
| ▪ Các khoản phải trả liên quan đến nghiệp vụ L/C | 176.633 | 125.460 |
| ▪ Chuyển tiền phải trả | 128.275 | 20.508 |
| ▪ Các khoản thuế phải nộp Nhà nước (Thuyết minh 19) | 32.463 | 28.639 |
| ▪ Phải trả liên quan đến hệ thống ngân hàng lỗi | 31.992 | 86.136 |
| ▪ Các khoản phải trả NHNNVN liên quan đến cho vay hỗ trợ lãi suất | 29.826 | 29.826 |
| ▪ Cổ tức phải trả | 2.455 | 2.455 |
| ▪ Phải trả khác | 48.549 | 116.045 |
| Quỹ khen thưởng và phúc lợi (i) | 28.648 | 40.580 |
|  | 786.618 | 675.414 |
| Dự phòng rủi ro khác |  |  |
| ▪ Lãi phải trả cho một khách hàng | - | 88.790 |
|  | 3.825.879 | 2.955.011 |
| Biến động của quỹ khen thưởng và phúc lợi trong năm như sau: | Biến động của quỹ khen thưởng và phúc lợi trong năm như sau: | Biến động của quỹ khen thưởng và phúc lợi trong năm như sau: |
|  | 2019Triệu VND | 2018Triệu VND |
| Số dư đầu năm | 40.580 | 27.437 |
| Trích lập từ lợi nhuận sau thuế | - | 57.000 |
| Sử dụng trong năm | (11.932) | (19.494) |
| Biến động khác | - | (24.363) |
| Số dư cuối năm | 28.648 | 40.580 |

#### Candidate Report: `EIB_financial_statements_2019_separate` (Table ID: `EIB_financial_statements_2019_separate|table_50`)
- **7. Tiêu đề bảng và đơn vị**: `18. Các khoản nợ khác` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Quỹ khen thưởng và phúc lợi (i)`
- **10. Giá trị AI chọn**: **`40.580`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\EIB\2019\EIB_financial_statements_2019_separate\EIB_financial_statements_2019_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `EIB_financial_statements_2019_separate|table_50` | Trang: `56` | Vị trí trong TXT: `Dòng 1928-1928`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 31/12/2019Triệu VND | 31/12/2018Triệu VND |
| Các khoản lãi, phí phải trả | 3.039.968 | 2.193.510 |
| Các khoản phải trả nội bộ |  |  |
| ▪ Các khoản phải trả nhân viên | 44.285 | 7.071 |
| ▪ Các khoản phải trả nội bộ khác | 662 | 1.246 |
| Các khoản phải trả bên ngoài |  |  |
| ▪ Các khoản phải trả liên quan đến dịch vụ thanh toán thẻ | 262.830 | 217.448 |
| ▪ Các khoản phải trả liên quan đến nghiệp vụ L/C | 176.633 | 125.460 |
| ▪ Chuyển tiền phải trả | 128.275 | 20.508 |
| ▪ Phải trả công ty con (i) | 116.612 | 210.839 |
| ▪ Các khoản thuế phải nộp Nhà nước (Thuyết minh 19) | 32.175 | 26.419 |
| ▪ Phải trả liên quan đến hệ thống ngân hàng lõi | 31.992 | 86.136 |
| ▪ Các khoản phải trả NHNNVN liên quan đến cho vay hỗ trợ lãi suất | 29.826 | 29.826 |
| ▪ Cổ tức phải trả | 2.455 | 2.455 |
| ▪ Phải trả khác | 45.229 | 112.320 |
| Quỹ khen thưởng và phúc lợi (ii) | 28.078 | 39.791 |
|  | 899.052 | 879.519 |
| Dự phòng rủi ro khác |  |  |
| ▪ Lãi phải trả cho một khách hàng | - | 88.790 |
|  | 3.939.020 | 3.161.819 |

---

### Câu 920 — 🔴 EVIDENCE_INSUFFICIENT (Phức tạp - Mở rộng section)

1. **Câu hỏi đầy đủ**: Tổng giá trị đầu tư vào công ty liên kết của Tổng Công ty Lâm nghiệp Việt Nam - CTCP (VIF), Tập đoàn Công nghiệp Cao su Việt Nam - CTCP (GVR) và Tổng công ty Phân bón và Hóa chất Dầu khí - CTCP (DPM) vào cuối năm 2025 là bao nhiêu tỷ đồng?
2. **Operation dự đoán**: `sum`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DPM, GVR, VIF` | Năm: `['2025']` | Scope: `unknown`
4. **Primary candidate**: `VIF_financial_statements_2025_consolidated`
5. **Alternative candidates**: `VIF_financial_statements_2025_separate, GVR_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_INSUFFICIENT
scope_resolution: unknown
candidate_documents_requested:
  - VIF
  - GVR
  - DPM
candidate_documents_found:
  - VIF_financial_statements_2025_consolidated
  - VIF_financial_statements_2025_separate

required_evidence_slots:
  - dau_tu_cong_ty_lien_ket_2025_VIF
  - dau_tu_cong_ty_lien_ket_2025_GVR
  - dau_tu_cong_ty_lien_ket_2025_DPM
covered_evidence_slots:
  - dau_tu_cong_ty_lien_ket_2025_VIF
missing_evidence_slots:
  - dau_tu_cong_ty_lien_ket_2025_GVR
  - dau_tu_cong_ty_lien_ket_2025_DPM

calculation_formula: (dau_tu_VIF + dau_tu_GVR + dau_tu_DPM) / 1e9
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: tỷ đồng
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần số đầu tư vào công ty liên kết cuối 2025 của đủ cả VIF, GVR, DPM

#### Candidate Report: `VIF_financial_statements_2025_consolidated` (Table ID: `VIF_financial_statements_2025_consolidated|table_28`)
- **7. Tiêu đề bảng và đơn vị**: `Chi tiết giá trị khoản đầu tư vào công ty liên doanh, liên kết này bao gồm:` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7`
- **9. Dòng AI chọn**: `Số cuối năm`
- **10. Giá trị AI chọn**: **`553.445.966.124`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VIF\2025\VIF_financial_statements_2025_consolidated\VIF_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VIF_financial_statements_2025_consolidated|table_28` | Trang: `39` | Vị trí trong TXT: `Dòng 1272-1272`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | Công ty Cổ phần19/5 Đoàn Hùng | Công ty Cổ phầnCờ Đồ | Công ty Cổ phầnGỗ lạng Buôn MaThuột | Công ty Cổ phầnKon Hà Nùng | Công ty Cổ phầnLâm đặc sản Mâytre xuất khẩu | Công ty Cổ phầnLâm nghiệp 19 | Đơn vị tính: VNDCông ty Cổ phầnCơ khí Lâmnghiệp Sài Gòn |
| Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: | Giá trị đầu tư: |
| Số đầu năm | 2.139.792.559 | 11.525.782.967 | 2.570.995.921 | 1.945.917.957 | 1.115.926.139 | 8.054.284.341 | 3.169.651.235 |
| Biến động trong năm | - | - | - | - | - | - | - |
| Số cuối năm | 2.139.792.559 | 11.525.782.967 | 2.570.995.921 | 1.945.917.957 | 1.115.926.139 | 8.054.284.341 | 3.169.651.235 |
| Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: |
| Số đầu năm | 446.637.131 | 2.103.067.057 | 215.196.821 | 783.692.629 | 150.613.610 | 3.855.647.244 | (1.778.819.153) |
| Biến động trong năm | (170.203.027) | (244.331.816) | (53.458.630) | 31.734.619 | (47.245.209) | 2.812.074.879 | (211.924.805) |
| Số cuối năm | 276.434.104 | 1.858.735.241 | 161.738.191 | 815.427.248 | 103.368.401 | 6.667.722.123 | (1.990.743.958) |
| Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: | Giá trị còn lại: |
| Số đầu năm | 2.586.429.690 | 13.628.850.024 | 2.786.192.742 | 2.729.610.586 | 1.266.539.749 | 11.909.931.585 | 1.390.832.082 |
| Số cuối năm | 2.416.226.663 | 13.384.518.208 | 2.732.734.112 | 2.761.345.205 | 1.219.294.540 | 14.722.006.464 | 1.178.907.277 |

#### Candidate Report: `VIF_financial_statements_2025_consolidated` (Table ID: `VIF_financial_statements_2025_consolidated|table_29`)
- **7. Tiêu đề bảng và đơn vị**: `Chi tiết giá trị khoản đầu tư vào công ty liên doanh, liên kết này bao gồm (tiếp theo):` | Đơn vị: `tỷ đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8`
- **9. Dòng AI chọn**: `Số cuối năm`
- **10. Giá trị AI chọn**: **`553.445.966.124`** (Đơn vị: `tỷ đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VIF\2025\VIF_financial_statements_2025_consolidated\VIF_financial_statements_2025_consolidated_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VIF_financial_statements_2025_consolidated|table_29` | Trang: `40` | Vị trí trong TXT: `Dòng 1291-1291`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 | column_6 | column_7 | column_8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Công ty Cổ phần Sản xuất và Xuất nhập khẩu Lâm sản Naforimex Hà Nội | Công ty Cổ phần Thương mại Lâm sản Hà Nội | Công ty Cổ phần Xuất nhập khẩu Lâm nông sản Sài Gòn | Công ty Cổ phần Xây lắp Đầu tư Phát triển Nông làm nghiệp Việt Nam | Công ty Cổ phần Giống Lâm nghiệp Trung ương | Công ty Liên doanh Nuôi và Phát triển Khỉ Việt Nam | Công ty TNHH Sản xuất Nguyên liệu Giấy Việt Nhật | Công ty TNHH Nguyên liệu Giấy Quy Nhơn |
| Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: | Giả trị đầu tư: |
| Số đầu năm | 1.436.982.760 | 5.400.000.000 | 3.063.845.562 | 442.110.305 | 125.915.764 | 16.923.039.244 | 22.525.816.641 | 5.787.821.081 |
| Biến động trong năm | - | - | - | - | (125.915.764) | (3.085.210) | - | - |
| Số cuối năm | 1.436.982.760 | 5.400.000.000 | 3.063.845.562 | 442.110.305 | - | 16.919.954.034 | 22.525.816.641 | 5.787.821.081 |
| Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: | Phần lũy kế lợi nhuận/(lỗ) sau khi mua công ty liên kết: |
| Số đầu năm | 780.573.149 | (5.400.000.000) | 1.254.063.343 | 1.505.349.847 | (125.915.764) | 4.104.633.752 | 33.465.618.276 | 2.692.333.607 |
| Biến động trong năm | 99.405.898 | - | 285.776.588 | 63.611.382 | 125.915.764 | 771.367.516 | 9.490.668.234 | (422.718.134) |
| Số cuối năm | 879.979.047 | (5.400.000.000) | 1.539.839.931 | 1.568.961.229 | - | 4.876.001.268 | 42.956.286.510 | 2.269.615.473 |
| Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: | Giả trị còn lại: |
| Số đầu năm | 2.217.555.909 | - | 4.317.908.905 | 1.947.460.152 | - | 21.027.672.996 | 55.991.434.917 | 8.480.154.688 |
| Số cuối năm | 2.316.961.807 | - | 4.603.685.493 | 2.011.071.534 | - | 21.795.955.302 | 65.482.103.151 | 8.057.436.554 |

---

### Câu 931 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Giá trị trung bình của tỷ lệ hao mòn, khấu hao lũy kế trên nguyên giá tài sản cố định của GEE, GEX, VGC, SAM và PC1 ở công ty mẹ vào năm 2025 là bao nhiêu phần trăm?
2. **Operation dự đoán**: `average`
3. **Các ticker, năm và scope cần tìm**: Ticker: `GEE, GEX, PC1, SAM, VGC` | Năm: `['2025']` | Scope: `separate`
4. **Primary candidate**: `VGC_financial_statements_2025_separate`
5. **Alternative candidates**: `GEX_financial_statements_2025_separate, PC1_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:[]
candidate_documents_found:[]

required_evidence_slots:
  - general_evidence_slot
covered_evidence_slots:[]
missing_evidence_slots:
  - general_evidence_slot

calculation_formula: N/A
calculation_inputs:{}

source_raw_value: N/A
source_unit: N/A
target_unit: N/A
normalized_answer: None
```

#### Candidate Report: `VGC_financial_statements_2025_separate` (Table ID: `VGC_financial_statements_2025_separate|table_5`)
- **7. Tiêu đề bảng và đơn vị**: `Đơn vị: VND` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `- Giá trị hao mòn lũy kế`
- **10. Giá trị AI chọn**: **`(2.692.553.107.516)`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\VGC\2025\VGC_financial_statements_2025_separate\VGC_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `VGC_financial_statements_2025_separate|table_5` | Trang: `10` | Vị trí trong TXT: `Dòng 320-320`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | TÀI SẢN | Mã số | Thuyết minh | Số cuối năm | Số đầu năm |
| B. | TÀI SẢN DÀI HẠN | 200 |  | 13.381.151.366.620 | 11.792.826.015.616 |
| I. | Các khoản phải thu dài hạn | 210 |  | 886.739.044.725 | 210.241.549.600 |
| 1. | Phải thu dài hạn khác | 216 | 9 | 886.739.044.725 | 210.241.549.600 |
| II. | Tài sản cố định | 220 |  | 1.443.447.002.390 | 1.776.602.831.659 |
| 1. | Tài sản cố định hữu hình | 221 | 12 | 1.310.871.091.930 | 1.627.349.890.257 |
| 1. | - Nguyên giá | 222 |  | 4.003.424.199.446 | 4.449.668.323.757 |
| 1. | - Giá trị hao mòn lũy kế | 223 |  | (2.692.553.107.516) | (2.822.318.433.500) |
| 2. | Tài sản cố định thuê tài chính | 224 | 13 | 1.524.249.182 | 14.778.224.712 |
| 2. | - Nguyên giá | 225 |  | 1.524.249.182 | 20.304.430.394 |
| 2. | - Giá trị hao mòn lũy kế | 226 |  | - | (5.526.205.682) |
| 3. | Tài sản cố định vô hình | 227 | 14 | 131.051.661.278 | 134.474.716.690 |
| 3. | - Nguyên giá | 228 |  | 177.058.165.646 | 177.058.165.646 |
| 3. | - Giá trị hao mòn lũy kế | 229 |  | (46.006.504.368) | (42.583.448.956) |
| III. | Bắt động sản đầu tư | 230 | 15 | 2.161.363.829.168 | 1.901.555.076.954 |
| III. | - Nguyên giá | 231 |  | 12.640.612.465.223 | 11.596.050.252.142 |
| III. | - Giá trị hao mòn lũy kế | 232 |  | (10.479.248.636.055) | (9.694.495.175.188) |
| IV. | Tài sản dở dang dài hạn | 240 |  | 3.551.980.411.777 | 4.480.750.229.069 |
| 1. | Chi phí xây dựng cơ bản dở dang | 242 | 16 | 3.551.980.411.777 | 4.480.750.229.069 |
| V. | Đầu tư tài chính dài hạn | 250 | 6 | 5.185.827.585.849 | 3.305.894.747.155 |
| 1. | Đầu tư vào công ty con | 251 |  | 5.981.725.173.629 | 3.339.869.665.817 |
| 2. | Đầu tư vào công ty liên doanh, liên kết | 252 |  | 164.495.540.056 | 445.079.247.897 |
| 3. | Đầu tư góp vốn vào đơn vị khác | 253 |  | 8.242.682.344 | 8.242.682.344 |
| 4. | Dự phòng đầu tư tài chính dài hạn | 254 |  | (968.718.110.180) | (487.379.148.903) |
| 5. | Đầu tư nằm giữ đến ngày đáo hạn | 255 |  | 82.300.000 | 82.300.000 |
| VI. | Tài sản dài hạn khác | 260 |  | 151.793.492.711 | 117.781.581.179 |
| 1. | Chi phí trả trước dài hạn | 261 | 17 | 142.884.012.900 | 109.181.701.668 |
| 2. | Tài sản thuế thu nhập hoãn lại | 262 | 18 | 8.909.479.811 | 8.599.879.511 |
|  | TỔNG CỘNG TÀI SẢN (270=100+200) | 270 |  | 16.577.031.039.828 | 16.746.390.657.755 |

#### Candidate Report: `GEX_financial_statements_2025_separate` (Table ID: `GEX_financial_statements_2025_separate|table_2`)
- **7. Tiêu đề bảng và đơn vị**: `Tại ngày 31 tháng 12 năm 2025` | Đơn vị: `%`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4 | column_5`
- **9. Dòng AI chọn**: `- Giá trị hao mòn lũy kế`
- **10. Giá trị AI chọn**: **`(2.692.553.107.516)`** (Đơn vị: `%`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\GEX\2025\GEX_financial_statements_2025_separate\GEX_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `GEX_financial_statements_2025_separate|table_2` | Trang: `13` | Vị trí trong TXT: `Dòng 489-489`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 | column_5 |
| --- | --- | --- | --- | --- | --- |
|  | TÀI SẢN | Mã số Thuyết minh | Mã số Thuyết minh | Số cuối năm | Đơn vị: VND |
|  | TÀI SẢN | Mã số Thuyết minh | Mã số Thuyết minh | Số cuối năm | Số đầu năm |
| B. | TÀI SẢN DÀI HẠN | 200 |  | 12.554.753.660.870 | 12.698.224.133.419 |
| I. | Các khoản phải thu dài hạn | 210 |  | 210.181.824.092 | 1.059.882.550.247 |
| 1. | Phải thu về cho vay dài hạn | 215 | 9 | 195.125.000.000 | 1.045.072.486.247 |
| 2. | Phải thu dài hạn khác | 216 | 10 | 15.056.824.092 | 14.810.064.000 |
| II. | Tài sản cố định | 220 |  | 63.504.836.219 | 55.872.834.664 |
| 1. | Tài sản cố định hữu hình | 221 | 14 | 57.678.297.701 | 55.037.435.021 |
|  | - Nguyên giá | 222 |  | 97.983.124.514 | 92.710.632.399 |
|  | - Giá trị hao mòn lũy kế | 223 |  | (40.304.826.813) | (37.673.197.378) |
| 2. | Tài sản cố định vô hình | 227 |  | 5.826.538.518 | 835.399.643 |
|  | - Nguyên giá | 228 |  | 6.936.563.538 | 1.428.323.538 |
|  | - Giá trị hao mòn lũy kế | 229 |  | (1.110.025.020) | (592.923.895) |
| III. | Bất động sản đầu tư | 230 | 15 | 751.561.274.329 | 233.019.663.021 |
|  | - Nguyên giá | 231 |  | 914.432.758.160 | 367.937.084.987 |
|  | - Giá trị hao mòn lũy kế | 232 |  | (162.871.483.831) | (134.917.421.966) |
| IV. | Tài sản dở dang dài hạn | 240 |  | 2.602.240.319.761 | 1.393.925.737.633 |
| 1. | Chi phí xây dựng cơ bản dở dang | 242 | 16 | 2.602.240.319.761 | 1.393.925.737.633 |
| V. | Đầu tư tài chính dài hạn | 250 | 17 | 8.897.300.508.635 | 9.915.680.781.973 |
| 1. | Đầu tư vào công ty con | 251 |  | 8.974.685.884.561 | 9.251.837.076.877 |
| 2. | Đầu tư vào công ty liên doanh, liên kết | 252 |  | - | 663.843.705.096 |
| 3. | Dự phòng đầu tư tài chính dài hạn | 254 |  | (77.385.375.926) | - |
| VI. | Tài sản dài hạn khác | 260 |  | 29.964.897.834 | 39.842.565.881 |
| 1. | Chi phí trả trước dài hạn | 261 | 13 | 29.964.897.834 | 39.842.565.881 |
|  | TỔNG CỘNG TÀI SẢN (270=100+200) | 270 |  | 22.568.182.667.255 | 19.260.928.520.817 |

---

### Câu 962 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Xin tính tỷ số nợ phải trả trên vốn chủ sở hữu trung bình của Công ty CTCP Thủy điện Đa Nhim - Hàm Thuận - Đa Mi (DNH) - công ty mẹ trong các năm 2016, 2017, 2018, 2021 và 2022.
2. **Operation dự đoán**: `average`
3. **Các ticker, năm và scope cần tìm**: Ticker: `DNH` | Năm: `['2016', '2017', '2018', '2021', '2022']` | Scope: `separate`
4. **Primary candidate**: `DNH_financial_statements_2022_separate`
5. **Alternative candidates**: `DNH_financial_statements_2016_separate, DNH_financial_statements_2017_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:
  - MULTIPLE_YEARS
candidate_documents_found:[]

required_evidence_slots:
  - no_phai_tra_vs_vcsh_2016_2017_2018_2021_2022
covered_evidence_slots:[]
missing_evidence_slots:
  - no_phai_tra_vs_vcsh_2016_2017_2018_2021_2022

calculation_formula: MULTI_YEAR_RATIO_COMPARISON
calculation_inputs:{}

source_raw_value: N/A
source_unit: đồng
target_unit: %
normalized_answer: None
```

> 💡 **Ghi chú kiểm duyệt**: Cần nợ phải trả và vốn chủ sở hữu đủ các năm 2016, 2017, 2018, 2021, 2022

#### Candidate Report: `DNH_financial_statements_2022_separate` (Table ID: `DNH_financial_statements_2022_separate|table_2`)
- **7. Tiêu đề bảng và đơn vị**: `ngày 22 tháng 12 năm 2014 của Bộ Tài chính)` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Vốn chủ sở hữu`
- **10. Giá trị AI chọn**: **`6.382.558.876.724`** (Đơn vị: `đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DNH\2022\DNH_financial_statements_2022_separate\DNH_financial_statements_2022_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DNH_financial_statements_2022_separate|table_2` | Trang: `8` | Vị trí trong TXT: `Dòng 273-273`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | Mã số | Thuyết minh | 31/12/2022 VND | 1/1/2022 VND |
| NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN |
| NỘ PHẢI TRẢ (300 = 310 + 330) | 300 |  | 1.874.024.056.226 | 2.173.243.309.692 |
| Nợ ngắn hạn | 310 |  | 517.904.040.758 | 510.510.291.679 |
| Phải trả người bán ngắn hạn | 311 | 14 | 105.469.704.645 | 65.037.499.850 |
| Người mua trả tiền trước ngắn hạn | 312 |  | 570.636.582 | 1.615.744.587 |
| Thuế và các khoản phải nộp Nhà nước | 313 | 15 | 163.463.300.049 | 261.108.863.223 |
| Phải trả người lao động | 314 |  | 31.246.373.763 | 29.577.834.000 |
| Chi phí phải trả ngắn hạn | 315 | 16 | 13.884.701.955 | 21.706.347.565 |
| Phải trả ngắn hạn khác | 319 |  | 868.056.425 | 991.031.000 |
| Vay ngắn hạn | 320 | 17(a) | 186.994.533.006 | 121.139.288.694 |
| Quỹ khen thưởng, phúc lợi | 322 | 18 | 15.406.734.333 | 9.333.682.760 |
| Nợ dài hạn | 330 |  | 1.356.120.015.468 | 1.662.733.018.013 |
| Vay dài hạn | 338 | 17(b) | 1.356.120.015.468 | 1.662.733.018.013 |
| VỐN CHỦ SỞ HỮU (400 = 410) | 400 |  | 6.382.558.876.724 | 6.415.089.923.086 |
| Vốn chủ sở hữu | 410 | 19 | 6.382.558.876.724 | 6.415.089.923.086 |
| Vốn cổ phần | 411 | 20 | 4.224.000.000.000 | 4.224.000.000.000 |
| Vốn khác của chủ sở hữu | 414 |  | 462.732.633.103 | 455.508.823.103 |
| Quỹ đầu tư phát triển | 418 |  | 56.207.034.168 | 63.430.844.168 |
| Lợi nhuận sau thuế chưa phân phối | 421 |  | 1.639.619.209.453 | 1.672.150.255.815 |
| - Lợi nhuận sau thuế chưa phân phối lây kế đến cuối năm trước | 421a |  | 159.499.212.815 | 338.158.684.090 |
| - Lợi nhuận sau thuế chưa phân phối năm nay | 421b |  | 1.480.119.996.638 | 1.333.991.571.725 |
| TỔNG CỘNG NGUỒN VỐN(440 = 300 + 400) | 440 |  | 8.256.582.932.950 | 8.588.333.232.778 |

#### Candidate Report: `DNH_financial_statements_2016_separate` (Table ID: `DNH_financial_statements_2016_separate|table_3`)
- **7. Tiêu đề bảng và đơn vị**: `ngày 22 tháng 12 năm 2014 của Bộ Tài chính)` | Đơn vị: `đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2 | column_3 | column_4`
- **9. Dòng AI chọn**: `Vốn chủ sở hữu`
- **10. Giá trị AI chọn**: **`6.382.558.876.724`** (Đơn vị: `đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\DNH\2016\DNH_financial_statements_2016_separate\DNH_financial_statements_2016_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `DNH_financial_statements_2016_separate|table_3` | Trang: `8` | Vị trí trong TXT: `Dòng 155-155`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 | column_3 | column_4 |
| --- | --- | --- | --- | --- |
|  | Mã số | Thuyết minh | 31/12/2016 VND | 1/1/2016 VND |
| NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN | NGUỒN VỐN |
| NỘ PHẢI TRẢ (300 = 310 + 330) | 300 |  | 2.280.531.555.036 | 2.559.538.268.258 |
| Nợ ngắn hạn | 310 |  | 671.263.762.165 | 830.490.146.551 |
| Phải trả người bán ngắn hạn | 311 | 14 | 18.568.997.082 | 4.505.927.798 |
| Người mua trả tiền trước ngắn hạn | 312 |  | 1.758.448.904 | 281.144.424 |
| Thuế và các khoản khác phải nộp |  |  |  |  |
| Nhà nước | 313 | 15(a) | 122.595.926.914 | 102.840.092.020 |
| Phải trả người lao động | 314 |  | 33.698.586.341 | 28.830.201.061 |
| Chi phí phải trả ngắn hạn | 315 | 16 | 25.527.301.691 | 32.721.476.542 |
| Phải trả ngắn hạn khác | 319 | 17 | 2.954.388.458 | 211.413.605.800 |
| Vay ngắn hạn | 320 | 18(a) | 461.428.186.083 | 441.768.927.926 |
| Quỹ khen thưởng và phúc lợi | 322 |  | 4.731.926.692 | 8.128.770.980 |
| Nợ dài hạn | 330 |  | 1.609.267.792.871 | 1.729.048.121.707 |
| Vay dài hạn | 338 | 18(b) | 1.609.267.792.871 | 1.729.048.121.707 |
| VỐN CHỦ SỞ HỮU (400 = 410) | 400 |  | 5.326.969.042.531 | 5.162.149.610.324 |
| Vốn chủ sở hữu | 410 | 19 | 5.326.969.042.531 | 5.162.149.610.324 |
| Vốn cổ phần | 411 | 20 | 4.224.000.000.000 | 4.224.000.000.000 |
| Vốn khác của chủ sở hữu | 414 |  | 67.787.710.660 | 41.344.567.181 |
| Chênh lệch tỷ giá hối đoái | 417 | 21 | 7.331.138.455 | - |
| Quỹ đầu tư phát triển | 418 |  | 20.480.114.976 | 29.710.795.559 |
| Lợi nhuận sau thuế chưa phân phối | 421 |  | 1.007.370.078.440 | 867.094.247.584 |
| - LNST chưa phân phối lũy kế đến cuối năm trước | 421a |  | 535.454.564.938 | 399.289.618.621 |
| - LNST chưa phân phối năm nay | 421b |  | 471.915.513.502 | 467.804.628.963 |
| TỔNG NGUỒN VỐN(440 = 300 + 400) | 440 |  | 7.607.500.597.567 | 7.721.687.878.582 |

---

### Câu 1006 — 🟡 EVIDENCE_PARTIAL (Thiếu 1-3 slot - Bổ sung có mục tiêu)

1. **Câu hỏi đầy đủ**: Tính giá trị trung bình của chỉ tiêu thu nhập bình quân năm của nhân viên năm 2025 của các công ty mẹ NAB, ABB, ACB và STB ra đơn vị triệu đồng.
2. **Operation dự đoán**: `average`
3. **Các ticker, năm và scope cần tìm**: Ticker: `ABB, ACB, NAB, STB` | Năm: `['2025']` | Scope: `separate`
4. **Primary candidate**: `STB_financial_statements_2025_separate`
5. **Alternative candidates**: `ACB_financial_statements_2025_separate, NAB_financial_statements_2025_separate`

#### 🧩 Evidence Slot Metadata & Calculation Planner
```yaml
evidence_status: EVIDENCE_PARTIAL
scope_resolution: unknown
candidate_documents_requested:[]
candidate_documents_found:[]

required_evidence_slots:
  - general_evidence_slot
covered_evidence_slots:[]
missing_evidence_slots:
  - general_evidence_slot

calculation_formula: N/A
calculation_inputs:{}

source_raw_value: N/A
source_unit: N/A
target_unit: N/A
normalized_answer: None
```

#### Candidate Report: `STB_financial_statements_2025_separate` (Table ID: `STB_financial_statements_2025_separate|table_85`)
- **7. Tiêu đề bảng và đơn vị**: `38. Tình hình thu nhập của cán bộ, công nhân viên` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Thu nhập bình quân hàng tháng/nhân viên`
- **10. Giá trị AI chọn**: **`35,99`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\STB\2025\STB_financial_statements_2025_separate\STB_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `STB_financial_statements_2025_separate|table_85` | Trang: `75` | Vị trí trong TXT: `Dòng 2327-2327`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | 2025Triệu VND | 2024Triệu VND |
| Tổng số cán bộ, công nhân viên bình quân trong nămThu nhập của cán bộ, công nhân viên | 16.058 | 17.212 |
| 1. Tổng quỹ lương và tạm ứng tiền lương | 4.485.121 | 4.572.302 |
| 2. Tiền thường | 2.450.791 | 2.259.237 |
| 3. Tổng thu nhập (\( 3 = 1 + 2 \)) | 6.935.912 | 6.831.539 |
| Tiền lương bình quân hàng tháng/nhân viên | 23,28 | 22,14 |
| Thu nhập bình quân hàng tháng/nhân viên | 35,99 | 33,08 |

#### Candidate Report: `ACB_financial_statements_2025_separate` (Table ID: `ACB_financial_statements_2025_separate|table_86`)
- **7. Tiêu đề bảng và đơn vị**: `34 TÌNH HÌNH THU NHẬP CỦA NHÂN VIÊN` | Đơn vị: `triệu đồng`
- **8. Các cột đầy đủ**: `column_0 | column_1 | column_2`
- **9. Dòng AI chọn**: `Thu nhập bình quân hàng tháng/nhân viên`
- **10. Giá trị AI chọn**: **`35,99`** (Đơn vị: `triệu đồng`)
- **11. Đường dẫn file TXT nguồn**: `data\vifinqa\financial_statements\ACB\2025\ACB_financial_statements_2025_separate\ACB_financial_statements_2025_separate_extracted.txt`
- **12. Page marker hoặc table ID**: Table ID: `ACB_financial_statements_2025_separate|table_86` | Trang: `64` | Vị trí trong TXT: `Dòng 2113-2113`

**6. Toàn bộ bảng gốc của candidate**:

| column_0 | column_1 | column_2 |
| --- | --- | --- |
|  | Năm 2025Triệu VND | Năm 2024Triệu VND |
| Số lượng nhân viên bình quân (người) | 12.549 | 13.010 |
| Thu nhập của nhân viên |  |  |
| Tổng quỹ lượng | 2.109.175 | 2.133.270 |
| Thu nhập khác | 3.575.320 | 3.772.062 |
| Tổng thu nhập | 5.684.495 | 5.905.332 |
| Tiền lương bình quân/người/năm | 168 | 164 |
| Thu nhập bình quân/người/năm | 453 | 454 |

---

