# Project status — 2026-08-17

## Production baseline

- Frozen Champion commit: `c5c1d3c077ae196da082a48ae16dd166fa8e0991`.
- Leaderboard score: **0.253**.
- Full submission: `outputs/submissions/gold40_patch7_full_1012.zip` (local only).
- Champion build passed 1.012/1.012 structural validation with finite answers and no
  missing evidence.

The Champion remains the only approved production submission. No Phase-3 challenger has
passed an end-to-end deployment gate.

## Phase 1–2 conclusion

The repository implemented submission contracts, stable table identity, evidence export,
local grading, schema linking, constrained Pandas compilation, persistent corpus/indexing,
batch execution and several planner/graph/parser experiments.

Important result: better candidate recall did not reliably improve final answers. Dense
retrieval, pretrained reranking, typed planner, semantic graph/parser and constrained
synthesis therefore remain rejected R&D rather than production defaults.

## Phase 3 Step 0 — complete

- 1.973 source documents.
- 146.246 stable tables.
- 3.006.261 unique cells.
- Rectangular tables, source links, raw values, hierarchy paths and numeric contracts pass.
- Cell Catalog SHA-256:
  `c3ee25a6d47f28f7027b70d75b9f5d46199c2a4d8dc1e6d8a2fb96a454418aeb`.

Normalized semantics now include multi-row column paths, row hierarchy, statement type,
raw/canonical units, currency, scale and source references.

## Phase 3 Step 1 — running

- `Qwen/Qwen3-Embedding-4B` for dense table retrieval.
- `Qwen/Qwen3-Reranker-4B` for cross-encoder reranking.
- 8B Step-1 unique parameters; 12B projected system budget with future 4B solver.
- 124 authoritative QIDs; 112 retrieval-evaluable.
- 354 required Gold table groups.

GPU encoding is resumable and checksummed by shard on Colab/Kaggle. Step 1 is **PENDING**
until complete artifacts are ingested and the frozen retrieval report passes locally.

## Next gates

1. Complete and ingest Qwen3-4B retrieval artifacts.
2. Freeze retrieval report without tuning on sealed held-out labels.
3. Build row/cell grounding.
4. Add adaptive solver and independent verifier behind Champion fallback.
5. Require end-to-end held-out gains before scanning/building all 1.012 questions.
6. Validate a challenger ZIP before any leaderboard upload.

Generated data, model weights, embeddings, checkpoints, private annotations and submissions
are intentionally excluded from Git.
