# Annotation workbench

The workbench turns each pending development question into a small review packet:

- `review.csv`: ranked candidates plus editable decision columns;
- `questions/qNNNN.md`: a readable card linking question and evidence;
- `tables/*.csv`: focused previews containing original row indices;
- `manifest.json`: schema, source digest, limits, counts, and review checksum.

Build a bundle without changing the annotation source:

```powershell
python -m finpandas build-annotation-workbench `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --index-database data/indexes/vifinqa_bm25/index.sqlite `
  --annotations data/development/retrieval_annotations.json `
  --output-root data/development/workbench_v1 `
  --candidate-top-k 5
```

Review `review.csv` in a spreadsheet. Set `decision` to `accept` for every relevant
table, `reject` for an irrelevant candidate, or `skip` when a question cannot be judged.
For an accepted table, `selected_rows` may contain original zero-based row indices such
as `4;8`. Blank rows remain pending. A correct table absent from the suggestions can be
added manually as a new CSV row with its stable table and report IDs.

Import decisions to a new annotation file:

```powershell
python -m finpandas apply-annotation-review `
  --data-root data/vifinqa `
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite `
  --annotations data/development/retrieval_annotations.json `
  --review data/development/workbench_v1/review.csv `
  --output data/development/retrieval_annotations_reviewed.json
```

Import never treats a suggestion as gold automatically. It checks decisions, question
text, report/table relationships, row existence, duplicates, and the source-question
digest before writing the reviewed annotation artifact.
