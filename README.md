# Financial Text-to-Pandas

Hệ thống trả lời câu hỏi số liệu tài chính tiếng Việt từ báo cáo OCR: truy hồi bảng, liên kết evidence, sinh Pandas query có thể tái thực thi, rồi đóng gói bài nộp ViFinQA.

> Trạng thái hiện tại: **Champion production đã đóng băng**. Không có nhánh thử nghiệm nào sau Champion được phê duyệt để nộp leaderboard.

## Baseline phát hành

| Mục | Giá trị |
| --- | --- |
| Commit Champion | `c5c1d3c077ae196da082a48ae16dd166fa8e0991` |
| Leaderboard Execution Accuracy | **0.2530** |
| Leaderboard Answer Accuracy | **0.2530** |
| Tables F2-macro | 0.2970 |
| Docs F2-macro | 0.7251 |
| Tables precision / recall | 0.3839 / 0.2907 |
| Docs precision / recall | 0.8827 / 0.7120 |
| Artifact đã xác nhận | `outputs/submissions/gold40_patch7_full_1012.zip` |

Champion là submission an toàn duy nhất hiện nay. Các kết quả đánh giá nội bộ như Gold40 chỉ là diagnostic; không được dùng riêng chúng để khẳng định chất lượng leaderboard.

## Pipeline Champion

```text
Question
  -> corpus + BM25 hierarchical retrieval
  -> schema/evidence linking
  -> CalculationPlan có ràng buộc
  -> Pandas compiler
  -> sandbox execution
  -> evidence export + submission validator
```

Các nguyên tắc bắt buộc:

- Evidence phải là CSV thật được đóng trong ZIP; không dùng mock/dummy data.
- `pandas_query` phải tái thực thi được và gán `result = ...`.
- ID nội bộ là `<report_id>|table_N`; chỉ khi serialize submission mới đổi sang `<report_id>|<OCR_start_line>`.
- Mọi `csv_path` phải tương đối và bắt đầu bằng `data/`.
- Khi challenger không thỏa invariant, phải fallback về Champion thay vì đoán.

## Định dạng submission

ZIP có đúng hai thành phần ở root:

```text
submission.zip
├── submission.json
└── data/
    └── *.csv
```

Mỗi record JSON gồm tối thiểu:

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

Xây và kiểm tra một submission:

```powershell
python -m finpandas build-submission `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --build-root outputs/submission_build `
  --output-path outputs/submissions/submission.zip `
  --no-resume

python -m finpandas validate-submission `
  outputs/submissions/submission.zip `
  --data-root data/vifinqa `
  --tolerance 0.01
```

## Thiết lập local

Yêu cầu: Python 3.11 hoặc 3.12. Dữ liệu ViFinQA đặt tại `data/vifinqa`.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m finpandas check
python -m pytest
```

Tạo corpus và BM25 index nếu chưa có:

```powershell
python -m finpandas build-corpus `
  --data-root data/vifinqa `
  --output-root data/processed/vifinqa_corpus

python -m finpandas build-bm25-index `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --output-root data/indexes/vifinqa_bm25
```

## Tài sản nghiên cứu còn được lưu

- Corpus normalized, SQLite table/cell catalog và metadata/provenance OCR.
- BM25 index và Triple Union frozen (BM25 + Qwen dense historical + decomposed Qwen) cho các audit, không tự động là pipeline production.
- Qwen3-Embedding-4B corpus embeddings của 146.246 bảng đã chạy GPU khoảng 30 giờ; không cần encode lại chỉ để làm audit retrieval.
- Cell Catalog, canonical plan/compiler/executor và validator submission vẫn có thể tái sử dụng cho một hypothesis mới có protocol đánh giá độc lập.

## Lịch sử thử nghiệm và kết luận

| Nhánh | Kết quả | Quyết định |
| --- | --- | --- |
| Gold40 Patch-7 / Champion | Leaderboard **0.253**; contract submission hợp lệ | Giữ production |
| Dense rescue, metadata dense, pretrained reranker | Candidate recall tăng nhưng final answer/leaderboard không tăng bền vững | Đóng |
| Mining/fine-tune reranker ban đầu | QC dữ liệu silver không đủ sạch | Đóng |
| Typed planner, graph, semantic parser, synthesis | Một số gain Dev nhưng không generalize; không tạo challenger an toàn | Đóng |
| Qwen retrieval / decomposition | Giữ artifact embedding, nhưng chưa cho final-answer gain đã xác minh | Không dùng làm override production |
| P0/P1 LLM Program-of-Thought, multi-window | Context/evidence coverage và complementarity không đủ | Đóng |
| C1-R supervised BGE cell ranker | C1 broad score 0.0968; C3 document-locked lookup score 0.1779, đều dưới Champion | Đóng, không nộp |
| CP-HSR Phase 0 | 716 QID audit; không có safe/executable repair có blast radius đủ | Đóng |
| R4-D0 sealed table-retrieval pilot V2 | 13/20 exact table-set agreement; 4 multiple valid sets; 1 provenance error | Không scale, không train table reranker từ pilot này |

Kết quả R4-D0 mới nhất nằm ở `outputs/r4_d0_step2h/`. Pilot thất bại có ích ở chỗ nó chỉ ra duplicate disclosure/provenance eligibility làm benchmark table-level không sạch; không được ép một gold table duy nhất để tiếp tục huấn luyện.

## Chính sách phát triển sau Champion

1. Không dùng Gold40, Blind-v2, hoặc Heldout cũ để tune tiếp từng QID.
2. Candidate recall, MRR, coverage hay execution pass chỉ là diagnostic; không phải điều kiện để nộp.
3. Một challenger mới phải có hypothesis tổng quát, benchmark độc lập có provenance sạch, và kiểm chứng end-to-end trước full build.
4. Không dùng C1-R/C3 hoặc artifacts thử nghiệm để ghi đè Champion trong submission.
5. Luôn chạy `validate-submission` trước upload và kiểm tra OCR start-line trong `relevant_tables`.

## Cấu trúc repository

```text
configs/              Cấu hình runtime
data/                 Dữ liệu raw, corpus, index và benchmark artifacts
docs/                 Submission contract, answering và tài liệu thiết kế
notebooks/            Notebook Colab/Kaggle phục vụ thí nghiệm, không phải production
outputs/              Traces, evaluations, predictions và submission ZIP
scripts/              Các script vận hành/audit
src/finpandas/        Package production
tests/                Unit, integration và regression tests
```

Tài liệu chi tiết: [submission contract](docs/submission.md), [answering](docs/answering.md), [coverage planning](docs/coverage_planning.md), [question profiler](docs/question_profiler.md).
