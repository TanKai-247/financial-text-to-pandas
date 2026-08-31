# Bàn giao cuối dự án Financial Text-to-Pandas

## 1. Mục tiêu và kết quả xác nhận

Dự án trả lời câu hỏi số liệu tài chính từ báo cáo OCR ViFinQA bằng Pandas có evidence/provenance tái kiểm tra được. Bản Champion frozen ở commit `c5c1d3c077ae196da082a48ae16dd166fa8e0991` đạt leaderboard **0.2530** cho cả Execution Accuracy và Answer Accuracy. Đây là mốc duy nhất đã được xác nhận trên leaderboard.

Không có kết quả nào sau Champion đủ chứng cứ để thay thế nó. Các kết quả Gold/dev/holdout chỉ là benchmark nội bộ; không được diễn giải là điểm leaderboard.

## 2. Kiến trúc production đã xây

```text
Question
 -> query understanding / requirement extraction
 -> corpus + hierarchical BM25 retrieval
 -> schema/evidence linking
 -> typed CalculationPlan
 -> constrained Pandas compiler
 -> sandbox execution
 -> evidence export
 -> submission validation
```

Các contract quan trọng:

1. Evidence CSV phải là file thật, nằm trong `data/` của ZIP.
2. Query phải tái thực thi được và ghi `result = ...`.
3. Internal table ID: `<report_id>|table_N`.
4. Submission table reference: `<report_id>|<OCR_start_line>` từ mapping authoritative, không dùng ordinal table làm OCR line.
5. Unknown không được nâng thành contradiction; ambiguity/failure phải fallback thay vì bịa evidence.

## 3. Lịch sử nghiên cứu

### 3.1 Foundation, Patch-7 và Champion

Đã thực hiện persistent corpus builder, question profiler, submission contract, evidence exporter, local grader, hierarchical BM25 và deterministic planner/compiler. Full build 1.012 đã tạo artifact Champion nói trên.

### 3.2 Retrieval / dense / reranking

- Qwen3-Embedding-4B đã encode **146.246** bảng theo shard/checkpoint; artifact này là tài sản tái sử dụng, không phải lý do để encode lại corpus.
- Đã thử original dense retrieval, query decomposition, BM25/Qwen fusion và frozen triple union.
- Coverage/Recall/MRR có thể tăng nhưng không tự tạo end-to-end answer gain.
- Các thử nghiệm Qwen/BGE reranker không chứng minh được một override table/cell an toàn hơn Champion.

### 3.3 Semantic planner, graph và synthesis

Đã thử schema linker v2, Typed Calculation IR/planner, graph builder/compiler, semantic parser và evidence-aware constrained synthesis. Một số điểm phát triển tăng nhưng không vượt qua generalization/end-to-end gate; các branch bị đóng để tránh overfit theo QID.

### 3.4 Cell ranker C1-R / C3

BAAI/bge-reranker-v2-m3 được train 1 epoch (850 steps) với canonical serializer và được nối vào Cell Catalog/canonical compiler. Những vấn đề contract/provenance đã được audit. Tuy vậy, leaderboard challenger giảm còn **0.0968** ở C1 broad và **0.1779** ở C3 document-locked LOOKUP. Bài học: đổi cell/table có thể phá table precision và answer accuracy dù document metrics vẫn tốt.

### 3.5 LLM Program-of-Thought và multi-window

Qwen3-8B chỉ được phép tạo typed program/pointer, Python chịu trách nhiệm tính toán. P0/P1 và multi-window M0/M1 cho thấy high-recall candidate pool không đồng nghĩa LLM context chứa đủ gold table/row/cell. Không có P0-only answer gain; branch đóng.

### 3.6 Benchmark table retrieval R4

R4-D0 dùng protocol blind/human verification để tạo benchmark table-level độc lập. Reconciliation phát hiện duplicate disclosure và provenance eligibility: cùng một câu có thể có nhiều table set hợp lệ hoặc lỗi nguồn. Pilot V2 không đủ sạch để scale thành supervised table-reranker benchmark; không ép một "gold table" giả tạo.

### 3.7 CP-HSR, R5, R6

- CP-HSR audit trên 716 QID theo frozen production taxonomy không tìm được safe/executable repair có blast radius đủ.
- R5 C0 chạy độc lập 3 route (BM25, Qwen original, Qwen decomposition). Trong 1.012 câu, không có agreement mạnh, physically independent và khác Champion để tạo repair population.
- R6 C0/R6 P0 kiểm tra frozen-plan replay. Adapter replay parity không đủ trên sample mới, nên không enumeration/submission.

## 4. Những điều đã học

- **Final answer và submission contract là metric quyết định.** Retrieval recall, table coverage, MRR hay execution pass chỉ là diagnostic.
- **Gold/dev đã dùng nhiều không còn là thước đo để tune tiếp.** Candidate mới cần benchmark độc lập, sealed và provenance sạch trước khi can thiệp production.
- **Document/table provenance quan trọng như reasoning.** Dùng ordinal `table_N` thay OCR start line sẽ làm sai relevant table dù answer có thể chạy.
- **Fallback bảo thủ bảo vệ submission.** Một model đúng một số local case nhưng thay nhiều evidence không được coi là upgrade khi chưa chứng minh final-answer gain.
- **Không train trên labels không sạch.** Duplicates/alternate disclosures làm supervision table/cell có thể dạy model một target tùy ý.

## 5. Trạng thái các nhánh

| Nhánh | Trạng thái |
| --- | --- |
| Patch-7 Champion | Frozen / historical safe artifact |
| Dense rescue, metadata dense, pretrained reranker | Closed |
| Mining/fine-tune reranker ban đầu | Closed (QC không đủ sạch) |
| Typed planner / graph / parser / synthesis | Closed |
| Qwen table retrieval, decomposition, triple union | Research asset only |
| LLM PoT/multi-window | Closed |
| C1-R/C3 BGE cell rescue | Closed; không dùng làm production override |
| R4 table-retrieval pilot | Closed; benchmark label chưa đủ sạch |
| CP-HSR/R5/R6 | Closed |

## 6. Nếu tiếp tục sau cuộc thi

Không nên mở thêm patch nhỏ theo Gold cũ. Điều kiện tối thiểu trước một nhánh mới:

1. Dataset/split độc lập, sealed, có provenance table OCR minh bạch.
2. Mỗi target table/cell có protocol xử lý duplicate disclosure và ambiguity.
3. Chỉ thiết kế một hypothesis với blast radius lớn và semantic justification rõ ràng.
4. Freeze predictions trước khi mở labels; đo final answer, regression và contract compliance.
5. Chỉ build 1.012/submission khi challenger qua gate độc lập, không chỉ vì recall tăng.

## 7. Cách tái lập Champion

Dữ liệu raw, index, output lớn và submission ZIP không nằm trên GitHub. Sau khi khôi phục chúng vào `data/`/`outputs/`, chạy `python -m finpandas validate-submission ...` theo README. Không tự tạo submission mới từ các branch research chưa được chứng minh.
