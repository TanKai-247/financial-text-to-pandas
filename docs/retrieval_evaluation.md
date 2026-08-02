# Retrieval development set and evaluator

Create a deterministic sample across operation, company cardinality, period cardinality,
and report scope:

```powershell
python -m finpandas create-dev-set `
  --data-root data/vifinqa `
  --output data/development/retrieval_annotations.json `
  --sample-size 150 --seed 17
```

Each item starts as `pending`. An annotator changes it to `annotated` only after filling
at least one stable `relevant_report_ids` and `relevant_table_ids`. `relevant_rows` is
optional, so row metrics use their own denominator. Use `skipped` for ambiguous or invalid
questions and explain why in `notes`.

Validate all IDs against the current corpus before evaluation:

```powershell
python -m finpandas validate-dev-set `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --annotations data/development/retrieval_annotations.json
```

Run the persistent retriever once per annotated question and export Recall@K, MRR,
latency, and table-level failures:

```powershell
python -m finpandas evaluate-retrieval `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --annotations data/development/retrieval_annotations.json `
  --output data/development/bm25_evaluation.json
```

This workflow is CPU-only. GPU experiments should begin only after these labels establish
a reproducible lexical baseline and a fixed comparison set.

Recall@K is the fraction of all relevant IDs present in the first K results, averaged
over questions. MRR uses the rank of the first relevant result. Questions without row
labels are excluded only from row metrics; the evaluator refuses to run when every item
is still `pending` or `skipped`.
