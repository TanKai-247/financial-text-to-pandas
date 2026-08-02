# Retrieval

The persistent baseline uses a separate SQLite FTS5 index with report, table, and row
layers. Metadata filters for ticker, fiscal year, and report scope are applied before
lexical ranking. Table and row BM25 scores are normalized and fused deterministically.

Only corpus tables marked `retrieval_eligible` are indexed. The index manifest binds it
to the corpus source digest, parser version, schema version, and retrieval configuration;
an incompatible index is rejected at load time.

This baseline is CPU-based. Dense embeddings and reranking are intentionally deferred
until lexical retrieval has measured evaluation data.
