from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "qwen4b_colab_runner", ROOT / "scripts/run_qwen3_4b_retrieval_colab.py"
)
assert SPEC and SPEC.loader
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


def test_model_budget_is_below_competition_limit() -> None:
    budget = json.loads(
        (ROOT / "data/evaluation/qwen3_4b_retrieval_v1/model_budget_manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert budget["step1_unique_parameters_billion"] == 8
    assert budget["projected_system_unique_parameters_billion"] == 12
    assert budget["projected_system_unique_parameters_billion"] < 14
    assert budget["within_limit"] is True


def test_checkpoint_round_trip_and_checksum_rejection(tmp_path: Path) -> None:
    vectors = np.ones((2, RUNNER.EMBEDDING_DIMENSION), dtype=np.float32)
    RUNNER.save_checkpoint(tmp_path, 0, 0, ["a", "b"], vectors, "config")
    assert RUNNER.validate_checkpoint(tmp_path, 0, "config")
    embedding, _, _ = RUNNER.shard_paths(tmp_path, 0)
    with embedding.open("ab") as handle:
        handle.write(b"corrupt")
    assert not RUNNER.validate_checkpoint(tmp_path, 0, "config")


def test_checkpoint_rejects_non_finite_embeddings(tmp_path: Path) -> None:
    vectors = np.ones((1, RUNNER.EMBEDDING_DIMENSION), dtype=np.float32)
    vectors[0, 0] = np.nan
    RUNNER.save_checkpoint(tmp_path, 0, 0, ["a"], vectors, "config")
    assert not RUNNER.validate_checkpoint(tmp_path, 0, "config")


def test_checkpoint_merge_preserves_global_order(tmp_path: Path, monkeypatch) -> None:
    checkpoints = tmp_path / "checkpoints"
    embeddings = tmp_path / "embeddings"
    vectors = np.ones((2, RUNNER.EMBEDDING_DIMENSION), dtype=np.float32)
    RUNNER.save_checkpoint(checkpoints, 0, 0, ["a", "b"], vectors, "config")
    RUNNER.save_checkpoint(checkpoints, 1, 2, ["c"], vectors[:1], "config")
    monkeypatch.setattr(RUNNER, "EXPECTED_TABLES", 3)
    args = SimpleNamespace(
        checkpoints_dir=checkpoints,
        embeddings_dir=embeddings,
        shard_size=2,
    )
    result = RUNNER.validate_merged_checkpoints(args, "config")
    assert result["rows"] == result["unique_table_ids"] == 3
    assert json.loads((embeddings / "table_id_mapping.json").read_text()) == ["a", "b", "c"]


def test_bundle_contract_and_notebook_stages() -> None:
    bundle = (
        ROOT
        / "outputs/handoffs/qwen3_4b_retrieval_v1_colab/financial-text-to-pandas-colab"
    )
    manifest = json.loads((bundle / "input/input_manifest.json").read_text(encoding="utf-8"))
    assert manifest["table_count"] == 146_246
    assert manifest["authoritative_query_count"] == 124
    assert manifest["retrieval_evaluable_query_count"] == 112
    assert not manifest["cell_catalog_included"]
    assert not manifest["gold_answers_included"]
    notebook = json.loads((bundle / "phase3_step1_qwen4b_colab.ipynb").read_text(encoding="utf-8"))
    source = "".join("".join(cell.get("source", [])) for cell in notebook["cells"])
    for letter in "ABCDEFGHIJKLMNOP":
        assert f"# {letter} " in source or f"# {letter} ?" in source
    assert "Qwen3-Embedding-8B" not in source
    assert "Qwen3-Reranker-8B" not in source
