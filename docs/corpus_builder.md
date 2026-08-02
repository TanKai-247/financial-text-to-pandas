# Persistent corpus builder

The corpus builder parses each ViFinQA report once and persists three linked
representations in `corpus.sqlite`:

1. **Raw:** compressed report text, exact inline table HTML, source paths, checksums,
   pages, lines, and character offsets.
2. **Wide:** each parsed table serialized with its original rectangular structure.
3. **Long:** one indexed record per cell with row/column coordinates, labels, raw and
   numeric values, unit, and detected period. Ordinary numbers use `numeric_value`;
   oversized OCR integers that cannot fit safely in a float are retained exactly in
   `numeric_text`.

External table references retain the one-based evaluator identity (`REPORT|table_N`). Each table also
has an internal SHA-256 fingerprint for detecting parser or content drift.

Tables and suspicious cells carry versioned quality flags. Numeric retrieval should use
only `retrieval_eligible = 1` tables and cells whose `quality_flags_json` is empty.

`tables.row_label_column` records the inferred semantic label column. A leading sequence
or code column remains intact in the wide table, while the long-cell representation uses
the descriptive column as `row_label`. This normalization metadata can be backfilled
without changing stable report or table identifiers.

```bash
python -m finpandas build-corpus \
  --data-root data/vifinqa \
  --output-root data/processed/vifinqa_corpus
```

Running the same command again resumes the build and skips reports whose source checksum
is unchanged. Changed reports are replaced in one transaction. A parser/schema/config
version mismatch is rejected so that incompatible corpus versions cannot be mixed.

The output directory contains:

```text
corpus.sqlite
manifest.json
```

`manifest.json` records versions, configuration and source hashes, run counts, corpus
counts, and the physical location of each logical representation.
