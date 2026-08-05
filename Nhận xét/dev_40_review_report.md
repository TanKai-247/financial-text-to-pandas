# Báo cáo review và sửa Gold Annotation — Dev 40

## Kết quả

- Tổng số câu: **40**
- `approved`: **8**
- `needs_revision`: **32**
  - `EVIDENCE_PARTIAL`: **21**
  - `EVIDENCE_INSUFFICIENT`: **11**

Nguyên tắc: chỉ giữ `primary_gold_document_id` khi evidence trong viewer đủ để xác minh trực tiếp. Với câu chưa đủ evidence, bản reviewed đặt `primary_gold_document_id = null`, chuyển AI draft sang các trường `draft_*`, và ghi rõ slot còn thiếu.

## 8 câu đã khóa

| QID | Primary Gold | Raw evidence | Normalized answer | Confidence |
|---:|---|---:|---:|:---|
| 13 | `SAB_financial_statements_2017_separate` | 1.880.612.291.229 đồng | 1880.612291229 tỷ đồng | high |
| 55 | `FTS_financial_statements_2020` | 1.322.673.490.000 đồng | 1.32267349 nghìn tỷ đồng | high |
| 60 | `VSF_financial_statements_2022_separate` | 87.611.626.420 đồng | 87611.62642 triệu đồng | high |
| 74 | `KLB_financial_statements_2017_separate` | 9.271 triệu đồng | 9271 triệu đồng | high |
| 130 | `DBC_financial_statements_2024_consolidated` | 13.573.523.231.898 đồng | 13.573523231898 nghìn tỷ đồng | high |
| 339 | `NVL_financial_statements_2018_consolidated` | 3.227.004.714.155 đồng | 3227.004714155 tỷ đồng | high |
| 359 | `VIB_financial_statements_2025_consolidated` | 247.967 triệu đồng | 247967 triệu đồng | medium |
| 701 | `IJC_financial_statements_2020_separate` | 31.609.505.169 / 1.973.219.114.988 đồng | 1.6019257531 % | high |

### Các sửa lỗi quan trọng

- **Q55:** sửa từ `1.202.440.510.000` sang **`1.322.673.490.000` đồng**, vì giá trị cũ nằm ở cột đầu năm; câu hỏi yêu cầu cuối năm 2020.
- **Q74:** sửa từ `6,96%` sang **`9.271 triệu đồng`**, vì giá trị cũ là tỷ lệ sở hữu chứ không phải giá gốc.
- **Q130:** sửa từ cột bộ phận sang cột tổng cộng năm 2024: **`13.573.523.231.898 đồng`**.
- **Q359:** chuẩn hóa dấu phân tách hàng nghìn: `247.967 triệu đồng` tương ứng numeric **`247967` triệu đồng**.
- **Q701:** tính trực tiếp `31.609.505.169 / 1.973.219.114.988 × 100 = 1.6019257531%`.

## 32 câu chưa khóa

| QID | Evidence status | Evidence còn thiếu |
|---:|:---|:---|
| 119 | EVIDENCE_PARTIAL | trai_phieu_ctck_thanh_cong_2021 |
| 146 | EVIDENCE_PARTIAL | chi_phi_tra_truoc_dau_nam_2018 |
| 224 | EVIDENCE_PARTIAL | giai_thich_chenh_lech_2024_vs_2025_comparative |
| 369 | EVIDENCE_INSUFFICIENT | he_so_thanh_toan_nhanh_all_4_companies_2022, bien_lng_all_4_companies_2022_2023, lai_vay_2023 |
| 385 | EVIDENCE_INSUFFICIENT | lnst_cfo_dtt_all_5_companies_2023_2024 |
| 406 | EVIDENCE_INSUFFICIENT | lnst_cfo_tsdh_all_3_companies |
| 466 | EVIDENCE_INSUFFICIENT | no_phai_tra_vcsh_lnst_all_10_companies_2022 |
| 471 | EVIDENCE_INSUFFICIENT | lnst_dtt_all_4_companies_2016 |
| 476 | EVIDENCE_INSUFFICIENT | dtt_cp_all_3_companies_2021_2022 |
| 481 | EVIDENCE_PARTIAL | dtt_2022, lnst_2022, dtt_2024, lnst_2024 |
| 490 | EVIDENCE_INSUFFICIENT | lnst_dtt_all_4_companies_3_years |
| 508 | EVIDENCE_INSUFFICIENT | chi_phi_cho_phan_bo_OCB_ACB_STB_2021 |
| 524 | EVIDENCE_PARTIAL | cho_vay_trong_nuoc_2021_2022, quy_khen_thuong_phuc_loi_2017_2018_2021_2022 |
| 534 | EVIDENCE_INSUFFICIENT | ty_le_bieu_quyets_GEX_HBC_PC1_2024 |
| 545 | EVIDENCE_INSUFFICIENT | lntt_cfo_lnst_dtt_all_3_companies_2017 |
| 582 | EVIDENCE_PARTIAL | vay_ngan_han_2021, vay_ngan_han_2023 |
| 592 | EVIDENCE_PARTIAL | du_phong_cho_vay_khach_hang_2024 |
| 609 | EVIDENCE_PARTIAL | gtcg_the_chap_2022_and_2025_aligned_scope |
| 616 | EVIDENCE_PARTIAL | tscd_huu_hinh_2015 |
| 650 | EVIDENCE_PARTIAL | doanh_thu_tc_2020 |
| 686 | EVIDENCE_PARTIAL | lntt_2023, doanh_thu_thuan_2023 |
| 688 | EVIDENCE_PARTIAL | tong_phai_thu_khac_2018 |
| 712 | EVIDENCE_PARTIAL | chot_scope_separate_or_consolidated |
| 742 | EVIDENCE_PARTIAL | du_phong_vcb_2019 |
| 760 | EVIDENCE_PARTIAL | chi_phi_nhan_vien_bab_2024 |
| 766 | EVIDENCE_PARTIAL | phai_thu_khach_hang_lien_quan_bsr_2017 |
| 784 | EVIDENCE_PARTIAL | cam_ket_thue_ttf_2023_separate |
| 857 | EVIDENCE_PARTIAL | quy_khen_thuong_2016, quy_khen_thuong_2017 |
| 920 | EVIDENCE_INSUFFICIENT | dau_tu_cong_ty_lien_ket_2025_GVR, dau_tu_cong_ty_lien_ket_2025_DPM |
| 931 | EVIDENCE_PARTIAL | nguyen_gia_tscd_2025_GEE_GEX_VGC_SAM_PC1_parent, hao_mon_khau_hao_luy_ke_2025_GEE_GEX_VGC_SAM_PC1_parent |
| 962 | EVIDENCE_PARTIAL | no_phai_tra_vs_vcsh_2016_2017_2018_2021_2022 |
| 1006 | EVIDENCE_PARTIAL | thu_nhap_binh_quan_nhan_vien_2025_parent_NAB, thu_nhap_binh_quan_nhan_vien_2025_parent_ABB, thu_nhap_binh_quan_nhan_vien_2025_parent_ACB, thu_nhap_binh_quan_nhan_vien_2025_parent_STB, xac_dinh_chi_tieu_thang_hay_nam_va_quy_tac_quy_doi |

## File đầu ra

- `dev_40_annotations_reviewed.jsonl`: bản annotation đã review cho đủ 40 câu.
- `dev_40_unresolved.jsonl`: chỉ chứa 32 câu cần bổ sung evidence.
