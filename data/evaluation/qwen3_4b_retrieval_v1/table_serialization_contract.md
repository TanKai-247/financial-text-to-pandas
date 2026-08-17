# Qwen3-4B Table Retrieval Serialization Contract v1

- Source: frozen Step-0 `table_catalog.retrieval_text_zlib`.
- Metadata retained: company/ticker, fiscal year, scope, statement type, unit/currency,
  title, section context, column hierarchy, and row hierarchy.
- Row projection: all rows through 80 rows; longer tables use deterministic evenly-spaced
  sampling including the first and final rows.
- Each retained row is capped at 500 characters after whitespace normalization.
- Query format: `Instruct: Given a Vietnamese numerical financial question, retrieve every financial-statement table required to answer it.
Query: {question}`.
- Table IDs are mapping keys and are not embedded as the only document content.
- Contract SHA256: `1a213211e058f6249f221e77819bc918c92174b9f72dbf94a8c677b8fe5ff11e`.
