# Coverage-aware evidence and calculation planning

The persistent answering path plans evidence before ranking individual tables. A question
is decomposed into required `(ticker, year, scope, metric)` slots. Every slot receives its
own report and table quota, so a globally strong company or year cannot starve the
remaining operands.

## Evidence behavior

- Metric aliases normalize common statements, ownership disclosures, and notes.
- The requested report year and its following comparison report are searched.
- Primary statements receive a prior only for statement-level metrics.
- Neighbouring tables are added for split statements and continuation pages.
- Raw HTML accidentally present in OCR context is excluded from scoring.
- Unknown-scope multi-input plans use one consistent scope instead of mixing separate and
  consolidated values.

## Multi-table linking

Each evidence slot is linked independently. The linker understands explicit year columns,
opening balances from the next report, current/prior headers, row-level periods in
roll-forward tables, parent sections for generic rows, percentage cells, financial dash
markers, inherited units, and non-value columns such as `Mã số` and `Thuyết minh`.

The calculation planner builds compiler-ready direct plans for lookup, difference, growth
rate, ratio, sum, average, minimum, maximum, ROE, ROA, debt-to-equity, and profit margin.
It rejects missing, repeated, low-confidence, or ambiguous operands. Nested
screening/ranking questions remain outside this direct path.

## Commands

```powershell
python -m finpandas answer-planned `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --question-id 848

python -m finpandas evaluate-coverage `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --annotations data/development/retrieval_annotations_pilot.json `
  --output data/development/coverage_evaluation_pilot.json
```

On the 20-question reviewed pilot, the current result is report recall 1.000, table recall
1.000, row recall 0.900, and 20/20 compiler-ready direct plans. This sample is a regression
gate, not a final estimate of hidden-test accuracy.
