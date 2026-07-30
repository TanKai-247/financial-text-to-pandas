.PHONY: install test lint format typecheck check health clean tree

PYTHON ?= python

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check src tests

format:
	$(PYTHON) -m ruff format src tests

typecheck:
	$(PYTHON) -m mypy src

check: lint typecheck test

health:
	$(PYTHON) -m finpandas check

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for name in ('__pycache__','.pytest_cache','.mypy_cache','.ruff_cache') for p in pathlib.Path('.').rglob(name)]"

tree:
	$(PYTHON) scripts/show_tree.py
