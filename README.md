# Financial Text-to-Pandas

Hệ thống QA số liệu tài chính tiếng Việt trên báo cáo OCR, theo hướng **evidence-first**: truy hồi bảng, liên kết bằng chứng, tạo `CalculationPlan`, sinh Pandas có thể tái thực thi, rồi đóng gói submission ViFinQA.

## Trạng thái cuối cuộc thi

| Mục | Kết quả đã xác nhận |
| --- | --- |
| Champion production commit | `c5c1d3c077ae196da082a48ae16dd166fa8e0991` |
| Leaderboard Execution Accuracy | **0.2530** |
| Leaderboard Answer Accuracy | **0.2530** |
| Tables F2-macro | 0.2970 |
| Docs F2-macro | 0.7251 |
| Submission lịch sử | `outputs/submissions/gold40_patch7_full_1012.zip` |
| SHA-256 submission lịch sử | `BA5EB4C31A99D5F305591F86097AD55E9EAB6FE95116C00E26B6CDBA08EBDE12` |

**Kết luận:** Champion là submission duy nhất có điểm leaderboard được xác nhận. Không có challenger sau đó được chứng minh tốt hơn end-to-end; các branch nghiên cứu đều đóng, không phải production mặc định.

> Lưu ý provenance: ID nội bộ dùng `<report_id>|table_N`. Submission của BTC yêu cầu `relevant_tables` ở dạng `<report_id>|<OCR_start_line>`. Mọi submission mới phải map qua OCR start line authoritative; không suy diễn `table_N` thành số dòng OCR.

## Pipeline Champion

```text
Question
  -> corpus normalized + BM25 hierarchical retrieval
  -> schema/evidence linking
  -> CalculationPlan có ràng buộc
  -> Pandas compiler
  -> sandbox execution
  -> evidence exporter + submission validator
```

Nguyên tắc:

- Chỉ dùng CSV evidence thật trong thư mục `data/` của ZIP.
- `pandas_query` phải tái thực thi được và gán `result = ...`.
- `csv_path` là đường dẫn tương đối bắt đầu bằng `data/`.
- Nếu một nhánh mở rộng vi phạm provenance, type, period hoặc execution invariant, phải fallback Champion thay vì đoán.

## Định dạng submission BTC

```text
submission.zip
├── submission.json
└── data/
    └── *.csv
```

Một record tối thiểu:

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

Kiểm tra trước upload:

```powershell
python -m finpandas validate-submission `
  outputs/submissions/submission.zip `
  --data-root data/vifinqa `
  --tolerance 0.01
```

## Hành trình và phương pháp

Chi tiết đầy đủ, gồm các gate và kết quả thất bại/đóng nhánh, ở [FINAL_PROJECT_HANDOFF_VI.md](docs/FINAL_PROJECT_HANDOFF_VI.md).

Tóm tắt các pha:

| Pha | Cách làm | Kết quả / bài học |
| --- | --- | --- |
| Foundation + Patch-7 | Corpus ba lớp, BM25, schema linker, deterministic Pandas compiler, evidence exporter, local grader | Tạo Champion 0.253 |
| Dense / Qwen retrieval | Qwen3-Embedding-4B cho 146.246 bảng, decomposition, fusion/triple union, reranker | Retrieval coverage tăng không đồng nghĩa final answer tăng |
| Planner / Graph / Program | Typed IR, graph compiler, semantic parser, constrained synthesis | Một vài gain dev nhưng không generalize thành challenger an toàn |
| Cell grounding | Cell Catalog, BGE cell-ranker supervision, canonical compiler + fallback | C1/C3 làm leaderboard giảm; không dùng override cell mặc định |
| LLM PoT / multi-window | Qwen3-8B chỉ sinh typed program từ evidence context có provenance | Coverage context/cell không đủ; không có complementarity |
| Table retrieval pilot | R4-D0 blind, human-verified pilot | Duplicate disclosure/provenance làm table gold không đủ sạch để train/rank |
| Route consensus / replay | R5 independent-route consensus và R6 frozen-plan replay | Không có population mạnh, độc lập và khác Champion để sửa an toàn |

## Assets còn giá trị cho nghiên cứu sau này

- Corpus normalized, SQLite metadata/cell catalog và mapping provenance OCR.
- BM25 index và frozen Triple Union (BM25 + Qwen dense historical + decomposed Qwen) cho audit; không tự động là production.
- Embeddings Qwen3-Embedding-4B của 146.246 bảng đã được tạo bằng GPU; không cần encode lại chỉ để audit retrieval.
- Canonical plan/compiler/executor, validation submission, và các data contracts trong `docs/`.

Các artifact lớn, evaluation labels, checkpoint và output experiment không được version-control để tránh đẩy dữ liệu riêng tư/generated lên GitHub.

## Thiết lập local

Yêu cầu Python 3.11 hoặc 3.12 và dữ liệu ViFinQA tại `data/vifinqa`.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m finpandas check
python -m pytest
```

Tạo corpus/index khi chưa có:

```powershell
python -m finpandas build-corpus `
  --data-root data/vifinqa `
  --output-root data/processed/vifinqa_corpus

python -m finpandas build-bm25-index `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --output-root data/indexes/vifinqa_bm25
```

## Cấu trúc repository

```text
configs/              Cấu hình runtime
src/finpandas/        Package production
tests/                Unit, integration, regression tests
docs/                 Data/submission contracts và handoff cuối
scripts/              Scripts vận hành đã review
data/                 Chỉ skeleton công khai; raw data/artifacts là local
outputs/              Generated predictions, traces và ZIP (không đưa lên Git)
```

Tài liệu chính: [architecture](docs/architecture.md), [data contract](docs/data_contract.md), [submission contract](docs/submission.md), [final handoff](docs/FINAL_PROJECT_HANDOFF_VI.md).
