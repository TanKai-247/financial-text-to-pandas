# EVIDENCE REQUEST V4 — HARD VALIDATION CHO 31 CÂU CÒN THIẾU

## Quy tắc bắt buộc

Một evidence chỉ được xuất khi **chính các dòng trong bảng** chứa đúng metric/đối tượng/kỳ.
Không được dùng metadata `dòng metric` để khẳng định một bảng phù hợp nếu các dòng bảng không chứa metric đó.

Tự động REJECT candidate khi có một trong các lỗi:

- Thiếu bất kỳ công ty/năm/operand bắt buộc nào.
- Scope giữa các operand không đồng nhất.
- Bảng chỉ chứa từ khóa gần nghĩa nhưng khác chỉ tiêu.
- Câu hỏi yêu cầu số dư nhưng bảng là biến động/lưu chuyển.
- Câu hỏi yêu cầu tài sản nhưng bảng là nguồn vốn hoặc ngược lại.
- Dòng metric khai báo không xuất hiện nguyên văn hoặc biến thể hợp lệ trong bảng.

Mỗi QID phải có `coverage = found_slots / required_slots`; chỉ xuất `EVIDENCE_COMPLETE` khi coverage = 100%.

## QID 119

**Câu hỏi:** Số dư trái phiếu phát hành đến Công ty Cổ phần Chứng khoán Thành Công của NVL cuối năm 2021 là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `trai_phieu_ctck_thanh_cong_2021`

**Lý do pack hiện tại bị reject:** Không có dòng chứa đúng tên 'Công ty Cổ phần Chứng khoán Thành Công'; bảng chỉ có tổng thanh toán trái phiếu hoặc các tổ chức khác.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 146

**Câu hỏi:** Chi phí trả trước của Công ty CP Tập đoàn Xây dựng Hòa Bình (HBC) đầu năm 2018 là bao nhiêu trăm tỷ đồng?

**Required/missing slots:**
- `chi_phi_tra_truoc_dau_nam_2018`

**Lý do pack hiện tại bị reject:** Bảng vẫn là báo cáo lưu chuyển tiền tệ với dòng 'Tăng chi phí trả trước', không phải số dư Chi phí trả trước đầu năm 2018.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 369

**Câu hỏi:** Trong nhóm HPG, HSG, MSR và NKG, xét các công ty có hệ số thanh toán nhanh năm 2022 thấp hơn trung vị của nhóm. Công ty có mức thay đổi biên lợi nhuận gộp cao nhất từ năm 2022 sang năm 2023 có hệ số khả năng thanh toán lãi vay năm 2023 là bao nhiêu lần?

**Required/missing slots:**
- `he_so_thanh_toan_nhanh_all_4_companies_2022`
- `bien_lng_all_4_companies_2022_2023`
- `lai_vay_2023`

**Lý do pack hiện tại bị reject:** Chỉ có HPG và MSR; thiếu HSG, NKG và thiếu đủ TSNH, HTK, nợ ngắn hạn, DTT, LNG, EBIT/lãi vay theo đúng kỳ.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 385

**Câu hỏi:** Trong các doanh nghiệp ngành Thực phẩm (bao gồm các công ty DBC, MPC, MSN, OGC, QNS) có LNST dương và CFO dương liên tục trong hai năm 2023-2024, tốc độ tăng trưởng doanh thu thuần bình quân năm 2024 là bao nhiêu phần trăm?

**Required/missing slots:**
- `lnst_cfo_dtt_all_5_companies_2023_2024`

**Lý do pack hiện tại bị reject:** Chỉ có MPC và bảng thực tế là danh sách công ty con/tỷ lệ sở hữu, không chứa LNST, CFO và DTT của 5 doanh nghiệp.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 406

**Câu hỏi:** Trong năm 2024, các doanh nghiệp ngành thực phẩm (bao gồm các công ty DBC, MSN, OGC) có lợi nhuận sau thuế dương và hệ số chuyển đổi lợi nhuận (CFO/LNST) lớn hơn 1 đạt tốc độ tăng trưởng tài sản dài hạn bình quân là bao nhiêu phần trăm so với năm 2023?

**Required/missing slots:**
- `lnst_cfo_tsdh_all_3_companies`

**Lý do pack hiện tại bị reject:** Chỉ có OGC; thiếu DBC, MSN và thiếu CFO cùng tài sản dài hạn 2023–2024.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 466

**Câu hỏi:** Năm 2022, trong 10 mã cổ phiếu ASM, DBC, MCH, MML, MPC, MSN, OGC, QNS, VNM và VSF, các doanh nghiệp có tỷ lệ nợ phải trả trên vốn chủ sở hữu thấp hơn trung vị và có lợi nhuận sau thuế dương đóng góp bao nhiêu phần trăm vào tổng lợi nhuận sau thuế dương của toàn bộ nhóm?

**Required/missing slots:**
- `no_phai_tra_vcsh_lnst_all_10_companies_2022`

**Lý do pack hiện tại bị reject:** Chỉ có ASM; bảng thực tế là lưu chuyển tiền tài chính, không chứa nợ phải trả, vốn chủ sở hữu và LNST của 10 mã.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 471

**Câu hỏi:** Năm 2016, trong bốn mã cổ phiếu AAA, DCM, DPM và GVR, tổng doanh thu thuần của các công ty có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10% là bao nhiêu nghìn tỷ đồng?

**Required/missing slots:**
- `lnst_dtt_all_4_companies_2016`

**Lý do pack hiện tại bị reject:** Chỉ có DCM và chỉ thấy LNST; thiếu doanh thu thuần và thiếu AAA, DPM, GVR.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 476

**Câu hỏi:** Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng và chi phí quản lý doanh nghiệp tăng bao nhiêu %?

**Required/missing slots:**
- `dtt_cp_all_3_companies_2021_2022`

**Lý do pack hiện tại bị reject:** Chỉ có BSR và PVT; thiếu PLX. Bảng BSR không bảo đảm đúng cặp kỳ 2021–2022.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 481

**Câu hỏi:** Trong giai đoạn 2022–2024 của CTCP Tập đoàn C.E.O, trong các năm có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10%, doanh thu thuần thấp nhất là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `dtt_2022`
- `lnst_2022`
- `dtt_2024`
- `lnst_2024`

**Lý do pack hiện tại bị reject:** Mới có DTT/LNST 2022–2023; vẫn thiếu DTT và LNST năm 2024.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 490

**Câu hỏi:** Trong nhóm HPG, HSG, MSR và NKG có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần dương trong cả ba năm 2020–2022, tổng doanh thu thuần năm 2022 của các công ty đó là bao nhiêu nghìn tỷ đồng?

**Required/missing slots:**
- `lnst_dtt_all_4_companies_3_years`

**Lý do pack hiện tại bị reject:** Chỉ có dữ liệu NKG 2020–2021; thiếu năm 2022 và thiếu HPG, HSG, MSR.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 508

**Câu hỏi:** Trong năm 2021, trong số công ty mẹ Ngân hàng TMCP Phương Đông, Ngân hàng TMCP Á Châu và Ngân hàng TMCP Sài Gòn Thương Tín, lãi thuần từ hoạt động khác của ngân hàng có chi phí chờ phân bổ cuối năm cao nhất là bao nhiêu triệu đồng?

**Required/missing slots:**
- `chi_phi_cho_phan_bo_OCB_ACB_STB_2021`

**Lý do pack hiện tại bị reject:** Chỉ có ACB; dòng 'Chi phí hoạt động khác' không phải 'Chi phí chờ phân bổ'. Thiếu OCB và STB.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 524

**Câu hỏi:** Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `cho_vay_trong_nuoc_2021_2022`
- `quy_khen_thuong_phuc_loi_2017_2018_2021_2022`

**Lý do pack hiện tại bị reject:** Chỉ có cho vay trong nước 2017–2018; thiếu 2021–2022 và không có Quỹ khen thưởng/phúc lợi cho đủ bốn năm.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 534

**Câu hỏi:** Tổng số phải trả sau 12 tháng của công ty có tỷ lệ quyền biểu quyết tại các đơn vị liên doanh, liên kết đạt từ 50% trở lên trong số CTCP Tập đoàn GELEX (GEX), CTCP Tập đoàn Xây dựng Hòa Bình (HBC) và CTCP Tập Đoàn PC1 (PC1) năm 2024 là bao nhiêu nghìn tỷ đồng?

**Required/missing slots:**
- `ty_le_bieu_quyets_GEX_HBC_PC1_2024`

**Lý do pack hiện tại bị reject:** Chỉ có GEX; không có tỷ lệ quyền biểu quyết của GEX/HBC/PC1 và thiếu số phải trả sau 12 tháng của các công ty đủ điều kiện.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 545

**Câu hỏi:** Năm 2017, trong ba công ty BSR, PLX và PVT có lợi nhuận thuần từ hoạt động kinh doanh dương, công ty có tỷ lệ lưu chuyển tiền thuần từ hoạt động kinh doanh trên lợi nhuận thuần từ hoạt động kinh doanh thấp nhất có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần là bao nhiêu %?

**Required/missing slots:**
- `lntt_cfo_lnst_dtt_all_3_companies_2017`

**Lý do pack hiện tại bị reject:** Chỉ có CFO của PVT/BSR; thiếu PLX và thiếu lợi nhuận thuần HĐKD, LNST, DTT để lọc/tính.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 582

**Câu hỏi:** Tăng trưởng khoản vay ngắn hạn của MCH từ cuối năm 2021 đến cuối năm 2023 là bao nhiêu %?

**Required/missing slots:**
- `vay_ngan_han_2021`
- `vay_ngan_han_2023`

**Lý do pack hiện tại bị reject:** Bảng là vay dài hạn và khoản đến hạn, không phải tổng vay ngắn hạn cuối 2021 và cuối 2023.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 592

**Câu hỏi:** Độ chênh lệch của chỉ tiêu số dư cuối năm dự phòng rủi ro cho vay khách hàng giữa năm 2024 và năm 2022 của Ngân hàng TMCP Đầu tư và Phát triển Việt Nam là bao nhiêu triệu đồng?

**Required/missing slots:**
- `du_phong_cho_vay_khach_hang_2024`

**Lý do pack hiện tại bị reject:** Có số dự phòng năm 2022 và 2023, nhưng vẫn thiếu đúng số cuối năm 2024.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 609

**Câu hỏi:** Tổng tài sản, GTCG nhận thế chấp, cầm cố và chiết khấu, tái chiết khấu của ACB tăng bao nhiêu phần trăm từ cuối năm 2022 đến cuối năm 2025?

**Required/missing slots:**
- `gtcg_the_chap_2022_and_2025_aligned_scope`

**Lý do pack hiện tại bị reject:** Hai đầu kỳ khác scope: 2022 separate và 2025 consolidated; không thể tính tăng trưởng nhất quán.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 616

**Câu hỏi:** Chênh lệch giá trị còn lại Tài sản cố định hữu hình của VJC giữa cuối năm 2018 và cuối năm 2015 là bao nhiêu nghìn tỷ đồng?

**Required/missing slots:**
- `tscd_huu_hinh_2015`

**Lý do pack hiện tại bị reject:** Bảng là TSCĐ vô hình/phần mềm và không có giá trị còn lại TSCĐ hữu hình cuối 2015.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 650

**Câu hỏi:** Tỷ suất tăng trưởng doanh thu hoạt động tài chính của SSI từ năm 2020 đến năm 2023 là bao nhiêu %?

**Required/missing slots:**
- `doanh_thu_tc_2020`

**Lý do pack hiện tại bị reject:** Bảng là phân tích biến động, không có tổng doanh thu hoạt động tài chính năm 2020 và 2023 cùng scope.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 686

**Câu hỏi:** Tỷ suất lợi nhuận trước thuế của VNM năm 2023 là bao nhiêu phần trăm?

**Required/missing slots:**
- `lntt_2023`
- `doanh_thu_thuan_2023`

**Lý do pack hiện tại bị reject:** Có lợi nhuận trước thuế nhưng thiếu doanh thu thuần 2023; scope separate/consolidated chưa được chốt.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 688

**Câu hỏi:** Tỷ trọng khoản phải thu ngắn hạn khác trong tổng khoản phải thu khác của CTCP Bluemarq Group cuối năm 2018 là bao nhiêu %?

**Required/missing slots:**
- `tong_phai_thu_khac_2018`

**Lý do pack hiện tại bị reject:** Có một bảng phải thu ngắn hạn khác nhưng thiếu tổng khoản phải thu khác; bảng thứ hai là nợ phải trả, không liên quan.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 712

**Câu hỏi:** Tỉ trọng chi phí tài chính trên doanh thu thuần của CTCP Điện Gia Lai năm 2025 là bao nhiêu (%)

**Required/missing slots:**
- `chot_scope_separate_or_consolidated`

**Lý do pack hiện tại bị reject:** Đã có cả separate và consolidated nhưng câu hỏi không được giải quyết scope; hai đáp án khác nhau nên chưa thể khóa Gold.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 742

**Câu hỏi:** Cuối năm 2019, số dư dự phòng rủi ro cho vay cụ thể của Ngân hàng TMCP Hàng hải Việt Nam chênh lệch bao nhiêu triệu đồng so với Ngân hàng TMCP Ngoại thương Việt Nam ?

**Required/missing slots:**
- `du_phong_vcb_2019`

**Lý do pack hiện tại bị reject:** Chỉ có MSB; thiếu số dự phòng cụ thể của VCB cuối năm 2019.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 760

**Câu hỏi:** Chênh lệch chi phí cho nhân viên năm 2024 của Ngân hàng TMCP Bắc Á so với Ngân hàng TMCP Quốc Dân là bao nhiêu triệu đồng?

**Required/missing slots:**
- `chi_phi_nhan_vien_bab_2024`

**Lý do pack hiện tại bị reject:** Hai bảng là phân tích kỳ hạn tài sản/nợ, không phải chi phí nhân viên năm 2024.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 766

**Câu hỏi:** Sự chênh lệch số dư phải thu khách hàng từ các bên liên quan cuối năm 2017 giữa Tổng Công ty cổ phần Vận tải Dầu khí và Tổng Công ty Lọc hóa dầu Việt Nam là bao nhiêu tỷ đồng ?

**Required/missing slots:**
- `phai_thu_khach_hang_lien_quan_bsr_2017`

**Lý do pack hiện tại bị reject:** Chỉ có PVT; thiếu số phải thu khách hàng bên liên quan của BSR cuối năm 2017.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 784

**Câu hỏi:** Chênh lệch cam kết thuê hoạt động ngắn hạn trên báo cáo tài chính công ty mẹ của Tập đoàn Dệt May Việt Nam và Tập đoàn Kỹ nghệ gỗ Trường Thành tại ngày 31/12/2023 là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `cam_ket_thue_ttf_2023_separate`

**Lý do pack hiện tại bị reject:** Hai bảng là lỗ tính thuế/chênh lệch tạm thời, không phải cam kết thuê hoạt động ngắn hạn.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 857

**Câu hỏi:** Số dư cuối năm Quỹ khen thưởng và phúc lợi cao nhất của EIB trong giai đoạn từ năm 2016 đến năm 2018 là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `quy_khen_thuong_2016`
- `quy_khen_thuong_2017`

**Lý do pack hiện tại bị reject:** Chỉ có số 2018–2019; thiếu 2016 và 2017 để tìm mức cao nhất trong 2016–2018.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 920

**Câu hỏi:** Tổng giá trị đầu tư vào công ty liên kết của Tổng Công ty Lâm nghiệp Việt Nam - CTCP (VIF), Tập đoàn Công nghiệp Cao su Việt Nam - CTCP (GVR) và Tổng công ty Phân bón và Hóa chất Dầu khí - CTCP (DPM) vào cuối năm 2025 là bao nhiêu tỷ đồng?

**Required/missing slots:**
- `dau_tu_cong_ty_lien_ket_2025_GVR`
- `dau_tu_cong_ty_lien_ket_2025_DPM`

**Lý do pack hiện tại bị reject:** Chỉ có VIF; thiếu tổng đầu tư vào công ty liên kết của GVR và DPM năm 2025.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 931

**Câu hỏi:** Giá trị trung bình của tỷ lệ hao mòn, khấu hao lũy kế trên nguyên giá tài sản cố định của GEE, GEX, VGC, SAM và PC1 ở công ty mẹ vào năm 2025 là bao nhiêu phần trăm?

**Required/missing slots:**
- `nguyen_gia_tscd_2025_GEE_GEX_VGC_SAM_PC1_parent`
- `hao_mon_khau_hao_luy_ke_2025_GEE_GEX_VGC_SAM_PC1_parent`

**Lý do pack hiện tại bị reject:** Chỉ có VGC và GEX; thiếu GEE, SAM, PC1 nên không tính được trung bình 5 công ty.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 962

**Câu hỏi:** Xin tính tỷ số nợ phải trả trên vốn chủ sở hữu trung bình của Công ty CTCP Thủy điện Đa Nhim - Hàm Thuận - Đa Mi (DNH) - công ty mẹ trong các năm 2016, 2017, 2018, 2021 và 2022.

**Required/missing slots:**
- `no_phai_tra_vs_vcsh_2016_2017_2018_2021_2022`

**Lý do pack hiện tại bị reject:** Chỉ có 2016 và cặp 2021–2022; thiếu 2017–2018 và chưa lấy đúng tổng nợ phải trả cho mọi năm.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.

## QID 1006

**Câu hỏi:** Tính giá trị trung bình của chỉ tiêu thu nhập bình quân năm của nhân viên năm 2025 của các công ty mẹ NAB, ABB, ACB và STB ra đơn vị triệu đồng.

**Required/missing slots:**
- `thu_nhap_binh_quan_nhan_vien_2025_parent_NAB`
- `thu_nhap_binh_quan_nhan_vien_2025_parent_ABB`
- `thu_nhap_binh_quan_nhan_vien_2025_parent_ACB`
- `thu_nhap_binh_quan_nhan_vien_2025_parent_STB`
- `xac_dinh_chi_tieu_thang_hay_nam_va_quy_tac_quy_doi`

**Lý do pack hiện tại bị reject:** Chỉ có STB và ACB; thiếu NAB và ABB nên không tính được trung bình 4 ngân hàng.

**Chỉ chấp nhận khi:**
- Có đủ tất cả công ty, năm và chỉ tiêu trong câu hỏi.
- Bảng hiển thị header kỳ và dòng metric thật, không chỉ khai báo metadata.
- Mọi operand dùng cùng scope.
- Có `source_raw_value`, `source_unit`, phép tính và `normalized_answer`.
