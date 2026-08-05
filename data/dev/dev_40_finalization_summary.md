# TỔNG KẾT CHỐT DEV SET 40 CÂU

- Tổng câu: **40**
- Gold dùng trong metric: **24**
- Diagnostic-only: **16**

## Gold QIDs

13, 55, 60, 74, 119, 130, 146, 224, 339, 359, 476, 524, 582, 592, 609, 616, 650, 688, 701, 742, 760, 857, 931, 1006

## Diagnostic QIDs

369, 385, 406, 466, 471, 481, 490, 508, 534, 545, 686, 712, 766, 784, 920, 962

## Quy tắc đánh giá

- Chỉ `dev_24_gold_final.jsonl` được đưa vào mẫu số của Recall, MRR, F2, Execution Accuracy và Answer Accuracy.
- `dev_16_diagnostic_unresolved.jsonl` chỉ dùng để phân tích lỗi, không dùng để xếp hạng mô hình.
- `dev_40_manifest.jsonl` là nguồn điều phối duy nhất để biết câu nào được tính metric.

## Các chuẩn hóa đáng chú ý

- Q592 và Q742 dùng độ chênh lệch tuyệt đối.
- Q609 cộng cả tài sản/GTCG của khách hàng và của các TCTD khác trước khi tính tăng trưởng.
- Q857 sửa đơn vị nguồn thành triệu đồng.
- Q1006 quy đổi mọi giá trị theo tháng của NAB, ABB và STB sang năm trước khi lấy trung bình.