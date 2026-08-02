# Architecture

The system is organized as a sequence of replaceable modules:

1. TXT ingestion
2. Document and table parsing
3. Financial normalization
4. Structured storage and indexing
5. Query understanding
6. Hierarchical retrieval
7. Schema linking
8. Program planning
9. Pandas compilation and execution
10. Validation, provenance, and evaluation

Every module communicates through domain contracts. Dataset-specific details must remain inside ingestion, parsing, normalization, and storage adapters.

## Implemented baseline

The ViFinQA adapter implements stages 1-3 and an in-memory lexical version of stages 4-6.
Report filtering uses ticker, year, and scope before parsing. For a requested year, both
that year's report and the following year's report are considered because annual
statements commonly contain a comparative prior-year column.

Submission contracts, evidence export, restricted query replay, deterministic ZIP
packaging, and local structural grading are implemented. The remaining production path
is persistent indexing, multi-input plan construction, batch answer generation, and
gold/leaderboard evaluation. Deterministic schema linking and constrained compilation are
implemented for the single-cell lookup path; the compiler also accepts validated plans
for the supported arithmetic and financial-ratio operations.
