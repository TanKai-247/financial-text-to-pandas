# Parser hardening and quality flags

The hardened parser preserves every source table ordinal while preventing malformed OCR
HTML spans from expanding into hundreds of synthetic rows. A `rowspan` or `colspan`
greater than 64 is treated as one cell span and recorded as `invalid_span_repaired`.

Every persisted table receives deterministic quality metadata:

- `quality_flags_json` explains structural, unit, numeric, or repair concerns;
- `retrieval_eligible` indicates whether the table is safe for numeric retrieval;
- `quality_version` makes policy migrations auditable.

Cells containing repeated percentages, abnormally long text, or oversized numeric values
also receive `quality_flags_json`. Raw text and HTML are never discarded. Retrieval can
exclude a flagged cell while evidence inspection can still return to the original source.

When upgrading an existing corpus, reports with malformed spans retain the old parser
version until rebuilt. Reports whose parser output is unaffected are migrated in place,
including quality classification and unit recovery from the preceding page context.

This stage is CPU and storage-I/O bound; a GPU does not improve it materially.
