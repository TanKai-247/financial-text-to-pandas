# Financial Text-to-Pandas for ViFinQA

Hệ thống hỏi đáp số liệu tài chính tiếng Việt theo hướng **evidence-first**: truy xuất
bảng từ báo cáo tài chính, định vị bằng chứng, tạo phép tính có kiểm soát, thực thi bằng
Pandas và đóng gói submission có thể kiểm tra lại.

> Trạng thái ngày 2026-08-17: Champion Phase 1 đạt **0.253** trên leaderboard.
> Phase 3 đang xây retrieval mạnh hơn bằng Qwen3-Embedding-4B và
> Qwen3-Reranker-4B. GPU Step 1 chưa hoàn tất nên chưa có challenger mới được công nhận.

## Mốc ổn định

- Frozen Champion: commit `c5c1d3c077ae196da082a48ae16dd166fa8e0991`.
- Champion artifact: `outputs/submissions/gold40_patch7_full_1012.zip` (local only).
- Leaderboard Champion: `0.253`.
- Các nhánh Dense/Planner/Graph/Parser/Synthesis Phase 1–2 là lịch sử R&D, không phải
  production challenger.
- Phase 3 chỉ được deploy khi cải thiện **end-to-end final answer**, không chỉ Recall/MRR.

```text
ViFinQA reports
    -> integrity + preprocessing parity
    -> table retrieval (Qwen3-Embedding-4B)
    -> table reranking (Qwen3-Reranker-4B)
    -> row/cell grounding
    -> adaptive solver + independent verifier
    -> constrained Pandas execution
    -> validated submission ZIP
```

## Khả năng hiện có

- Đọc layout `AIGuruTinix/ViFinQA`; suy ra ticker, năm và scope từ path.
- Tách trang OCR, dựng bảng HTML, giữ source span và stable table identity.
- Chuẩn hóa số Việt Nam, đơn vị, multi-row header, row hierarchy và statement type mà
  không làm mất raw value.
- Corpus SQLite ba lớp, BM25 phân cấp, multi-table schema linking và evidence exporter.
- Constrained Pandas compiler, execution sandbox, local grader và submission validator.
- Batch build 1.012 câu có checkpoint/trace và ZIP đúng contract cuộc thi.
- Phase 3 Step 0: 1.973 tài liệu, 146.246 bảng và 3.006.261 cell records.
- Phase 3 Step 1A: 124 QID gán nhãn; 112 QID đủ điều kiện đánh giá retrieval với 354
  nhóm bảng Gold bắt buộc.

## Cài đặt

Yêu cầu Python 3.11 hoặc 3.12.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .[dev]
python -m finpandas check
```

Trên Linux/macOS, thay hai dòng đầu bằng:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

## Dữ liệu

```text
data/vifinqa/
├── code_stock.csv
├── questions/questions.jsonl
└── financial_statements/TICKER/YEAR/DOCUMENT/DOCUMENT_extracted.txt
```

Raw data, database, embeddings, checkpoint, model weights, outputs và submission ZIP đều
bị loại khỏi Git. Không commit dữ liệu cuộc thi hoặc annotation riêng.

## Pipeline Champion

```powershell
python -m finpandas build-corpus `
  --data-root data/vifinqa `
  --output-root data/processed/vifinqa_corpus

python -m finpandas build-bm25-index `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --output-root data/indexes/vifinqa_bm25

python -m finpandas build-submission `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --build-root outputs/submission_build `
  --output-path outputs/submissions/submission.zip `
  --minimum-link-score 0.55 `
  --no-resume

python -m finpandas validate-submission `
  outputs/submissions/submission.zip `
  --data-root data/vifinqa `
  --tolerance 0.01
```

Validation phải đạt 1.012 record/QID duy nhất, answer hữu hạn, Pandas query gán
`result = ...`, evidence path hợp lệ và không có internal error.

## Phase 3 Step 0 — Preprocessing parity

```powershell
python scripts/run_preprocessing_parity_v1.py --ruff-pass
```

Frozen Cell Catalog SHA-256:

```text
c3ee25a6d47f28f7027b70d75b9f5d46199c2a4d8dc1e6d8a2fb96a454418aeb
```

Manifest nhỏ nằm trong `data/evaluation/preprocessing_parity_v1/`; database lớn nằm
trong `data/processed/` và không được commit.

## Phase 3 Step 1 — Qwen3 table retrieval

```text
Qwen/Qwen3-Embedding-4B  -> table Top-K
Qwen/Qwen3-Reranker-4B   -> reranked Top-K
```

Hai model dùng 8B unique parameters; cộng 4B dự phòng cho solver tạo tổng dự kiến 12B,
dưới model-budget `<14B` của dự án.

### 1A. Chuẩn bị ở local

```powershell
python scripts/prepare_qwen3_4b_table_retrieval_v1.py
python scripts/export_qwen3_4b_retrieval_colab_bundle.py
python scripts/export_qwen3_4b_retrieval_kaggle_bundle.py
```

GPU input chỉ có serialization của 146.246 bảng, table-ID mapping, metadata và evaluation
queries. Cell database 2.83 GB và Gold final answers không đi cùng bundle.

### 1B. GPU có resume

- Colab: `notebooks/phase3_step1_qwen4b_colab.ipynb`
- Kaggle T4 x2: `notebooks/phase3_step1_qwen4b_kaggle.ipynb`

Embedding lưu theo shard có checksum. Khi runtime ngắt, attach output/checkpoint cũ và
chạy lại với `--resume`; shard hoàn tất không bị encode lại. Không đổi model,
serialization contract, max length hoặc evaluator giữa các phiên.

### 1C. Ingest ở local

```powershell
python scripts/ingest_qwen3_4b_retrieval_v1.py `
  --bundle-root path/to/downloaded/gpu-output `
  --tests-passed 15 `
  --ruff-pass
```

Step 1 hiện **PENDING**. Chỉ report PASS sau khi hash, số QID, ranking depth và metrics
đều qua validator. Xem [hướng dẫn Phase 3 Step 1](docs/phase3_qwen4b_retrieval.md).

## Kiểm thử

```powershell
python -m pytest
python -m ruff check src/finpandas/preprocessing src/finpandas/retrieval/qwen_table_v1.py
python -m mypy src/finpandas/preprocessing src/finpandas/retrieval/qwen_table_v1.py
```

CI runs the full pytest suite and strict Ruff/Mypy checks on the maintained Phase-3
surface. Closed Phase-1/2 R&D modules retain known static-analysis debt and are not
bulk-edited because that could change the frozen Champion behavior.

Kiểm thử trọng tâm Phase 3:

```powershell
python -m pytest `
  tests/unit/test_preprocessing_parity_v1.py `
  tests/unit/test_qwen_table_retrieval_v1.py `
  tests/unit/test_qwen3_4b_retrieval_v1.py
```

## Cấu trúc

```text
configs/                 runtime configuration
data/evaluation/         small reproducible manifests/reports
docs/                    contracts and operations
notebooks/               GPU handoff, no production logic
scripts/                 build, audit, export and ingest
src/finpandas/           production package
tests/                   unit/integration/regression tests
outputs/                 local artifacts, always Git-ignored
```

## Quy tắc phát triển

1. Table/cell ID, provenance và unit semantics phải deterministic.
2. Gold/evaluation labels không được dùng trong inference.
3. Model không thực thi Python tùy ý; program phải qua validator/compiler.
4. Retrieval metric chỉ là diagnostic; deployment gate dựa trên final-answer accuracy.
5. Frozen evaluation không được patch theo QID.
6. Không build ZIP challenger khi gate trước chưa PASS.
7. Không commit raw data, database, embedding, checkpoint, model weight hoặc secret.

## Roadmap Phase 3

1. Hoàn tất Qwen3-4B table retrieval và frozen retrieval report.
2. Row/cell grounding.
3. Adaptive solver trong model budget.
4. Independent verifier và Champion fallback.
5. Sealed held-out end-to-end evaluation.
6. Fast impact scan 1.012 câu.
7. Full build, validation, ZIP và một leaderboard probe.
8. Chỉ fine-tune retriever/cell-ranker nếu phân tích end-to-end chứng minh cần thiết.

Tài liệu: [submission](docs/submission.md), [answering](docs/answering.md),
[coverage planning](docs/coverage_planning.md) và [project status](docs/project_status.md).
