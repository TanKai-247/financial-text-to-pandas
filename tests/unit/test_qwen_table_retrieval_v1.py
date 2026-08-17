from __future__ import annotations

import json

import numpy as np
import pytest

from finpandas.retrieval.qwen_table_v1 import (
    QueryMetadata,
    TableMetadata,
    contract_hash,
    metadata_candidate_allowed,
    question_complete,
    retrieval_metrics,
    serialize_table_document,
    stable_top_k,
    validate_ranking,
)


def test_stable_table_serialization() -> None:
    source = "Company/Ticker: AAA\nYear: 2024\nRows:\n" + "\n".join(
        f"row {index} | value {index}" for index in range(100)
    )
    first = serialize_table_document(source)
    assert first == serialize_table_document(source)
    assert len(first.splitlines()) == 83
    assert "row 0" in first and "row 99" in first
    assert len(contract_hash()) == 64


def test_table_id_embedding_mapping_round_trip(tmp_path) -> None:
    ids = ["doc|table_0", "doc|table_1"]
    vectors = np.eye(2, dtype=np.float16)
    np.save(tmp_path / "table_embeddings_00000.npy", vectors)
    (tmp_path / "table_ids_00000.json").write_text(json.dumps(ids), encoding="utf-8")
    loaded = np.load(tmp_path / "table_embeddings_00000.npy")
    loaded_ids = json.loads((tmp_path / "table_ids_00000.json").read_text(encoding="utf-8"))
    assert loaded.shape[0] == len(loaded_ids) == 2
    assert loaded_ids == ids


def test_metadata_filter_is_recall_safe_for_explicit_multi_ticker() -> None:
    query = QueryMetadata(tickers=("AAA", "BBB"), years=(2024,), scope="consolidated")
    assert metadata_candidate_allowed(query, TableMetadata("a", "AAA", 2024, "consolidated"))
    assert metadata_candidate_allowed(query, TableMetadata("b", "BBB", 2020, "separate"))
    assert not metadata_candidate_allowed(query, TableMetadata("c", "CCC", 2024, "consolidated"))
    assert metadata_candidate_allowed(QueryMetadata(), TableMetadata("c", "CCC", 2024, None))


def test_query_ranking_is_deterministic_and_top_k_ordered() -> None:
    values = [("b", 0.5), ("a", 0.5), ("c", 0.7)]
    expected = [("c", 0.7), ("a", 0.5)]
    assert stable_top_k(values, 2) == expected
    assert stable_top_k(reversed(values), 2) == expected


def test_no_duplicate_table_ids_in_candidate_list() -> None:
    with pytest.raises(ValueError, match="duplicate"):
        validate_ranking(["a", "a"])
    validate_ranking(["a", "b"], maximum=2)


def test_top_k_limit_is_enforced() -> None:
    with pytest.raises(ValueError, match="maximum"):
        validate_ranking(["a", "b", "c"], maximum=2)


def test_reranker_mapping_stability() -> None:
    scored = [("table_b", 0.2), ("table_a", 0.2), ("table_c", 0.9)]
    assert [item[0] for item in stable_top_k(scored, 3)] == ["table_c", "table_a", "table_b"]


def test_required_table_complete_coverage_metric() -> None:
    assert question_complete([["a", "a_alt"], ["b"]], ["a_alt", "b"], 2)
    assert not question_complete([["a"], ["b"]], ["a"], 2)


def test_single_and_multi_table_metrics() -> None:
    rows = [
        {"required_table_groups": [["a"]], "rank": ["a", "x"]},
        {"required_table_groups": [["b"], ["c"]], "rank": ["b", "x", "c"]},
    ]
    result = retrieval_metrics(rows, "rank", (1, 3))
    assert result["recall_at_1"] == pytest.approx(2 / 3)
    assert result["complete_coverage_at_1"] == pytest.approx(1 / 2)
    assert result["recall_at_3"] == 1.0
    assert result["complete_coverage_at_3"] == 1.0


def test_index_reload_reproducibility(tmp_path) -> None:
    vectors = np.asarray([[1.0, 0.0], [0.0, 1.0], [0.8, 0.2]], dtype=np.float16)
    path = tmp_path / "index.npy"
    np.save(path, vectors)
    query = np.asarray([1.0, 0.0], dtype=np.float32)
    first = np.asarray(np.load(path, mmap_mode="r"), dtype=np.float32) @ query
    second = np.asarray(np.load(path, mmap_mode="r"), dtype=np.float32) @ query
    assert np.array_equal(first, second)
    assert stable_top_k(zip(("a", "b", "c"), first.tolist(), strict=True), 3) == stable_top_k(
        zip(("a", "b", "c"), second.tolist(), strict=True), 3
    )
