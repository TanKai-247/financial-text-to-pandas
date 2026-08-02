# Submission contract and local preflight

The dashboard requires one ZIP whose root contains exactly `submission.json` and a
`data/` directory of referenced CSV evidence. `finpandas.submission` models and validates
this contract before any limited leaderboard upload is used.

## Table identity

Every detected table receives an immutable zero-based `source_table_ordinal` when its
opening source table is encountered. Empty tables may be skipped as assets, but still
consume their ordinal so later identities do not shift.

The effective evaluator form is `REPORT|table_N`, where `N` is the one-based position used
by the extracted `table_N.csv` assets. Internally the parser retains a zero-based ordinal,
so serialization applies `N = ordinal + 1`. Although the dashboard prose shows `REPORT|N`,
the official evaluator's gold schema requires `doc_name|table_N` and computes table metrics
by exact string intersection without normalization. Submission validation follows the
evaluator because that is what determines the leaderboard score.

## Submission invariants

- records have unique IDs and exactly match all source questions;
- answers are finite numeric scalars;
- report and table references are non-empty, unique, and consistent;
- evidence variables are valid Python identifiers and unique per question;
- evidence paths are POSIX paths below `data/` with no traversal;
- the ZIP contains exactly the declared CSV files and one root `submission.json`;
- every Pandas query assigns its final scalar to `result`;
- queries execute in a restricted namespace and reproduce `answer` within tolerance.

The local grader checks packaging and reproducibility, not correctness against hidden gold
answers.

## API sketch

```python
from finpandas.submission import (
    SubmissionRecord,
    build_submission_archive,
    export_table_evidence,
    grade_submission_archive,
)

evidence = export_table_evidence(
    table,
    output_root="outputs/submission_build",
    question_id=question.id,
    variable="df1",
)
record = SubmissionRecord(
    id=question.id,
    question=question.text,
    answer=10.0,
    relevant_docs=(table.report_id,),
    relevant_tables=(table.identity.benchmark_reference,),
    evidence=(evidence,),
    pandas_query='result = float(df1["column_1"].iloc[0])',
)
archive = build_submission_archive(
    [record],
    evidence_root="outputs/submission_build",
    output_path="outputs/submissions/submission.zip",
    expected_questions=questions,
)
report = grade_submission_archive(
    str(archive), expected_questions=questions, tolerance=0.01
)
assert report.valid
```

## CLI preflight

```bash
python -m finpandas validate-submission outputs/submissions/submission.zip \
  --data-root data/vifinqa --tolerance 0.01
```

## Checkpointed full build

```bash
python -m finpandas build-submission --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --index-database data/indexes/vifinqa_bm25/index.sqlite \
  --build-root outputs/submission_build \
  --output-path outputs/submissions/submission.zip --resume
```

Each completed question is written to `records/` and `traces/` before the next question.
Rerunning with `--resume` validates the checkpoint evidence and deterministically rebuilds
the archive without repeating retrieval. Trace status distinguishes full plans, relaxed
links, grounded proxy lookups, and constant fallbacks; the current candidate contains no
constant fallback.
