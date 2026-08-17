"""T4-safe checkpointed Qwen3-4B table retrieval and reranking runner."""

from __future__ import annotations

import argparse
import gc
import gzip
import hashlib
import json
import os
import time
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np

EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-4B"
RERANKER_MODEL = "Qwen/Qwen3-Reranker-4B"
TASK_INSTRUCTION = (
    "Given a Vietnamese numerical financial question, retrieve every financial-statement "
    "table required to answer it."
)
EXPECTED_TABLES = 146_246
EXPECTED_EVALUABLE = 112
EMBEDDING_DIMENSION = 2560


def read_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"invalid JSONL at {path}:{line_number}") from error


def atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_hash(payload: Any) -> str:
    value = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def gpu_preflight() -> dict[str, Any]:
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable; CPU fallback is forbidden")
    properties = torch.cuda.get_device_properties(0)
    memory_gib = properties.total_memory / 1024**3
    if memory_gib < 14.0:
        raise RuntimeError(
            f"{properties.name} exposes only {memory_gib:.1f} GiB; a 16-GB T4-class GPU is required"
        )
    return {
        "device": properties.name,
        "total_memory_gib": memory_gib,
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
    }


def load_embedding_model(cache_dir: Path, maximum_length: int) -> Any:
    import torch
    from sentence_transformers import SentenceTransformer

    torch.manual_seed(0)
    torch.cuda.manual_seed_all(0)
    model = SentenceTransformer(
        EMBEDDING_MODEL,
        device="cuda",
        cache_folder=str(cache_dir),
        trust_remote_code=True,
        model_kwargs={"torch_dtype": torch.float16},
        tokenizer_kwargs={"padding_side": "left"},
    )
    model.max_seq_length = maximum_length
    model.eval()
    return model


def encode_once(model: Any, texts: list[str], batch_size: int) -> np.ndarray:
    import torch

    with torch.inference_mode():
        values = model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
    result = np.asarray(values, dtype=np.float32)
    if result.ndim != 2 or result.shape[1] != EMBEDDING_DIMENSION:
        raise RuntimeError(f"unexpected embedding shape: {result.shape}")
    if not np.isfinite(result).all():
        raise RuntimeError("embedding output contains NaN or Infinity")
    return result


def encode_with_batch_fallback(
    model: Any, texts: list[str], requested_batch: int
) -> tuple[np.ndarray, int]:
    import torch

    batch_size = max(1, requested_batch)
    while True:
        try:
            return encode_once(model, texts, batch_size), batch_size
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            if batch_size == 1:
                raise RuntimeError(
                    "FP16 batch=1 OOM. Restart the embedding stage with --max-length 1536; "
                    "do not silently mix sequence-length contracts."
                ) from None
            batch_size = max(1, batch_size // 2)
            print(f"CUDA OOM: retrying embedding with batch_size={batch_size}", flush=True)


def embedding_config(args: argparse.Namespace, input_manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        "model_id": EMBEDDING_MODEL,
        "input_documents_sha256": input_manifest["files"]["table_documents.jsonl.gz"],
        "serialization_contract_sha256": input_manifest["serialization_contract_sha256"],
        "dimension": EMBEDDING_DIMENSION,
        "normalized": True,
        "inference_dtype": "float16",
        "storage_dtype": "float16",
        "maximum_sequence_length": args.max_length,
        "shard_size": args.shard_size,
        "quantization": None,
    }


def shard_paths(directory: Path, shard: int) -> tuple[Path, Path, Path]:
    suffix = f"{shard:05d}"
    return (
        directory / f"table_embeddings_{suffix}.npy",
        directory / f"table_ids_{suffix}.json",
        directory / f"checkpoint_{suffix}.complete.json",
    )


def validate_checkpoint(directory: Path, shard: int, expected_config_hash: str) -> bool:
    embedding_path, id_path, marker_path = shard_paths(directory, shard)
    if not (embedding_path.is_file() and id_path.is_file() and marker_path.is_file()):
        return False
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        if marker["config_sha256"] != expected_config_hash:
            return False
        if sha256(embedding_path) != marker["embedding_sha256"]:
            return False
        if sha256(id_path) != marker["table_ids_sha256"]:
            return False
        table_ids = json.loads(id_path.read_text(encoding="utf-8"))
        embeddings = np.load(embedding_path, mmap_mode="r")
        if embeddings.shape != (len(table_ids), EMBEDDING_DIMENSION):
            return False
        if len(table_ids) != len(set(table_ids)) or not np.isfinite(embeddings).all():
            return False
        return marker["end_index_exclusive"] - marker["start_index"] == len(table_ids)
    except (KeyError, OSError, ValueError, json.JSONDecodeError):
        return False


def completed_shards(directory: Path, count: int, config_hash: str) -> set[int]:
    return {shard for shard in range(count) if validate_checkpoint(directory, shard, config_hash)}


def save_checkpoint(
    directory: Path,
    shard: int,
    start_index: int,
    table_ids: list[str],
    embeddings: np.ndarray,
    config_hash: str,
) -> None:
    embedding_path, id_path, marker_path = shard_paths(directory, shard)
    directory.mkdir(parents=True, exist_ok=True)
    embedding_temp = embedding_path.with_suffix(".npy.tmp")
    id_temp = id_path.with_suffix(".json.tmp")
    with embedding_temp.open("wb") as handle:
        np.save(handle, embeddings.astype(np.float16))
        handle.flush()
        os.fsync(handle.fileno())
    id_temp.write_text(json.dumps(table_ids, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(embedding_temp, embedding_path)
    os.replace(id_temp, id_path)
    atomic_json(
        marker_path,
        {
            "shard": shard,
            "start_index": start_index,
            "end_index_exclusive": start_index + len(table_ids),
            "rows": len(table_ids),
            "model_id": EMBEDDING_MODEL,
            "config_sha256": config_hash,
            "embedding_sha256": sha256(embedding_path),
            "table_ids_sha256": sha256(id_path),
            "complete": True,
        },
    )


def validate_merged_checkpoints(args: argparse.Namespace, config_hash: str) -> dict[str, Any]:
    expected_shards = (EXPECTED_TABLES + args.shard_size - 1) // args.shard_size
    seen: set[str] = set()
    ordered_ids: list[str] = []
    row_count = 0
    bytes_total = 0
    for shard in range(expected_shards):
        if not validate_checkpoint(args.checkpoints_dir, shard, config_hash):
            raise RuntimeError(f"checkpoint {shard:05d} is missing or corrupt")
        embedding_path, id_path, marker_path = shard_paths(args.checkpoints_dir, shard)
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        if marker["start_index"] != row_count:
            raise RuntimeError(f"checkpoint {shard:05d} breaks global row order")
        table_ids = json.loads(id_path.read_text(encoding="utf-8"))
        duplicate = seen & set(table_ids)
        if duplicate:
            raise RuntimeError(f"duplicate table IDs across checkpoints: {sorted(duplicate)[:3]}")
        seen.update(table_ids)
        ordered_ids.extend(table_ids)
        row_count += len(table_ids)
        bytes_total += embedding_path.stat().st_size
    if row_count != EXPECTED_TABLES or len(seen) != EXPECTED_TABLES:
        raise RuntimeError(f"merged checkpoint rows/unique IDs: {row_count}/{len(seen)}")
    mapping = args.embeddings_dir / "table_id_mapping.json"
    atomic_json(mapping, ordered_ids)
    return {
        "rows": row_count,
        "unique_table_ids": len(seen),
        "embedding_bytes": bytes_total,
        "table_id_mapping": str(mapping),
        "table_id_mapping_sha256": sha256(mapping),
    }


def build_embeddings(
    args: argparse.Namespace, documents: Path, input_manifest: dict[str, Any]
) -> dict[str, Any]:
    import sentence_transformers
    import torch
    import transformers

    config = embedding_config(args, input_manifest)
    config_hash = canonical_hash(config)
    expected_shards = (EXPECTED_TABLES + args.shard_size - 1) // args.shard_size
    completed = completed_shards(args.checkpoints_dir, expected_shards, config_hash)
    manifest_path = args.embeddings_dir / "embedding_manifest.json"
    if completed == set(range(expected_shards)):
        merged = validate_merged_checkpoints(args, config_hash)
        if manifest_path.is_file():
            print("embedding checkpoints complete; skipping model load", flush=True)
            return json.loads(manifest_path.read_text(encoding="utf-8"))
    elif completed and not args.resume:
        raise RuntimeError("valid embedding checkpoints exist; pass --resume")

    torch.cuda.reset_peak_memory_stats()
    model = load_embedding_model(args.model_cache_dir, args.max_length)
    model_config = getattr(getattr(model[0], "auto_model", None), "config", None)
    revision = str(getattr(model_config, "_commit_hash", None) or "unknown")
    started = time.perf_counter()
    table_ids: list[str] = []
    texts: list[str] = []
    count = 0
    shard = 0
    effective_batch = args.embedding_batch_size

    def flush() -> None:
        nonlocal table_ids, texts, shard, effective_batch
        if shard not in completed:
            vectors, effective_batch = encode_with_batch_fallback(model, texts, effective_batch)
            save_checkpoint(
                args.checkpoints_dir,
                shard,
                shard * args.shard_size,
                table_ids,
                vectors,
                config_hash,
            )
            print(
                f"embedding checkpoint {shard + 1}/{expected_shards}: {len(table_ids)} tables",
                flush=True,
            )
        table_ids, texts = [], []
        shard += 1

    for record in read_jsonl(documents):
        table_ids.append(str(record["table_id"]))
        texts.append(str(record["text"]))
        count += 1
        if len(table_ids) == args.shard_size:
            flush()
    if table_ids:
        flush()
    if count != EXPECTED_TABLES:
        raise RuntimeError(f"expected {EXPECTED_TABLES} table documents, found {count}")
    merged = validate_merged_checkpoints(args, config_hash)
    elapsed = time.perf_counter() - started
    manifest = {
        **config,
        "config_sha256": config_hash,
        "model_revision": revision,
        "pooling": "SentenceTransformer model-card last-token pooling",
        "query_instruction": TASK_INSTRUCTION,
        "requested_batch_size": args.embedding_batch_size,
        "effective_batch_size": effective_batch,
        "transformers_version": transformers.__version__,
        "sentence_transformers_version": sentence_transformers.__version__,
        "table_count": count,
        "completed_shards": list(range(expected_shards)),
        "wall_seconds_this_run": elapsed,
        "tables_per_second_this_run": count / elapsed,
        "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated(),
        "merged_validation": merged,
        "run_class": "FULL_PRECISION_BASELINE",
    }
    atomic_json(manifest_path, manifest)
    model = None
    gc.collect()
    torch.cuda.empty_cache()
    return manifest


def metadata_allowed(query: dict[str, Any], table: dict[str, Any]) -> bool:
    tickers = {str(item).upper() for item in query["query_metadata"].get("tickers", [])}
    return not tickers or str(table["ticker"]).upper() in tickers


def metadata_bonus(query: dict[str, Any], table: dict[str, Any]) -> float:
    years = [int(item) for item in query["query_metadata"].get("years", [])]
    score = 0.0
    if years:
        distance = min(abs(int(table["fiscal_year"]) - year) for year in years)
        score += 0.020 if distance == 0 else 0.008 if distance == 1 else 0.0
    scope = query["query_metadata"].get("scope")
    if scope and scope != "unknown" and table.get("scope") == scope:
        score += 0.010
    return score


def load_metadata(documents: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(documents):
        table_id = str(row["table_id"])
        if table_id in result:
            raise RuntimeError(f"duplicate input table ID: {table_id}")
        result[table_id] = {
            "ticker": row["ticker"],
            "fiscal_year": row["fiscal_year"],
            "scope": row.get("scope"),
        }
    return result


def stable_trim(items: list[tuple[float, str]], k: int) -> list[tuple[float, str]]:
    best: dict[str, float] = {}
    for score, table_id in items:
        best[table_id] = max(score, best.get(table_id, float("-inf")))
    return sorted(
        ((score, table_id) for table_id, score in best.items()), key=lambda x: (-x[0], x[1])
    )[:k]


def retrieve(
    args: argparse.Namespace, documents: Path, queries_path: Path, input_manifest: dict[str, Any]
) -> dict[str, Any]:
    import torch

    output = args.retrieval_dir / "qwen4b_top100.jsonl"
    if args.resume and output.is_file():
        cached = list(read_jsonl(output))
        if len(cached) == EXPECTED_EVALUABLE and all(
            len(row.get("candidates", [])) == args.raw_top_k for row in cached
        ):
            print("Qwen4B Top-100 cache complete; skipping dense retrieval", flush=True)
            return {"questions": len(cached), "output": str(output)}
    embedding_manifest = json.loads(
        (args.embeddings_dir / "embedding_manifest.json").read_text(encoding="utf-8")
    )
    if embedding_manifest["model_id"] != EMBEDDING_MODEL:
        raise RuntimeError("embedding manifest model mismatch")
    config_hash = embedding_manifest["config_sha256"]
    validate_merged_checkpoints(args, config_hash)
    model = load_embedding_model(
        args.model_cache_dir, embedding_manifest["maximum_sequence_length"]
    )
    queries = list(read_jsonl(queries_path))
    evaluable = [row for row in queries if row["retrieval_evaluable"]]
    if len(evaluable) != EXPECTED_EVALUABLE:
        raise RuntimeError(f"expected {EXPECTED_EVALUABLE} evaluable queries")
    query_vectors, query_batch = encode_with_batch_fallback(
        model,
        [str(row["query_text"]) for row in evaluable],
        embedding_manifest["effective_batch_size"],
    )
    metadata = load_metadata(documents)
    best: list[list[tuple[float, str]]] = [[] for _ in evaluable]
    survivors = [0 for _ in evaluable]
    started = time.perf_counter()
    all_ids: list[str] = []
    expected_shards = len(embedding_manifest["completed_shards"])
    for shard in range(expected_shards):
        embedding_path, id_path, _ = shard_paths(args.checkpoints_dir, shard)
        ids = json.loads(id_path.read_text(encoding="utf-8"))
        vectors = np.asarray(np.load(embedding_path, mmap_mode="r"), dtype=np.float32)
        scores = query_vectors @ vectors.T
        all_ids.extend(ids)
        for query_index, query in enumerate(evaluable):
            allowed = [
                position
                for position, table_id in enumerate(ids)
                if metadata_allowed(query, metadata[table_id])
            ]
            survivors[query_index] += len(allowed)
            if not allowed:
                continue
            allowed_array = np.asarray(allowed, dtype=np.int64)
            local_scores = scores[query_index, allowed_array]
            local_k = min(args.raw_top_k, len(allowed))
            positions = np.argpartition(local_scores, -local_k)[-local_k:]
            additions: list[tuple[float, str]] = []
            for position in positions:
                local_position = int(allowed_array[int(position)])
                table_id = ids[local_position]
                score = float(scores[query_index, local_position]) + metadata_bonus(
                    query, metadata[table_id]
                )
                additions.append((score, table_id))
            best[query_index] = stable_trim([*best[query_index], *additions], args.raw_top_k)
    rankings: list[dict[str, Any]] = []
    for query, ordered, survivor_count in zip(evaluable, best, survivors, strict=True):
        rankings.append(
            {
                "qid": query["qid"],
                "metadata_corpus_before": EXPECTED_TABLES,
                "metadata_corpus_after": survivor_count,
                "candidates": [
                    {"dense_rank": rank, "table_id": table_id, "dense_score": score}
                    for rank, (score, table_id) in enumerate(ordered, 1)
                ],
            }
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rankings), encoding="utf-8"
    )
    mapping = args.index_dir / "table_id_mapping.json"
    atomic_json(mapping, all_ids)
    elapsed = time.perf_counter() - started
    atomic_json(
        args.index_dir / "index_manifest.json",
        {
            "type": "exact sharded cosine",
            "table_count": len(all_ids),
            "embedding_dimension": EMBEDDING_DIMENSION,
            "embedding_storage": str(args.checkpoints_dir),
            "table_id_mapping": str(mapping),
            "table_id_mapping_sha256": sha256(mapping),
            "query_count": len(evaluable),
            "query_batch_size": query_batch,
            "search_wall_seconds": elapsed,
            "average_query_seconds": elapsed / len(evaluable),
            "input_documents_sha256": input_manifest["files"]["table_documents.jsonl.gz"],
        },
    )
    model = None
    gc.collect()
    torch.cuda.empty_cache()
    return {"questions": len(evaluable), "output": str(output)}


def load_wanted_documents(documents: Path, wanted: set[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for row in read_jsonl(documents):
        table_id = str(row["table_id"])
        if table_id in wanted:
            result[table_id] = str(row["text"])
    if set(result) != wanted:
        raise RuntimeError(f"missing reranker documents: {len(wanted - set(result))}")
    return result


def reranker_config(args: argparse.Namespace, raw_hash: str) -> dict[str, Any]:
    return {
        "model_id": RERANKER_MODEL,
        "instruction": TASK_INSTRUCTION,
        "input_dense_top100_sha256": raw_hash,
        "candidate_pool": args.reranker_pool,
        "maximum_sequence_length": args.max_length,
        "inference_dtype": "float16",
        "quantization": None,
    }


def rerank(args: argparse.Namespace, queries_path: Path) -> dict[str, Any]:
    import sentence_transformers
    import torch
    import transformers
    from sentence_transformers import CrossEncoder

    raw_path = args.retrieval_dir / "qwen4b_top100.jsonl"
    raw_hash = sha256(raw_path)
    config = reranker_config(args, raw_hash)
    config_hash = canonical_hash(config)
    queries = {
        int(row["qid"]): row for row in read_jsonl(queries_path) if row["retrieval_evaluable"]
    }
    raw = list(read_jsonl(raw_path))
    if len(raw) != EXPECTED_EVALUABLE:
        raise RuntimeError("raw dense result count mismatch")
    wanted = {
        candidate["table_id"]
        for row in raw
        for candidate in row["candidates"][: args.reranker_pool]
    }
    documents = load_wanted_documents(args.input_dir / "table_documents.jsonl.gz", wanted)
    torch.cuda.reset_peak_memory_stats()
    model = CrossEncoder(
        RERANKER_MODEL,
        device="cuda",
        max_length=args.max_length,
        trust_remote_code=True,
        prompts={"financial_table": TASK_INSTRUCTION},
        default_prompt_name="financial_table",
        model_kwargs={"torch_dtype": torch.float16},
        cache_folder=str(args.model_cache_dir),
    )
    model.model.eval()
    revision = str(getattr(getattr(model.model, "config", None), "_commit_hash", None) or "unknown")
    checkpoint = args.reranker_dir / "reranker_checkpoint.jsonl"
    done: dict[int, dict[str, Any]] = {}
    if args.resume and checkpoint.exists():
        for row in read_jsonl(checkpoint):
            if row.get("config_sha256") == config_hash:
                done[int(row["qid"])] = row
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    pairs_processed = 0
    with checkpoint.open("a" if args.resume else "w", encoding="utf-8") as handle:
        for position, row in enumerate(raw, 1):
            qid = int(row["qid"])
            candidates = row["candidates"][: args.reranker_pool]
            candidate_hash = canonical_hash(
                [(item["table_id"], item["dense_rank"], item["dense_score"]) for item in candidates]
            )
            if qid in done and done[qid].get("candidate_sha256") == candidate_hash:
                continue
            pairs = [(queries[qid]["question"], documents[item["table_id"]]) for item in candidates]
            with torch.inference_mode():
                scores = np.asarray(
                    model.predict(
                        pairs,
                        batch_size=args.reranker_batch_size,
                        show_progress_bar=False,
                    )
                ).reshape(-1)
            pairs_processed += len(pairs)
            ordered = sorted(
                zip(candidates, scores.tolist(), strict=True),
                key=lambda item: (-float(item[1]), item[0]["table_id"]),
            )
            result = {
                "qid": qid,
                "model_id": RERANKER_MODEL,
                "config_sha256": config_hash,
                "candidate_sha256": candidate_hash,
                "candidates": [
                    {
                        "reranked_rank": rank,
                        "table_id": item[0]["table_id"],
                        "reranker_score": float(item[1]),
                        "dense_rank": item[0]["dense_rank"],
                        "dense_score": item[0]["dense_score"],
                    }
                    for rank, item in enumerate(ordered[:20], 1)
                ],
            }
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
            done[qid] = result
            print(f"reranked {position}/{len(raw)} Q{qid}", flush=True)
    final_path = args.outputs_dir / "reranked_top20.jsonl"
    if len(done) != EXPECTED_EVALUABLE:
        raise RuntimeError(f"reranker checkpoint has {len(done)}/{EXPECTED_EVALUABLE} QIDs")
    final_path.parent.mkdir(parents=True, exist_ok=True)
    final_path.write_text(
        "".join(json.dumps(done[qid], ensure_ascii=False) + "\n" for qid in sorted(done)),
        encoding="utf-8",
    )
    elapsed = time.perf_counter() - started
    atomic_json(
        args.reranker_dir / "reranker_manifest.json",
        {
            **config,
            "config_sha256": config_hash,
            "model_revision": revision,
            "input_format": "SentenceTransformers CrossEncoder with frozen custom instruction",
            "score_interpretation": "raw logit difference; descending",
            "requested_batch_size": args.reranker_batch_size,
            "effective_batch_size": args.reranker_batch_size,
            "transformers_version": transformers.__version__,
            "sentence_transformers_version": sentence_transformers.__version__,
            "questions": len(done),
            "pairs_processed_this_run": pairs_processed,
            "wall_seconds_this_run": elapsed,
            "pairs_per_second_this_run": pairs_processed / elapsed if elapsed else None,
            "average_question_seconds_this_run": elapsed / max(len(done), 1),
            "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated(),
            "run_class": "FULL_PRECISION_BASELINE",
        },
    )
    return {"questions": len(done), "output": str(final_path)}


def final_manifest(args: argparse.Namespace, started: float, gpu: dict[str, Any]) -> None:
    files = [
        *sorted(args.checkpoints_dir.glob("table_embeddings_*.npy")),
        *sorted(args.checkpoints_dir.glob("table_ids_*.json")),
        *sorted(args.checkpoints_dir.glob("checkpoint_*.complete.json")),
        args.embeddings_dir / "embedding_manifest.json",
        args.embeddings_dir / "table_id_mapping.json",
        args.index_dir / "index_manifest.json",
        args.index_dir / "table_id_mapping.json",
        args.retrieval_dir / "qwen4b_top100.jsonl",
        args.outputs_dir / "reranked_top20.jsonl",
        args.reranker_dir / "reranker_manifest.json",
        args.input_dir / "model_budget_manifest.json",
    ]
    existing = [path for path in files if path.is_file()]
    atomic_json(
        args.root / "hash_manifest.json",
        {
            "algorithm": "SHA256",
            "gpu": gpu,
            "total_wall_seconds_this_process": time.perf_counter() - started,
            "files": {str(path.relative_to(args.root)): sha256(path) for path in existing},
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--stage", choices=("all", "embed", "retrieve", "rerank"), default="all")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--shard-size", type=int, default=5000)
    parser.add_argument("--embedding-batch-size", type=int, default=2)
    parser.add_argument("--reranker-batch-size", type=int, default=1)
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--raw-top-k", type=int, default=100)
    parser.add_argument("--reranker-pool", type=int, default=50)
    args = parser.parse_args()
    args.input_dir = args.root / "input"
    args.checkpoints_dir = args.root / "embedding_checkpoints"
    args.embeddings_dir = args.root / "embeddings"
    args.index_dir = args.root / "index"
    args.retrieval_dir = args.root / "retrieval"
    args.reranker_dir = args.root / "reranker"
    args.outputs_dir = args.root / "outputs"
    args.logs_dir = args.root / "logs"
    args.model_cache_dir = Path("/content/qwen_model_cache")
    for directory in (
        args.checkpoints_dir,
        args.embeddings_dir,
        args.index_dir,
        args.retrieval_dir,
        args.reranker_dir,
        args.outputs_dir,
        args.logs_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)
    documents = args.input_dir / "table_documents.jsonl.gz"
    queries = args.input_dir / "evaluation_queries.jsonl"
    input_manifest_path = args.input_dir / "input_manifest.json"
    budget_path = args.input_dir / "model_budget_manifest.json"
    for required in (documents, queries, input_manifest_path, budget_path):
        if not required.is_file():
            raise FileNotFoundError(required)
    input_manifest = json.loads(input_manifest_path.read_text(encoding="utf-8"))
    budget = json.loads(budget_path.read_text(encoding="utf-8"))
    if not budget["within_limit"] or budget["step1_unique_parameters_billion"] != 8:
        raise RuntimeError("model budget manifest does not authorize the Step-1 model pair")
    started = time.perf_counter()
    gpu = gpu_preflight()
    if args.stage in {"all", "embed"}:
        build_embeddings(args, documents, input_manifest)
    if args.stage in {"all", "retrieve"}:
        retrieve(args, documents, queries, input_manifest)
    if args.stage in {"all", "rerank"}:
        rerank(args, queries)
    final_manifest(args, started, gpu)
    print(f"STEP 1B STAGE {args.stage.upper()} COMPLETE", flush=True)


if __name__ == "__main__":
    main()
