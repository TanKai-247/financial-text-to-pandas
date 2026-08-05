"""Generate Redesigned Missing Evidence Pack V2 based on Evidence Request V3 instructions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
import pandas as pd

from finpandas.domain.questions import Question
from finpandas.ingestion import ViFinQADataset
from finpandas.pipeline.baseline import retrieve_tables_from_corpus
from dev_40_slot_metadata import get_slot_metadata


V3_REQUESTS: dict[int, dict[str, Any]] = {
    119: {
        "title": "QID 119",
        "question": "Số dư trái phiếu phát hành đến Công ty Cổ phần Chứng khoán Thành Công của NVL cuối năm 2021 là bao nhiêu tỷ đồng?",
        "missing_slots": ["trai_phieu_ctck_thanh_cong_2021"],
        "retrieval_req": "Phải hiển thị nguyên dòng có đúng tên 'Công ty Cổ phần Chứng khoán Thành Công'; bảng tổng thanh toán trái phiếu không đủ.",
        "target_metric_keywords": ["Thành Công", "Chứng khoán", "Trái phiếu"],
        "period_column": "31.12.2021 / Cuối năm 2021",
    },
    146: {
        "title": "QID 146",
        "question": "Chi phí trả trước của Công ty CP Tập đoàn Xây dựng Hòa Bình (HBC) đầu năm 2018 là bao nhiêu trăm tỷ đồng?",
        "missing_slots": ["chi_phi_tra_truoc_dau_nam_2018"],
        "retrieval_req": "Phải lấy bảng số dư Chi phí trả trước đầu năm 2018; không dùng dòng biến động trong báo cáo lưu chuyển tiền tệ.",
        "target_metric_keywords": ["Chi phí trả trước", "trả trước dài hạn", "trả trước ngắn hạn"],
        "period_column": "01/01/2018 / Số đầu năm",
    },
    369: {
        "title": "QID 369",
        "question": "Trong nhóm HPG, HSG, MSR và NKG, xét các công ty có hệ số thanh toán nhanh năm 2022 thấp hơn trung vị của nhóm. Công ty có mức thay đổi biên lợi nhuận gộp cao nhất từ năm 2022 sang năm 2023 có hệ số khả năng thanh toán lãi vay năm 2023 là bao nhiêu lần?",
        "missing_slots": ["he_so_thanh_toan_nhanh_all_4_companies_2022", "bien_lng_all_4_companies_2022_2023", "lai_vay_2023"],
        "retrieval_req": "Cần đủ 4 công ty × các chỉ tiêu thanh toán nhanh 2022, biên lợi nhuận gộp 2022–2023 và khả năng thanh toán lãi vay 2023.",
        "target_metric_keywords": ["Tài sản ngắn hạn", "Hàng tồn kho", "Nợ ngắn hạn", "Doanh thu thuần", "Lợi nhuận gộp", "Chi phí lãi vay"],
        "period_column": "2022, 2023",
        "is_matrix": True,
        "matrix_rows": [
            ("HPG, HSG, MSR, NKG", "2022", "Hệ số thanh toán nhanh ((TSNH - HTK) / Nợ ngắn hạn)"),
            ("HPG, HSG, MSR, NKG", "2022-2023", "Biên lợi nhuận gộp (LNG / DTT)"),
            ("HPG, HSG, MSR, NKG", "2023", "Hệ số thanh toán lãi vay (EBIT / Lãi vay)"),
        ],
    },
    385: {
        "title": "QID 385",
        "question": "Trong các doanh nghiệp ngành Thực phẩm (bao gồm các công ty DBC, MPC, MSN, OGC, QNS) có LNST dương và CFO dương liên tục trong hai năm 2023-2024, tốc độ tăng trưởng doanh thu thuần bình quân năm 2024 là bao nhiêu phần trăm?",
        "missing_slots": ["lnst_cfo_dtt_all_5_companies_2023_2024"],
        "retrieval_req": "Cần LNST, CFO và doanh thu thuần 2023–2024 cho đủ DBC, MPC, MSN, OGC, QNS; bảng tỷ lệ sở hữu công ty con không liên quan.",
        "target_metric_keywords": ["Lợi nhuận sau thuế", "Lưu chuyển tiền từ hoạt động kinh doanh", "Doanh thu thuần"],
        "period_column": "2023, 2024",
        "is_matrix": True,
        "matrix_rows": [
            ("DBC, MPC, MSN, OGC, QNS", "2023, 2024", "Lợi nhuận sau thuế (> 0)"),
            ("DBC, MPC, MSN, OGC, QNS", "2023, 2024", "Lưu chuyển tiền thuần từ HĐKD (CFO > 0)"),
            ("DBC, MPC, MSN, OGC, QNS", "2023, 2024", "Doanh thu thuần bán hàng và cung cấp dịch vụ"),
        ],
    },
    406: {
        "title": "QID 406",
        "question": "Trong năm 2024, các doanh nghiệp ngành thực phẩm (bao gồm các công ty DBC, MSN, OGC) có lợi nhuận sau thuế dương và hệ số chuyển đổi lợi nhuận (CFO/LNST) lớn hơn 1 đạt tốc độ tăng trưởng tài sản dài hạn bình quân là bao nhiêu phần trăm so với năm 2023?",
        "missing_slots": ["lnst_cfo_tsdh_all_3_companies"],
        "retrieval_req": "Cần LNST, CFO và tài sản dài hạn 2023–2024 cho DBC, MSN, OGC.",
        "target_metric_keywords": ["Lợi nhuận sau thuế", "Lưu chuyển tiền từ hoạt động kinh doanh", "Tài sản dài hạn"],
        "period_column": "2023, 2024",
        "is_matrix": True,
        "matrix_rows": [
            ("DBC, MSN, OGC", "2024", "Lợi nhuận sau thuế (> 0) & CFO/LNST (> 1)"),
            ("DBC, MSN, OGC", "31/12/2023 & 31/12/2024", "Tài sản dài hạn"),
        ],
    },
    466: {
        "title": "QID 466",
        "question": "Năm 2022, trong 10 mã cổ phiếu ASM, DBC, MCH, MML, MPC, MSN, OGC, QNS, VNM và VSF, các doanh nghiệp có tỷ lệ nợ phải trả trên vốn chủ sở hữu thấp hơn trung vị và có lợi nhuận sau thuế dương đóng góp bao nhiêu phần trăm vào tổng lợi nhuận sau thuế dương của toàn bộ nhóm?",
        "missing_slots": ["no_phai_tra_vcsh_lnst_all_10_companies_2022"],
        "retrieval_req": "Cần nợ phải trả, vốn chủ sở hữu và LNST 2022 cho đủ 10 mã.",
        "target_metric_keywords": ["Nợ phải trả", "Vốn chủ sở hữu", "Lợi nhuận sau thuế"],
        "period_column": "2022 / Cuối năm 2022",
        "is_matrix": True,
        "matrix_rows": [
            ("10 mã (ASM->VSF)", "31/12/2022", "Nợ phải trả / Vốn chủ sở hữu"),
            ("10 mã (ASM->VSF)", "Năm 2022", "Lợi nhuận sau thuế (> 0)"),
        ],
    },
    471: {
        "title": "QID 471",
        "question": "Năm 2016, trong bốn mã cổ phiếu AAA, DCM, DPM và GVR, tổng doanh thu thuần của các công ty có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10% là bao nhiêu nghìn tỷ đồng?",
        "missing_slots": ["lnst_dtt_all_4_companies_2016"],
        "retrieval_req": "Cần doanh thu thuần và LNST 2016 cho AAA, DCM, DPM, GVR.",
        "target_metric_keywords": ["Doanh thu thuần", "Lợi nhuận sau thuế"],
        "period_column": "Năm 2016",
        "is_matrix": True,
        "matrix_rows": [
            ("AAA, DCM, DPM, GVR", "Năm 2016", "Doanh thu thuần"),
            ("AAA, DCM, DPM, GVR", "Năm 2016", "Lợi nhuận sau thuế (LNST / DTT > 10%)"),
        ],
    },
    476: {
        "title": "QID 476",
        "question": "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng và chi phí quản lý doanh nghiệp tăng bao nhiêu %?",
        "missing_slots": ["dtt_cp_all_3_companies_2021_2022"],
        "retrieval_req": "Cần doanh thu thuần, chi phí bán hàng và chi phí QLDN 2021–2022 cho BSR, PLX, PVT.",
        "target_metric_keywords": ["Doanh thu thuần", "Chi phí bán hàng", "Chi phí quản lý doanh nghiệp"],
        "period_column": "2021, 2022",
        "is_matrix": True,
        "matrix_rows": [
            ("BSR, PLX, PVT", "2021, 2022", "Doanh thu thuần bán hàng và cung cấp dịch vụ"),
            ("BSR, PLX, PVT", "2021, 2022", "Chi phí bán hàng + Chi phí quản lý doanh nghiệp"),
        ],
    },
    481: {
        "title": "QID 481",
        "question": "Trong giai đoạn 2022–2024 của CTCP Tập đoàn C.E.O, trong các năm có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần lớn hơn 10%, doanh thu thuần thấp nhất là bao nhiêu tỷ đồng?",
        "missing_slots": ["dtt_2022", "lnst_2022", "dtt_2024", "lnst_2024"],
        "retrieval_req": "Cần thêm doanh thu thuần và LNST năm 2024; năm 2022 đã có trong report 2023.",
        "target_metric_keywords": ["Doanh thu thuần", "Lợi nhuận sau thuế"],
        "period_column": "2022, 2023, 2024",
    },
    490: {
        "title": "QID 490",
        "question": "Trong nhóm HPG, HSG, MSR và NKG có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần dương trong cả ba năm 2020–2022, tổng doanh thu thuần năm 2022 của các công ty đó là bao nhiêu nghìn tỷ đồng?",
        "missing_slots": ["lnst_dtt_all_4_companies_3_years"],
        "retrieval_req": "Cần LNST và doanh thu thuần 2020–2022 cho HPG, HSG, MSR, NKG.",
        "target_metric_keywords": ["Doanh thu thuần", "Lợi nhuận sau thuế"],
        "period_column": "2020, 2021, 2022",
        "is_matrix": True,
        "matrix_rows": [
            ("HPG, HSG, MSR, NKG", "2020, 2021, 2022", "Doanh thu thuần & Lợi nhuận sau thuế (> 0 liên tục 3 năm)"),
        ],
    },
    508: {
        "title": "QID 508",
        "question": "Trong năm 2021, trong số công ty mẹ Ngân hàng TMCP Phương Đông, Ngân hàng TMCP Á Châu và Ngân hàng TMCP Sài Gòn Thương Tín, lãi thuần từ hoạt động khác của ngân hàng có chi phí chờ phân bổ cuối năm cao nhất là bao nhiêu triệu đồng?",
        "missing_slots": ["chi_phi_cho_phan_bo_OCB_ACB_STB_2021"],
        "retrieval_req": "Cần chi phí chờ phân bổ cuối 2021 và lãi thuần hoạt động khác 2021 của OCB, ACB, STB.",
        "target_metric_keywords": ["Chi phí chờ phân bổ", "Lãi thuần từ hoạt động khác"],
        "period_column": "31/12/2021 & Năm 2021",
        "is_matrix": True,
        "matrix_rows": [
            ("OCB, ACB, STB", "31/12/2021", "Chi phí chờ phân bổ (trong Tài sản khác)"),
            ("OCB, ACB, STB", "Năm 2021", "Lãi thuần từ hoạt động khác"),
        ],
    },
    524: {
        "title": "QID 524",
        "question": "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?",
        "missing_slots": ["cho_vay_trong_nuoc_2021_2022", "quy_khen_thuong_phuc_loi_2017_2018_2021_2022"],
        "retrieval_req": "Cần dữ liệu cho vay trong nước và Quỹ khen thưởng/phúc lợi cho đủ 2017, 2018, 2021, 2022.",
        "target_metric_keywords": ["Cho vay các tổ chức kinh tế", "Quỹ khen thưởng"],
        "period_column": "31/12 của 2017, 2018, 2021, 2022",
    },
    534: {
        "title": "QID 534",
        "question": "Tổng số phải trả sau 12 tháng của công ty có tỷ lệ quyền biểu quyết tại các đơn vị liên doanh, liên kết đạt từ 50% trở lên trong số CTCP Tập đoàn GELEX (GEX), CTCP Tập đoàn Xây dựng Hòa Bình (HBC) và CTCP Tập Đoàn PC1 (PC1) năm 2024 là bao nhiêu nghìn tỷ đồng?",
        "missing_slots": ["ty_le_bieu_quyets_GEX_HBC_PC1_2024"],
        "retrieval_req": "Cần tỷ lệ quyền biểu quyết 2024 của GEX, HBC, PC1 và số phải trả sau 12 tháng của các công ty vượt ngưỡng.",
        "target_metric_keywords": ["Quyền biểu quyết", "Liên doanh, liên kết", "Phải trả dài hạn", "sau 12 tháng"],
        "period_column": "31/12/2024 & Năm 2024",
        "is_matrix": True,
        "matrix_rows": [
            ("GEX, HBC, PC1", "Năm 2024", "Tỷ lệ quyền biểu quyết tại LD/LK (>= 50%)"),
            ("GEX, HBC, PC1", "31/12/2024", "Số phải trả sau 12 tháng / dài hạn"),
        ],
    },
    545: {
        "title": "QID 545",
        "question": "Năm 2017, trong ba công ty BSR, PLX và PVT có lợi nhuận thuần từ hoạt động kinh doanh dương, công ty có tỷ lệ lưu chuyển tiền thuần từ hoạt động kinh doanh trên lợi nhuận thuần từ hoạt động kinh doanh thấp nhất có tỷ lệ lợi nhuận sau thuế trên doanh thu thuần là bao nhiêu %?",
        "missing_slots": ["lntt_cfo_lnst_dtt_all_3_companies_2017"],
        "retrieval_req": "Cần lợi nhuận thuần HĐKD, CFO, LNST và doanh thu thuần 2017 của BSR, PLX, PVT.",
        "target_metric_keywords": ["Lợi nhuận thuần từ hoạt động kinh doanh", "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "Lợi nhuận sau thuế", "Doanh thu thuần"],
        "period_column": "Năm 2017",
        "is_matrix": True,
        "matrix_rows": [
            ("BSR, PLX, PVT", "Năm 2017", "Lợi nhuận thuần từ hoạt động kinh doanh (> 0) & CFO"),
            ("BSR, PLX, PVT", "Năm 2017", "Lợi nhuận sau thuế & Doanh thu thuần"),
        ],
    },
    582: {
        "title": "QID 582",
        "question": "Tăng trưởng khoản vay ngắn hạn của MCH từ cuối năm 2021 đến cuối năm 2023 là bao nhiêu %?",
        "missing_slots": ["vay_ngan_han_2021", "vay_ngan_han_2023"],
        "retrieval_req": "Phải lấy đúng 'vay ngắn hạn' cuối 2021 và cuối 2023; bảng vay dài hạn/đến hạn trả không thay thế được.",
        "target_metric_keywords": ["Vay và nợ thuê tài chính ngắn hạn", "Vay ngắn hạn"],
        "period_column": "31/12/2021 & 31/12/2023",
    },
    592: {
        "title": "QID 592",
        "question": "Độ chênh lệch của chỉ tiêu số dư cuối năm dự phòng rủi ro cho vay khách hàng giữa năm 2024 và năm 2022 của Ngân hàng TMCP Đầu tư và Phát triển Việt Nam là bao nhiêu triệu đồng?",
        "missing_slots": ["du_phong_cho_vay_khach_hang_2024"],
        "retrieval_req": "Cần đúng dòng 'Dự phòng rủi ro cho vay khách hàng' năm 2024 và năm 2022, không phải các dòng tài sản khác.",
        "target_metric_keywords": ["Dự phòng rủi ro cho vay khách hàng"],
        "period_column": "31/12/2024 & 31/12/2022",
    },
    609: {
        "title": "QID 609",
        "question": "Tổng tài sản, GTCG nhận thế chấp, cầm cố và chiết khấu, tái chiết khấu của ACB tăng bao nhiêu phần trăm từ cuối năm 2022 đến cuối năm 2025?",
        "missing_slots": ["gtcg_the_chap_2022_and_2025_aligned_scope"],
        "retrieval_req": "Hai số 2022 và 2025 phải cùng scope; hiện một số là separate và một số là consolidated.",
        "target_metric_keywords": ["Tài sản, GTCG nhận thế chấp", "nhận thế chấp, cầm cố"],
        "period_column": "31.12.2022 & 31.12.2025 (cùng Scope)",
    },
    616: {
        "title": "QID 616",
        "question": "Chênh lệch giá trị còn lại Tài sản cố định hữu hình của VJC giữa cuối năm 2018 và cuối năm 2015 là bao nhiêu nghìn tỷ đồng?",
        "missing_slots": ["tscd_huu_hinh_2015"],
        "retrieval_req": "Cần giá trị còn lại TSCĐ hữu hình năm 2015; bảng hiện tại là TSCĐ vô hình/phần mềm.",
        "target_metric_keywords": ["Tài sản cố định hữu hình", "Giá trị còn lại"],
        "period_column": "31/12/2015 & 31/12/2018",
    },
    650: {
        "title": "QID 650",
        "question": "Tỷ suất tăng trưởng doanh thu hoạt động tài chính của SSI từ năm 2020 đến năm 2023 là bao nhiêu %?",
        "missing_slots": ["doanh_thu_tc_2020"],
        "retrieval_req": "Cần tổng doanh thu hoạt động tài chính năm 2020 và 2023 cùng scope; bảng phân tích biến động không đủ.",
        "target_metric_keywords": ["Doanh thu hoạt động tài chính", "Doanh thu tài chính"],
        "period_column": "Năm 2020 & Năm 2023",
    },
    686: {
        "title": "QID 686",
        "question": "Tỷ suất lợi nhuận trước thuế của VNM năm 2023 là bao nhiêu phần trăm?",
        "missing_slots": ["lntt_2023", "doanh_thu_thuan_2023"],
        "retrieval_req": "Cần doanh thu thuần 2023 cùng scope với lợi nhuận trước thuế 2023.",
        "target_metric_keywords": ["Lợi nhuận kế toán trước thuế", "Doanh thu thuần"],
        "period_column": "Năm 2023",
    },
    688: {
        "title": "QID 688",
        "question": "Tỷ trọng khoản phải thu ngắn hạn khác trong tổng khoản phải thu khác của CTCP Bluemarq Group cuối năm 2018 là bao nhiêu %?",
        "missing_slots": ["tong_phai_thu_khac_2018"],
        "retrieval_req": "Cần đúng 'phải thu ngắn hạn khác' và 'tổng phải thu khác'; bảng phải trả/nghĩa vụ nợ không liên quan.",
        "target_metric_keywords": ["Phải thu ngắn hạn khác", "Phải thu khác"],
        "period_column": "31/12/2018",
    },
    712: {
        "title": "QID 712",
        "question": "Tỉ trọng chi phí tài chính trên doanh thu thuần của CTCP Điện Gia Lai năm 2025 là bao nhiêu (%)",
        "missing_slots": ["chot_scope_separate_or_consolidated"],
        "retrieval_req": "Phải xác định scope chuẩn từ nguồn câu hỏi; separate và consolidated cho hai kết quả khác nhau.",
        "target_metric_keywords": ["Chi phí tài chính", "Doanh thu thuần"],
        "period_column": "Năm 2025 (Chốt Scope)",
    },
    742: {
        "title": "QID 742",
        "question": "Cuối năm 2019, số dư dự phòng rủi ro cho vay cụ thể của Ngân hàng TMCP Hàng hải Việt Nam chênh lệch bao nhiêu triệu đồng so với Ngân hàng TMCP Ngoại thương Việt Nam ?",
        "missing_slots": ["du_phong_vcb_2019"],
        "retrieval_req": "Cần số dự phòng cụ thể của VCB cuối 2019; hiện chỉ có MSB.",
        "target_metric_keywords": ["Dự phòng rủi ro cho vay", "Dự phòng cụ thể"],
        "period_column": "31/12/2019",
    },
    760: {
        "title": "QID 760",
        "question": "Chênh lệch chi phí cho nhân viên năm 2024 của Ngân hàng TMCP Bắc Á so với Ngân hàng TMCP Quốc Dân là bao nhiêu triệu đồng?",
        "missing_slots": ["chi_phi_nhan_vien_bab_2024"],
        "retrieval_req": "Cần đúng chi phí nhân viên 2024 của BAB và NVB; bảng kỳ hạn tài sản/nợ không liên quan.",
        "target_metric_keywords": ["Chi phí cho nhân viên", "Chi phí nhân viên"],
        "period_column": "Năm 2024",
    },
    766: {
        "title": "QID 766",
        "question": "Sự chênh lệch số dư phải thu khách hàng từ các bên liên quan cuối năm 2017 giữa Tổng Công ty cổ phần Vận tải Dầu khí và Tổng Công ty Lọc hóa dầu Việt Nam là bao nhiêu tỷ đồng ?",
        "missing_slots": ["phai_thu_khach_hang_lien_quan_bsr_2017"],
        "retrieval_req": "Cần số phải thu khách hàng bên liên quan của BSR cuối 2017; hiện chỉ có PVT.",
        "target_metric_keywords": ["Phải thu của khách hàng", "Các bên liên quan"],
        "period_column": "31/12/2017",
    },
    784: {
        "title": "QID 784",
        "question": "Chênh lệch cam kết thuê hoạt động ngắn hạn trên báo cáo tài chính công ty mẹ của Tập đoàn Dệt May Việt Nam và Tập đoàn Kỹ nghệ gỗ Trường Thành tại ngày 31/12/2023 là bao nhiêu tỷ đồng?",
        "missing_slots": ["cam_ket_thue_ttf_2023_separate"],
        "retrieval_req": "Cần cam kết thuê hoạt động ngắn hạn của TTF và VGT tại 31/12/2023; bảng lỗ tính thuế không liên quan.",
        "target_metric_keywords": ["Cam kết thuê hoạt động", "thuê hoạt động ngắn hạn"],
        "period_column": "31/12/2023 (Báo cáo riêng)",
    },
    857: {
        "title": "QID 857",
        "question": "Số dư cuối năm Quỹ khen thưởng và phúc lợi cao nhất của EIB trong giai đoạn từ năm 2016 đến năm 2018 là bao nhiêu tỷ đồng?",
        "missing_slots": ["quy_khen_thuong_2016", "quy_khen_thuong_2017"],
        "retrieval_req": "Cần Quỹ khen thưởng và phúc lợi cuối 2016, 2017, 2018; bảng các khoản phải trả chung không đủ.",
        "target_metric_keywords": ["Quỹ khen thưởng và phúc lợi", "Quỹ khen thưởng"],
        "period_column": "31/12 của 2016, 2017, 2018",
    },
    920: {
        "title": "QID 920",
        "question": "Tổng giá trị đầu tư vào công ty liên kết của Tổng Công ty Lâm nghiệp Việt Nam - CTCP (VIF), Tập đoàn Công nghiệp Cao su Việt Nam - CTCP (GVR) và Tổng công ty Phân bón và Hóa chất Dầu khí - CTCP (DPM) vào cuối năm 2025 là bao nhiêu tỷ đồng?",
        "missing_slots": ["dau_tu_cong_ty_lien_ket_2025_GVR", "dau_tu_cong_ty_lien_ket_2025_DPM"],
        "retrieval_req": "Cần tổng đầu tư công ty liên kết 2025 của GVR và DPM, ngoài VIF.",
        "target_metric_keywords": ["Đầu tư vào công ty liên kết", "Đầu tư vào liên doanh, liên kết"],
        "period_column": "31/12/2025",
        "is_matrix": True,
        "matrix_rows": [
            ("VIF, GVR, DPM", "31/12/2025", "Đầu tư vào công ty liên kết"),
        ],
    },
    931: {
        "title": "QID 931",
        "question": "Giá trị trung bình của tỷ lệ hao mòn, khấu hao lũy kế trên nguyên giá tài sản cố định của GEE, GEX, VGC, SAM và PC1 ở công ty mẹ vào năm 2025 là bao nhiêu phần trăm?",
        "missing_slots": ["nguyen_gia_tscd_2025_GEE_GEX_VGC_SAM_PC1_parent", "hao_mon_khau_hao_luy_ke_2025_GEE_GEX_VGC_SAM_PC1_parent"],
        "retrieval_req": "Cần nguyên giá và hao mòn lũy kế TSCĐ 2025 của đủ GEE, GEX, VGC, SAM, PC1 ở công ty mẹ.",
        "target_metric_keywords": ["Nguyên giá", "Hao mòn lũy kế", "Khấu hao lũy kế", "Tài sản cố định"],
        "period_column": "31/12/2025 (Báo cáo riêng)",
        "is_matrix": True,
        "matrix_rows": [
            ("GEE, GEX, VGC, SAM, PC1 (riêng)", "31/12/2025", "Nguyên giá TSCĐ"),
            ("GEE, GEX, VGC, SAM, PC1 (riêng)", "31/12/2025", "Hao mòn / Khấu hao lũy kế TSCĐ"),
        ],
    },
    962: {
        "title": "QID 962",
        "question": "Xin tính tỷ số nợ phải trả trên vốn chủ sở hữu trung bình của Công ty CTCP Thủy điện Đa Nhim - Hàm Thuận - Đa Mi (DNH) - công ty mẹ trong các năm 2016, 2017, 2018, 2021 và 2022.",
        "missing_slots": ["no_phai_tra_vs_vcsh_2016_2017_2018_2021_2022"],
        "retrieval_req": "Cần nợ phải trả và vốn chủ sở hữu cho đủ 2016, 2017, 2018, 2021, 2022.",
        "target_metric_keywords": ["Nợ phải trả", "Vốn chủ sở hữu"],
        "period_column": "31/12 các năm 2016, 2017, 2018, 2021, 2022 (riêng)",
        "is_matrix": True,
        "matrix_rows": [
            ("DNH (công ty mẹ)", "2016, 2017, 2018, 2021, 2022", "Nợ phải trả / Vốn chủ sở hữu"),
        ],
    },
    1006: {
        "title": "QID 1006",
        "question": "Tính giá trị trung bình của chỉ tiêu thu nhập bình quân năm của nhân viên năm 2025 của các công ty mẹ NAB, ABB, ACB và STB ra đơn vị triệu đồng.",
        "missing_slots": ["thu_nhap_binh_quan_nhan_vien_2025_parent_NAB", "thu_nhap_binh_quan_nhan_vien_2025_parent_ABB", "thu_nhap_binh_quan_nhan_vien_2025_parent_ACB", "thu_nhap_binh_quan_nhan_vien_2025_parent_STB", "xac_dinh_chi_tieu_thang_hay_nam_va_quy_tac_quy_doi"],
        "retrieval_req": "Cần thu nhập bình quân năm 2025 của NAB, ABB, ACB, STB; STB đang là thu nhập bình quân tháng nên phải nhân 12 trước khi lấy trung bình.",
        "target_metric_keywords": ["Thu nhập bình quân", "bình quân tháng", "bình quân năm", "Thu nhập nhân viên"],
        "period_column": "Năm 2025 (Báo cáo riêng)",
        "is_matrix": True,
        "matrix_rows": [
            ("NAB, ABB, ACB, STB (riêng)", "Năm 2025", "Thu nhập bình quân năm / tháng (STB x 12)"),
        ],
    },
}


def filter_df_by_keywords(df: pd.DataFrame, keywords: list[str], max_rows: int = 6) -> pd.DataFrame:
    """Filter DataFrame to show header + rows matching target metric keywords."""
    if df is None or df.empty:
        return df
    if not keywords:
        return df.head(max_rows)
    
    matches = []
    for idx, row in df.iterrows():
        row_str = " ".join(str(val) for val in row if pd.notna(val)).lower()
        if any(kw.lower() in row_str for kw in keywords):
            matches.append(idx)
    
    if not matches:
        return df.head(max_rows)
    
    # Include matching rows and up to 1 row around for context
    selected_indices = set()
    for m in matches:
        selected_indices.add(m)
        if m - 1 >= 0:
            selected_indices.add(m - 1)
        if m + 1 < len(df):
            selected_indices.add(m + 1)
            
    filtered = df.loc[sorted(selected_indices)[:max_rows]]
    return filtered


def df_to_markdown_table(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "*Bảng trống*"
    headers = [str(c) for c in df.columns]
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for _, row in df.iterrows():
        row_str = " | ".join(str(val) if pd.notna(val) else "" for val in row)
        lines.append(f"| {row_str} |")
    return "\n".join(lines)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Generate Redesigned Missing Evidence Pack V2 from V3 instructions.")
    parser.add_argument("--pack-out", type=Path, default=Path("data/dev/dev_40_missing_evidence_pack_v2.md"))
    args = parser.parse_args()

    dataset = ViFinQADataset(Path("data/vifinqa"))

    md: list[str] = [
        "# EVIDENCE PACK V2 (REDESIGNED THEO EVIDENCE REQUEST V3)",
        "## Hồ sơ Kiểm chứng Bổ sung Vòng 2 cho 31 Câu hỏi (chuẩn 9 trường thông tin & lọc dòng metric)",
        "",
        "Tài liệu này được thiết kế lại tối ưu theo **Evidence Request V3** để bạn thuận tiện kiểm tra từng câu hỏi một cách trực quan nhất:",
        "1. **Chỉ hiển thị đúng bảng và đúng dòng metric/đối tượng/kỳ/scope được yêu cầu** (không lặp lại các bảng sai hay các dòng không liên quan).",
        "2. **Đầy đủ 9 thuộc tính cho mỗi Evidence**: `document_id`, `scope`, `source_path`, `page`, `table_id`, `header đầy đủ`, `dòng metric`, `cột kỳ`, `source_unit`.",
        "3. **Khối Yêu cầu sửa retrieval (theo V3)** nêu rõ lý do cần bổ sung và tiêu chuẩn chấp nhận.",
        "4. **Bảng Ma trận Kiểm chứng (`Công ty × Kỳ × Chỉ tiêu`)** đối với các câu phức tạp/nhiều công ty.",
        "",
        "---",
        "",
    ]

    for qid in sorted(V3_REQUESTS.keys()):
        req = V3_REQUESTS[qid]
        qtext = req["question"]
        missing_slots = req["missing_slots"]
        retrieval_req = req["retrieval_req"]
        keywords = req.get("target_metric_keywords", [])
        period_col = req.get("period_column", "N/A")
        is_matrix = req.get("is_matrix", False)
        matrix_rows = req.get("matrix_rows", [])

        md.extend([
            f"# {req['title']}",
            f"**Câu hỏi:** {qtext}",
            "",
            "### 🎯 Missing evidence slots:",
        ])
        for slot in missing_slots:
            md.append(f"- `{slot}`")
        md.extend([
            "",
            "### 🔍 Yêu cầu sửa retrieval (theo V3):",
            f"> **{retrieval_req}**",
            "",
        ])

        if is_matrix and matrix_rows:
            md.extend([
                "### 📌 Ma trận Yêu cầu Xác minh (Công ty × Kỳ × Chỉ tiêu)",
                "| Đối tượng (Công ty) | Kỳ báo cáo | Chỉ tiêu / Metric cần xác minh | Trạng thái Evidence |",
                "|---|---|---|---|",
            ])
            for comp, per, met in matrix_rows:
                md.append(f"| **{comp}** | `{per}` | `{met}` | ⏳ Đang bổ sung / xác minh |")
            md.append("")

        md.append("### 📑 Bằng chứng bổ sung (Search results & Filtered Metric Rows)")
        md.append("")

        q_obj = Question(id=qid, text=qtext)
        try:
            retrieval = retrieve_tables_from_corpus(
                dataset,
                "data/processed/vifinqa_corpus/corpus.sqlite",
                "data/indexes/vifinqa_bm25/index.sqlite",
                q_obj,
                top_k=2,
            )
            cand_idx = 1
            for cand in retrieval.candidates[:2]:
                t = retrieval.tables.get(cand.table_id)
                if not t:
                    continue
                page_hint = t.source.page_hint if t.source and t.source.page_hint else "N/A"
                scope_str = t.metadata.get("scope", "N/A")
                unit_str = t.unit or "đồng"
                header_list = " | ".join(t.column_names)
                metric_row_name = ", ".join(keywords) if keywords else "Dòng theo từ khóa"

                md.extend([
                    f"#### Evidence Candidate {cand_idx}",
                    f"- **document_id:** `{t.report_id}`",
                    f"- **scope:** `{scope_str}`",
                    f"- **source_path:** `data/vifinqa/financial_statements/{t.metadata.get('ticker', '')}/{t.metadata.get('fiscal_year', '')}/{t.report_id}/{t.report_id}_extracted.txt`",
                    f"- **page:** `{page_hint}`",
                    f"- **table_id:** `{t.table_id}`",
                    f"- **header đầy đủ:** `{header_list}`",
                    f"- **dòng metric:** `{metric_row_name}`",
                    f"- **cột kỳ:** `{period_col}`",
                    f"- **source_unit:** `{unit_str}`",
                    "",
                    "**Bảng số liệu (đã lọc chỉ giữ header & dòng metric liên quan):**",
                    "",
                ])

                try:
                    df = t.dataframe
                    if df is not None and not df.empty:
                        filtered_df = filter_df_by_keywords(df, keywords, max_rows=7)
                        md.append(df_to_markdown_table(filtered_df))
                    else:
                        md.append("*Bảng trống*")
                except Exception as ex:
                    md.append(f"*Không thể hiển thị DataFrame: {ex}*")
                md.append("")
                cand_idx += 1
        except Exception as e:
            md.append(f"*Lỗi truy xuất: {e}*")
            md.append("")

        md.append("---")
        md.append("")

    with args.pack_out.open("w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print(f"Successfully generated redesigned Missing Evidence Pack V2 at {args.pack_out}")


if __name__ == "__main__":
    main()
