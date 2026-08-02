# Corpus inspection and parsing benchmark

The corpus audit is a read-only, deterministic benchmark over `corpus.sqlite`. It checks:

- raw `<table>` starts and complete HTML table blocks versus persisted tables;
- missing ordinals, unclosed tables, zero-table reports, and source offsets;
- table/report shape distributions, tiny tables, header cells, and merged headers;
- numeric density, blank cells, period coverage, missing units, and oversized OCR numbers;
- exact duplicate wide-table content.
- versioned quality flags, retrieval eligibility, and suspicious cell counts.

```bash
python -m finpandas audit-corpus \
  --database data/processed/vifinqa_corpus/corpus.sqlite \
  --output outputs/audits/corpus.json \
  --reference-table-count 143815
```

The optional reference count is reported only as a comparison. It is not treated as a
gold count because a companion corpus may use a different dataset or filtering policy.
Each anomaly category includes bounded example records so parser changes can be reviewed
against actual source tables.

This stage is CPU and storage-I/O bound and does not benefit materially from a GPU.
