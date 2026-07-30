# Financial Table Retrieval & Text-to-Pandas

A modular Python project for retrieving financial tables from Vietnamese financial-report TXT files, generating reproducible Pandas queries, executing them safely, and returning grounded answers.

## Current milestone

**Milestone 1 — Repository and package scaffold**

The repository currently provides:

- a `src/`-based Python package;
- separate modules for parsing, retrieval, planning, execution, and evaluation;
- environment configurations;
- unit and integration test folders;
- Docker and continuous integration foundations;
- ignored directories for raw data, indexes, outputs, and model artifacts;
- a health-check command proving that the package installs correctly.

Domain models and component interfaces are intentionally reserved for Milestones 2 and 3.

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

Implement domain models for reports, tables, cells, query intent, retrieval candidates, program plans, execution results, and predictions.
