# Question profiler

The question profiler analyzes the ViFinQA question file without parsing financial
reports. It produces a deterministic JSON artifact for routing analysis, development-set
sampling, and coverage reporting.

## Run

```bash
python -m finpandas profile-questions \
  --data-root data/vifinqa \
  --output outputs/profiles/questions.json
```

The output contains corpus-level counts and one record per question with:

- mentioned tickers and reporting periods;
- inferred operation and report scope;
- requested output unit and metric terms;
- flags for missing or multiple entities/periods, selection operations, and financial
  formulas whose definition must be verified.

Operation and entity fields are deterministic routing hints, not gold labels. In
particular, `multi_company` means that multiple companies are mentioned; one may be a
counterparty rather than a report that must be retrieved. `missing_ticker` is retained
for questions that use an unresolved alias or intentionally omit the company universe,
so downstream stages can route them for alias resolution or manual inspection instead
of guessing.

The JSON has no build timestamp, and questions and summary keys are sorted. Identical
inputs therefore produce identical bytes.
