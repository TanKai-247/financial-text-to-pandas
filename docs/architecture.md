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
