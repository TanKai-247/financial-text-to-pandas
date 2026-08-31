# Financial Text-to-Pandas

`financial-text-to-pandas` là dự án trả lời câu hỏi số liệu tài chính tiếng Việt từ báo cáo OCR. Hệ thống không chỉ trả ra một số: nó phải truy vết được bảng nguồn, xuất CSV evidence thật và sinh Pandas query có thể chạy lại theo submission contract của cuộc thi ViFinQA.

Dự án được xây theo triết lý **evidence-first, deterministic execution**:

```text
Câu hỏi
  -> hiểu yêu cầu (metric, kỳ, công ty, scope, phép tính)
  -> truy hồi báo cáo / bảng
  -> liên kết evidence
  -> CalculationPlan có kiểu
  -> Pandas compiler + sandbox
  -> answer + CSV evidence + submission ZIP
```

## Kết quả đã xác nhận

Bản production tốt nhất được xác nhận trên leaderboard là Champion Patch-7:

| Chỉ số | Điểm |
| --- | ---: |
| Execution Accuracy | **0.2530** |
| Answer Accuracy | **0.2530** |
| Tables F2-macro | 0.2970 |
| Docs F2-macro | 0.7251 |
| Tables precision / recall | 0.3839 / 0.2907 |
| Docs precision / recall | 0.8827 / 0.7120 |

- Frozen commit: `c5c1d3c077ae196da082a48ae16dd166fa8e0991`
- Historical submission: `outputs/submissions/gold40_patch7_full_1012.zip`
- SHA-256: `BA5EB4C31A99D5F305591F86097AD55E9EAB6FE95116C00E26B6CDBA08EBDE12`

Các branch sau Champion là nghiên cứu/challenger. Không branch nào được xác minh là tốt hơn Champion trên leaderboard, vì vậy chúng không phải production mặc định.

## Submission contract

Submission gồm một `submission.json` và thư mục `data/` ở root ZIP:

```text
submission.zip
├── submission.json
└── data/
    └── *.csv
```

Mỗi prediction phải có answer, tài liệu/bảng liên quan, evidence CSV và Pandas query tái thực thi được:

```json
{
  "id": 1,
  "question": "...",
  "answer": 0.0,
  "relevant_docs": ["report_id"],
  "relevant_tables": ["report_id|OCR_start_line"],
  "evidence": [{"variable": "df1", "csv_path": "data/table.csv"}],
  "pandas_query": "result = ..."
}
```

Điểm kỹ thuật quan trọng: internal table ID của pipeline là `<report_id>|table_N`, nhưng submission BTC yêu cầu `<report_id>|<OCR_start_line>`. Không được serialize ordinal `N` như một OCR line; mapping provenance authoritative là bắt buộc.

## Những gì dự án đã xây

### 1. Nền tảng evidence và execution

- Persistent corpus builder cho dữ liệu ViFinQA.
- Normalization số, đơn vị, cấu trúc bảng và metadata/provenance OCR.
- Hierarchical BM25 retrieval và schema/evidence linking.
- `CalculationPlan`, constrained Pandas compiler, sandbox execution.
- Evidence exporter, submission validator và local grader.

Đây là phần bền vững nhất của dự án: mọi câu trả lời hợp lệ đều có thể được kiểm tra lại từ CSV evidence và Pandas query.

### 2. Retrieval mở rộng

Đã thử BM25, dense retrieval Qwen3-Embedding-4B, query decomposition, fusion và frozen triple union. Corpus embedding cho **146.246 bảng** đã được tạo theo shard/checkpoint trên GPU, nên có thể tái dùng cho audit retrieval mà không cần encode lại toàn bộ.

**Bài học:** Recall, MRR hoặc candidate coverage tăng không tự động tạo final-answer gain. Một model có thể tìm được thêm bảng nhưng vẫn chọn sai bảng cuối, sai cell hoặc làm hỏng provenance của submission.

### 3. Planner, semantic program và graph

Các nhánh Typed IR, planner/compiler, graph builder, semantic parser và constrained program synthesis đã được thử để giải các phép multi-step như growth, ratio, selector-target và financial formula.

**Bài học:** một số benchmark phát triển tăng nhưng không generalize ổn định. Với evidence/role binding chưa đủ chắc, mở rộng planner thường chỉ tạo thêm cách suy diễn sai thay vì một challenger an toàn.

### 4. Cell grounding và supervised reranking

Dự án xây Cell Catalog và thử BAAI/bge-reranker-v2-m3 để xếp hạng cell trong candidate tables; downstream execution vẫn dùng canonical plan/compiler thay vì Pandas custom.

- C1 broad cell rescue: leaderboard **0.0968**.
- C3 document-locked LOOKUP rescue: leaderboard **0.1779**.

**Bài học:** khóa document không đủ để đảm bảo bảng/cell đúng. Một cell ranker có thể làm giảm table precision và answer accuracy dù document retrieval gần như giữ nguyên. Vì thế cell ranker không được dùng làm override mặc định nếu thiếu bằng chứng end-to-end độc lập.

### 5. LLM Program-of-Thought và multi-window

Qwen3-8B được thử như semantic reasoner: nhận evidence có cấu trúc và chỉ được sinh typed program/cell pointer; Python thực hiện số học và verifier kiểm tra đầu ra.

**Bài học:** high-recall candidate pool không đồng nghĩa context LLM chứa đúng table/row/cell. Khi evidence bị nén hoặc phân mảnh, model thường thiếu bằng chứng; tăng prompt hoặc thêm reasoning không giải quyết được lỗi upstream đó.

### 6. Benchmark retrieval độc lập và route consensus

R4-D0 thử thiết lập benchmark table-level blind/human-verified. R5/R6 thử agreement giữa BM25, Qwen original, Qwen decomposition và frozen-plan replay.

**Bài học:** disclosure trùng lặp và provenance eligibility khiến một câu có thể có nhiều table set hợp lệ; không nên ép một "gold table" duy nhất rồi dùng nó để train. Đồng thời, không tìm được population route-agreement mạnh, độc lập và khác Champion đủ lớn để tạo repair an toàn.

## Tổng kết nghiên cứu

| Nhánh | Kết luận |
| --- | --- |
| Champion Patch-7 | Submission duy nhất có leaderboard score xác nhận: 0.2530 |
| Dense rescue / metadata dense / pretrained reranker | Tăng retrieval diagnostic nhưng không tạo gain answer bền vững |
| Mining/fine-tune reranker ban đầu | Silver labels không đạt QC để train an toàn |
| Typed planner / graph / parser / synthesis | Dev signal không chuyển thành gain generalizable |
| Qwen retrieval / decomposition | Giữ làm research asset, không override production |
| LLM PoT / multi-window | Evidence context coverage là bottleneck; branch closed |
| C1-R / C3 BGE cell ranker | Leaderboard giảm so với Champion; branch closed |
| R4 table retrieval pilot | Benchmark labels chưa đủ sạch để scale supervised reranking |
| CP-HSR / R5 / R6 | Không có generic repair population đủ mạnh |

## Cách chạy local

Yêu cầu Python 3.11 hoặc 3.12. Dữ liệu ViFinQA cần đặt tại `data/vifinqa` nhưng không được version-control.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m finpandas check
python -m pytest
```

Tạo corpus và BM25 index:

```powershell
python -m finpandas build-corpus `
  --data-root data/vifinqa `
  --output-root data/processed/vifinqa_corpus

python -m finpandas build-bm25-index `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --output-root data/indexes/vifinqa_bm25
```

Validate ZIP trước upload:

```powershell
python -m finpandas validate-submission `
  outputs/submissions/submission.zip `
  --data-root data/vifinqa `
  --tolerance 0.01
```

## Repository hygiene

Raw OCR data, database/index lớn, embeddings, checkpoints, Gold/dev labels, predictions và ZIP đều là local artifacts; chúng được ignore khỏi GitHub. Repository chỉ giữ source production, cấu hình, tests, data-contract và tài liệu cần để hiểu/tái lập hệ thống.

Xem [bàn giao cuối bằng tiếng Việt](docs/FINAL_PROJECT_HANDOFF_VI.md) để biết lịch sử quyết định, các invariant và hướng nghiên cứu an toàn nếu dự án được tiếp tục sau này.
