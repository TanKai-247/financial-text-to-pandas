# Preprocessing Parity V1 — Implementation Matrix

| requirement | current implementation | status | risk | action taken |
|---|---|---|---|---|
| isolate each complete HTML table | `parse_inline_tables/TABLE_PATTERN` | KEEP | low | Verified source ordinal and provenance |
| normalize HTML text/entities/whitespace | `_TableHTMLParser` | KEEP | low | Retained raw HTML and normalized text |
| expand rowspan | `_expand_cells` | KEEP | medium | Synthetic coverage retained |
| expand colspan | `_expand_cells` | KEEP | medium | Synthetic coverage retained |
| rectangular aligned grid | `_expand_cells + DataFrame` | KEEP | low | Full-corpus shape validation added |
| stable table identity and source ordinal | `TableIdentity` | KEEP | low | Global/reference-corpus validation added |
| Vietnamese numeric parsing | `parse_vietnamese_number` | KEEP | low | Authoritative parser tests expanded |
| raw report and raw HTML preservation | `CorpusBuilder raw/wide/long` | KEEP | low | Checksums and source links audited |
| persistent structured representation | `tables.wide_json + cells` | KEEP | low | Wide data not duplicated |
| per-cell raw value preservation | `normalize_table_cells` | FIX | medium | Raw whitespace value separated from normalized text/value |
| multi-row header semantics | `build_column_paths` | FIX | high | Added column_path and stable flat label |
| row hierarchy/group propagation | `build_row_paths` | FIX | high | Added non-destructive row_path and group flags |
| unit normalization with provenance | `normalize_unit` | FIX | high | Added raw/canonical/currency/scale/source/confidence |
| statement type metadata | `detect_statement_type` | FIX | medium | Conservative title/context classification; unknown remains null |
| retrieval table serialization | `retrieval_table_text` | FIX | high | Added metadata and row/header hierarchy |
| table metadata contract | `table_catalog` | IMPLEMENT | high | Built linked metadata catalog without copying wide tables |
| numeric Cell Catalog | `cell_catalog` | IMPLEMENT | high | Deterministic numeric-cell records and IDs |
| metadata null-rate audit | `metadata_coverage_report` | IMPLEMENT | medium | Reports absent fields without fabrication |
| hierarchy integrity audit | `hierarchy_report` | IMPLEMENT | medium | Full-corpus path consistency checks |
| dual structured/retrieval representation | `corpus + compressed retrieval text` | IMPLEMENT | high | Synchronized by table_id and checksums |
