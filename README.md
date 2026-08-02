# Financial Table Retrieval & Text-to-Pandas

A modular Python project for retrieving financial tables from Vietnamese financial-report TXT files, generating reproducible Pandas queries, executing them safely, and returning grounded answers.

## Current milestone

**ViFinQA deterministic retrieval baseline**

The repository can read the public `AIGuruTinix/ViFinQA` layout, derive report metadata
from paths, split OCR pages, convert inline HTML tables to DataFrames, retain page/line
provenance, parse basic Vietnamese question intent, normalize common financial number
formats, and retrieve tables with an in-memory BM25 baseline.

Answer generation and benchmark evaluation are not implemented yet. The public dataset
contains questions and OCR reports, but no answers, gold evidence, executable programs,
or normalized table CSVs.

## Requirements

- Python 3.11 or 3.12
- Git
- Docker is optional

## Local setup

### Cross-platform

```bash
python scripts/bootstrap.py
python -m finpandas check
```

## ViFinQA data

Place the public release at `data/vifinqa` (or pass a different path):

```text
data/vifinqa/
├── code_stock.csv
├── questions/questions.jsonl
└── financial_statements/TICKER/YEAR/DOCUMENT/DOCUMENT_extracted.txt
```

Validate the corpus and run the retrieval baseline:

```bash
python -m finpandas catalog --data-root data/vifinqa
python -m finpandas profile-questions --data-root data/vifinqa \
  --output outputs/profiles/questions.json
python -m finpandas build-corpus --data-root data/vifinqa \
  --output-root data/processed/vifinqa_corpus
python -m finpandas audit-corpus \
  --database data/processed/vifinqa_corpus/corpus.sqlite \
  --output outputs/audits/corpus.json
python -m finpandas build-bm25-index \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --output-root data/indexes/vifinqa_bm25
python -m finpandas retrieve-corpus --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --index-database data/indexes/vifinqa_bm25/index.sqlite --question-id 1
python -m finpandas create-dev-set --data-root data/vifinqa \
  --output data/development/retrieval_annotations.json --sample-size 150 --seed 17
python -m finpandas validate-dev-set --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --annotations data/development/retrieval_annotations.json
python -m finpandas build-annotation-workbench --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --index-database data/indexes/vifinqa_bm25/index.sqlite \
  --annotations data/development/retrieval_annotations.json \
  --output-root data/development/workbench_v1
python -m finpandas serve-annotation-workbench \
  --bundle-root data/development/workbench_v1 --port 8765
python -m finpandas parse-report path/to/DOCUMENT_extracted.txt
python -m finpandas retrieve --data-root data/vifinqa --question-id 1 --top-k 10
python -m finpandas answer-lookup --data-root data/vifinqa --question-id 1
python -m finpandas answer-planned --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --index-database data/indexes/vifinqa_bm25/index.sqlite --question-id 848
python -m finpandas build-submission --data-root data/vifinqa \
  --corpus-database data/processed/vifinqa_corpus/corpus.sqlite \
  --index-database data/indexes/vifinqa_bm25/index.sqlite \
  --build-root outputs/submission_build \
  --output-path outputs/submissions/submission.zip --resume
python -m finpandas validate-submission outputs/submissions/submission.zip \
  --data-root data/vifinqa
```

See [docs/submission.md](docs/submission.md) for the dashboard JSON/ZIP contract,
evidence export API, table-reference policy, and local preflight guarantees.
See [docs/answering.md](docs/answering.md) for schema linking, supported financial
operations, compiler guarantees, and current limitations.
See [docs/coverage_planning.md](docs/coverage_planning.md) for per-entity/year evidence
quotas, adjacent-table completion, multi-table linking, and calculation planning.
See [docs/annotation_workbench.md](docs/annotation_workbench.md) for evidence-assisted
human review and safe annotation import.
See [docs/annotation_web_ui.md](docs/annotation_web_ui.md) for the loopback-only local
review interface.
See [docs/question_profiler.md](docs/question_profiler.md) for the deterministic
question-profile artifact and interpretation of routing flags.
See [docs/parser_hardening.md](docs/parser_hardening.md) for malformed-span repair,
quality flags, and numeric retrieval eligibility.

### Make

```bash
make install
make health
make check
```

### Windows PowerShell without Make

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m finpandas check
python -m pytest
```

## Docker

```bash
docker compose build
docker compose run --rm finpandas
```

## Repository layout

```text
configs/              Runtime configuration
data/                 Raw, interim, processed, indexed, and benchmark data
docs/                 Architecture and development documentation
notebooks/            Exploratory analysis only
outputs/              Traces, evaluations, predictions, and submissions
scripts/              Cross-platform operational commands
src/finpandas/        Production package
tests/                Unit, integration, regression, and fixture tests
docker/               Container definition
```

## Design rules

1. Preserve the original TXT text and source line positions.
2. Keep dataset-specific parsing behind adapters.
3. Do not place production logic in notebooks.
4. Do not let an LLM execute arbitrary Python directly.
5. Make each prediction reproducible and traceable.
6. Keep raw competition files, indexes, outputs, and model weights out of Git.

## Next milestone

Persist normalized tables and row chunks, add retrieval evaluation when labels are
available, then implement schema linking and constrained program execution.
