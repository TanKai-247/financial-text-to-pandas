# Project status

## Completed

- Python package using the `src/` layout
- Modular directories for the complete competition pipeline
- Base, development, evaluation, submission, parsing, and retrieval configs
- Cross-platform bootstrap script
- Make targets for installation, checks, and health verification
- Dockerfile and Docker Compose service
- GitHub Actions continuous integration workflow
- Initial unit and integration tests
- Data and output directories protected by `.gitignore`
- ViFinQA dataset catalog, question loader, and company mapping
- Path-derived ticker, fiscal year, and consolidated/separate/aggregated scope
- OCR page splitting and inline HTML table reconstruction with provenance
- Vietnamese number normalization and rule-based query intent hints
- Metadata-prefiltered BM25 table retrieval baseline
- CLI commands: `catalog`, `parse-report`, and `retrieve`
- Stable table identity with dashboard and companion-repository serializers
- Strict submission records and cross-field validation
- Evidence CSV export and deterministic submission ZIP packaging
- Restricted Pandas replay and local submission preflight CLI
- Deterministic metric-row, period-column, numeric-value, and unit schema linking
- Coordinate-bound constrained Pandas compiler for scalar financial operations
- End-to-end single-cell lookup answering CLI with confidence rejection
- Deterministic question profiler with routing summaries and per-question JSON output
- Resumable SQLite corpus builder with linked raw, wide-table, and long-cell layers
- Deterministic corpus audit for parser coverage, structure, values, and duplicates
- Parser hardening, selective report migration, and versioned table/cell quality flags
- Persistent hierarchical report/table/row BM25 retrieval using SQLite FTS5
- Versioned, profile-stratified development annotation contract and corpus-ID validator
- Hierarchical retrieval Recall@K/MRR/latency evaluator with failure export
- Evidence-assisted annotation workbench with explicit review-decision import
- Loopback-only annotation web UI with atomic saves and append-only review history
- Coverage-aware evidence slots with per-ticker/per-year quotas and adjacent-table expansion
- Multi-table schema linking with hierarchical row context, period roles, and unit inheritance
- Compiler-ready direct calculation planning and persistent `answer-planned` pipeline
- Coverage evaluator for full report/table/row obligations and plan readiness
- Checkpointed 1,012-question batch runner with persistent per-question trace artifacts
- Stable rejection taxonomy and grounded proxy fallback for unsupported complex plans
- First complete deterministic submission candidate with 2,074 evidence CSV files

## Validation result

- Editable package installation: passed
- Python compilation check: passed
- Test suite: 64 passed
- CLI health check: passed
- Candidate archive local preflight: 1,012/1,012 passed

## Current candidate (v4 evaluator IDs)

- Archive: `outputs/submissions/submission_v4_evaluator_ids.zip`
- SHA-256: `95BAEF7E00BFFE8689B44D8F5BB19A206E82DECF4808F4950B62A0C84F2DA748`
- Planned: 772; relaxed confidence: 58; grounded proxy lookup: 182
- All 2,074 table references use the official evaluator's one-based `REPORT|table_N` form
- Structural/replay validation: passed; hidden answer accuracy requires dashboard feedback

## Next milestone

Upload v4 to test the evaluator-ID correction, preserve the returned component scores,
then prioritize the 182 proxy questions and 58 low-confidence links using that feedback.
