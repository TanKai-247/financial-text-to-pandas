# Schema linking and constrained Pandas compilation

## Deterministic lookup path

`answer_lookup` now connects metadata-filtered retrieval to a numeric answer:

1. extract metric terms after removing company, ticker, period, unit, and question words;
2. rank row labels using exact phrase, token overlap, OCR-tolerant sequence similarity,
   nearby table context, and retrieval score;
3. link the requested year to the table's header rows;
4. reject non-numeric cells and low-confidence links;
5. infer the source unit from table context and header labels;
6. create a coordinate-bearing `CellReference`;
7. compile a validated `ProgramPlan` to restricted code;
8. replay the code in the submission sandbox.

```bash
python -m finpandas answer-lookup --data-root data/vifinqa --question-id 1
```

The lookup path refuses questions classified as arithmetic operations. This prevents a
single-cell shortcut from silently answering a multi-step question.

## Compiler contract

The compiler reads only bound DataFrame cells via fixed `.iloc[row, column]` coordinates.
It normalizes common Vietnamese number notation, converts each monetary input to base VND,
performs the planned operation, converts to the requested output unit, and assigns a
numeric scalar to `result`.

Supported operations are lookup, difference, growth rate, ratio, sum, average, minimum,
maximum, ROE, ROA, debt-to-equity, and profit margin. Ranking and unknown operations are
rejected because they do not yet have an unambiguous scalar contract.

Automatic plan construction is available for direct multi-table scalar calculations via
the coverage-aware evidence planner. Nested screening, ranking, and chained financial
conditions are still rejected until a later reasoning planner can represent them without
guessing.

## Safety behavior

- monetary conversion is rejected when a source unit is unknown;
- a link below the configured confidence threshold is rejected;
- missing coordinates and unbound tables are rejected;
- generated programs contain no imports, file access, network access, dynamic evaluation,
  loops, or user-defined functions;
- the same sandbox used by the local submission grader executes the generated code.
