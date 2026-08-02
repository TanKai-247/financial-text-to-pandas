# Corpus-backed hierarchical BM25 retrieval

The lexical baseline is materialized once in a separate SQLite FTS5 database:

```text
question
  -> metadata-constrained report BM25
  -> table BM25 within selected reports
  -> row BM25 within selected tables
  -> deterministic table/row score fusion
```

The index consumes only tables with `retrieval_eligible = 1`. Row documents use the
inferred semantic label column, while table documents include report metadata, title,
nearby context, unit, and row labels. When column 0 is only an ordinal or code column
(`STT`, `Mã`, ...), normalization selects the next descriptive column instead. Text is
accent-folded into stable Vietnamese lexical tokens.

Index creation is atomic: it writes a temporary database, optimizes and integrity-checks
all FTS layers, then replaces the prior index. Its manifest records corpus source digest,
parser/schema/quality/normalization versions, retrieval configuration hash, and document
counts.

```bash
python -m finpandas build-bm25-index \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --output-root data/indexes/vifinqa_bm25
```

This implementation is CPU and disk-I/O bound and does not require a GPU.

The persistent index primarily provides reproducibility, quality filtering, and
corpus-wide search without reparsing source files. It does not guarantee lower latency
for an isolated question: searching all indexed rows can cost more than parsing a small,
already-correct candidate-report set. Reuse one `HierarchicalBM25Retriever` instance for
a batch and measure end-to-end latency on the development set before changing the index
layout.
