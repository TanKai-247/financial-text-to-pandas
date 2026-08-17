# Phase 3 Step 1 — Qwen3-4B table retrieval

## Purpose

Step 1 builds a frozen two-stage table-retrieval pipeline. It does not change the Champion
production path and does not claim an answer-accuracy gain.

```text
question + metadata
    -> Qwen3-Embedding-4B exact-cosine retrieval
    -> top candidates
    -> Qwen3-Reranker-4B
    -> ranked tables for downstream cell grounding
```

## Frozen contracts

- Table universe: 146.246 Step-0 normalized tables.
- Evaluation: 124 authoritative QIDs; 112 retrieval-evaluable.
- Required Gold table groups: 354.
- Gold answers and Cell Catalog are not present in GPU input.
- Model IDs, serialization and evaluator are fixed during the run.
- Model budget: 8B Step 1; 12B projected system; strict limit `<14B`.

## Local preparation

```powershell
python scripts/prepare_qwen3_4b_table_retrieval_v1.py
python scripts/export_qwen3_4b_retrieval_colab_bundle.py
python scripts/export_qwen3_4b_retrieval_kaggle_bundle.py
```

Generated handoff bundles are stored under `outputs/handoffs/` and ignored by Git.

## GPU execution and resume

Use one notebook:

- `notebooks/phase3_step1_qwen4b_colab.ipynb`
- `notebooks/phase3_step1_qwen4b_kaggle.ipynb`

Every complete shard has an embedding array, matching table-ID file and checksum metadata.
Resume validates all elements before skipping it. A partial `.tmp` is not a checkpoint.

For a new Kaggle session:

1. Attach the frozen input bundle.
2. Attach prior Notebook Output when resuming.
3. Enable GPU T4 x2 and Internet only when model download is required.
4. Run preflight and confirm table count/model budget.
5. Run embedding with resume and publish output before the session ends.
6. Continue retrieval/reranking after every shard passes checksum validation.

Kaggle may expose uploaded `.jsonl.gz` as decompressed `.jsonl`; the notebook preflight
resolves the attached input layout before starting the worker.

## Required GPU outputs

```text
table embedding shards + table ID shards
retrieval index/config
qwen_top*.jsonl
reranked_top*.jsonl
colab_run_config.json
hash_manifest.json
```

Model weights do not need to return to the repository.

## Local ingestion

```powershell
python scripts/ingest_qwen3_4b_retrieval_v1.py `
  --bundle-root path/to/downloaded/gpu-output `
  --tests-passed 15 `
  --ruff-pass
```

Ingestion rejects missing files, hash mismatches, duplicate QIDs, wrong ranking depth,
changed model-budget contracts and leaked Gold answers. Retrieval metrics remain diagnostic;
a downstream challenger still needs end-to-end answer gates.

## Non-goals

- No cell grounding or answer generation in Step 1.
- No production default replacement.
- No full 1.012 build or leaderboard upload from retrieval metrics alone.
