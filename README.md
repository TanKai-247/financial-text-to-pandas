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

## Lịch sử kết quả và thử nghiệm

| Mốc/thử nghiệm | Kết quả | Quyết định |
|---|---:|---|
| Submission trước Patch 7 | leaderboard khoảng `0.1719` | Baseline cũ |
| Frozen Patch 7 Champion | leaderboard **`0.253`** | Production Champion hiện tại |
| Metadata Dense v3 | candidate recall `52.60% -> 73.96%` | Recall tăng nhưng chưa tạo final-answer gain |
| Dense Rescue full 1.012 | chỉ `8/1.012` answers thay đổi; leaderboard vẫn `0.253` | Không deploy |
| Pretrained reranker shadow | không vượt runtime/quality gate | Không tích hợp |
| Reranker Mining v1/v2 | không vượt QC gate | Không fine-tune từ silver data chưa đủ sạch |
| Typed Planner v2.1 | Dev-v2 `17/44 -> 22/44`, gains 5, regressions 0 | Dev PASS nhưng Blind-v2 không tăng; không deploy |
| Planner v2.1 Fast Impact | `130/1.012` final answers thay đổi | Có quy mô tác động nhưng chưa chứng minh generalization |
| Graph/Parser/Synthesis | architecture gate FAIL; synthesis `17/44 -> 17/44` | Đóng nhánh rule-based Phase 1–2 |

Các số Dev/Blind/recall ở trên là benchmark nội bộ, **không phải điểm leaderboard**. Bài học
chính là retrieval metric hoặc số answer thay đổi không thể thay thế end-to-end answer accuracy.
Mọi challenger mới phải vượt held-out gate trước khi build full 1.012.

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

### Model budget

Giới hạn được tính theo **unique model parameters của toàn hệ thống**, không phải VRAM và
không cộng lại số lần một model được gọi.

| Vai trò | Model | Trạng thái | Ngân sách |
|---|---|---|---:|
| Table embedding | `Qwen/Qwen3-Embedding-4B` | Đang encode/checkpoint | 4B |
| Table reranking | `Qwen/Qwen3-Reranker-4B` | Chạy sau retrieval | 4B |
| Adaptive solver | Model tối đa 4B, chưa freeze | Dự kiến | tối đa 4B |
| **Tổng hệ thống dự kiến** |  |  | **tối đa 12B** |

```text
4B Embedding + 4B Reranker + tối đa 4B Solver = tối đa 12B
12B < 14B -> PASS model-budget contract
```

Step 1 hiện dùng 8B unique parameters. Phần 4B còn lại được giữ cho solver tương lai. Không
được tự đổi một model sang bản 8B nếu chưa tính lại manifest, vì cấu hình đó có thể vượt giới
hạn nghiêm ngặt `<14B`.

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

## Dự kiến và điều kiện để vượt Champion

Mục tiêu nghiên cứu của Phase 3 là vượt rõ Champion `0.253`; mốc tham vọng là `>0.50`.
Đây là **mục tiêu**, không phải dự báo hoặc cam kết. Việc hoàn tất Qwen embedding/reranking
không tự động bảo đảm leaderboard tăng nếu row/cell grounding và solver vẫn chọn sai toán hạng.

Chỉ đề xuất leaderboard probe khi tất cả điều kiện sau đạt:

1. Table retrieval/reranking vượt baseline trên evaluation set đã khóa.
2. Row/cell grounding cải thiện operand coverage, không chỉ table Top-K recall.
3. Sealed held-out final-answer accuracy tăng và execution errors không tăng.
4. Fast Impact Scan cho thấy thay đổi đủ rộng trên 1.012 câu.
5. Full build đạt 1.012 unique QID, toàn bộ answer hữu hạn, evidence hợp lệ và validation PASS.

Nếu retrieval tăng nhưng final answer không tăng, dự án sẽ quay lại grounding/solver thay vì
tiếp tục tiêu GPU hoặc nạp thêm submission lên leaderboard.

Tài liệu: [submission](docs/submission.md), [answering](docs/answering.md),
[coverage planning](docs/coverage_planning.md) và [project status](docs/project_status.md).
