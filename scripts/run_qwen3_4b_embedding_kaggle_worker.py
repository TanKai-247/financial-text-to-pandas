"""Dual-T4 Kaggle embedding worker and checkpoint finalizer.

The worker writes only to /kaggle/working.  Completed checkpoints are suitable
for attaching as a Kaggle Notebook Output on a later, leakage-free resume run.
"""

from __future__ import annotations

import argparse
import gc
import importlib.util
import json
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any


def load_base(root: Path) -> Any:
    path = root / "scripts/run_qwen3_4b_retrieval_colab.py"
    spec = importlib.util.spec_from_file_location("qwen4b_base_runner", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import base runner: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def paths(root: Path) -> SimpleNamespace:
    result = SimpleNamespace(
        root=root,
        input_dir=root / "input",
        checkpoints_dir=root / "embedding_checkpoints",
        embeddings_dir=root / "embeddings",
        index_dir=root / "index",
        retrieval_dir=root / "retrieval",
        reranker_dir=root / "reranker",
        outputs_dir=root / "outputs",
        logs_dir=root / "logs",
        model_cache_dir=root / "model_cache",
    )
    for name, value in vars(result).items():
        if name.endswith("_dir"):
            value.mkdir(parents=True, exist_ok=True)
    return result


def embedding_args(args: argparse.Namespace, runtime: SimpleNamespace) -> SimpleNamespace:
    return SimpleNamespace(
        max_length=args.max_length,
        shard_size=args.shard_size,
        checkpoints_dir=runtime.checkpoints_dir,
        embeddings_dir=runtime.embeddings_dir,
    )


def checkpoint_status(
    base: Any, runtime: SimpleNamespace, config_hash: str, shards: int
) -> list[int]:
    return [
        shard
        for shard in range(shards)
        if base.validate_checkpoint(runtime.checkpoints_dir, shard, config_hash)
    ]


def run_worker(args: argparse.Namespace) -> int:
    base = load_base(args.root)
    runtime = paths(args.root)
    manifest = json.loads((runtime.input_dir / "input_manifest.json").read_text(encoding="utf-8"))
    worker_args = embedding_args(args, runtime)
    config = base.embedding_config(worker_args, manifest)
    config_hash = base.canonical_hash(config)
    shard_count = (base.EXPECTED_TABLES + args.shard_size - 1) // args.shard_size
    completed = set(checkpoint_status(base, runtime, config_hash, shard_count))
    assigned = [
        shard for shard in range(shard_count) if shard % args.worker_count == args.worker_id
    ]
    remaining = [shard for shard in assigned if shard not in completed]
    if not remaining:
        print(f"worker {args.worker_id}: all assigned shards already complete", flush=True)
        return 0

    import torch

    gpu = base.gpu_preflight()
    torch.cuda.reset_peak_memory_stats()
    model = base.load_embedding_model(runtime.model_cache_dir, args.max_length)
    started = time.perf_counter()
    encoded_this_run = 0
    elapsed_per_shard: list[float] = []
    table_ids: list[str] = []
    texts: list[str] = []
    shard = 0
    count = 0
    effective_batch = args.batch_size
    stopped_for_deadline = False

    def flush() -> None:
        nonlocal table_ids, texts, shard, effective_batch, encoded_this_run
        nonlocal stopped_for_deadline
        if shard in assigned and shard not in completed:
            remaining_seconds = args.deadline_epoch - time.time() if args.deadline_epoch else None
            estimate = (
                max(elapsed_per_shard) * 1.25
                if elapsed_per_shard
                else float(args.minimum_seconds_for_new_shard)
            )
            if remaining_seconds is not None and remaining_seconds < estimate:
                print(
                    f"worker {args.worker_id}: safe deadline stop before shard {shard:05d}; "
                    f"remaining={remaining_seconds:.0f}s required={estimate:.0f}s",
                    flush=True,
                )
                stopped_for_deadline = True
            else:
                shard_started = time.perf_counter()
                vectors, effective_batch = base.encode_with_batch_fallback(
                    model, texts, effective_batch
                )
                base.save_checkpoint(
                    runtime.checkpoints_dir,
                    shard,
                    shard * args.shard_size,
                    table_ids,
                    vectors,
                    config_hash,
                )
                duration = time.perf_counter() - shard_started
                elapsed_per_shard.append(duration)
                encoded_this_run += len(table_ids)
                print(
                    f"KAGGLE_CHECKPOINT worker={args.worker_id} shard={shard:05d} "
                    f"rows={len(table_ids)} seconds={duration:.1f}",
                    flush=True,
                )
        table_ids, texts = [], []
        shard += 1

    documents = runtime.input_dir / "table_documents.jsonl.gz"
    for record in base.read_jsonl(documents):
        table_ids.append(str(record["table_id"]))
        texts.append(str(record["text"]))
        count += 1
        if len(table_ids) == args.shard_size:
            flush()
            if stopped_for_deadline:
                break
    if not stopped_for_deadline and table_ids:
        flush()
    if not stopped_for_deadline and count != base.EXPECTED_TABLES:
        raise RuntimeError(f"expected {base.EXPECTED_TABLES} records, read {count}")

    completed_after = checkpoint_status(base, runtime, config_hash, shard_count)
    base.atomic_json(
        runtime.logs_dir / f"embedding_worker_{args.worker_id}.json",
        {
            "worker_id": args.worker_id,
            "worker_count": args.worker_count,
            "gpu": gpu,
            "config_sha256": config_hash,
            "assigned_shards": assigned,
            "completed_shards_after": completed_after,
            "encoded_tables_this_run": encoded_this_run,
            "effective_batch_size": effective_batch,
            "wall_seconds": time.perf_counter() - started,
            "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated(),
            "safe_deadline_stop": stopped_for_deadline,
        },
    )
    model = None
    gc.collect()
    torch.cuda.empty_cache()
    return 0


def finalize(args: argparse.Namespace) -> int:
    base = load_base(args.root)
    runtime = paths(args.root)
    manifest = json.loads((runtime.input_dir / "input_manifest.json").read_text(encoding="utf-8"))
    worker_args = embedding_args(args, runtime)
    config = base.embedding_config(worker_args, manifest)
    config_hash = base.canonical_hash(config)
    shard_count = (base.EXPECTED_TABLES + args.shard_size - 1) // args.shard_size
    completed = checkpoint_status(base, runtime, config_hash, shard_count)
    if len(completed) != shard_count:
        print(
            json.dumps(
                {
                    "complete": False,
                    "completed_shards": len(completed),
                    "expected_shards": shard_count,
                    "missing_shards": sorted(set(range(shard_count)) - set(completed)),
                },
                indent=2,
            )
        )
        return 2
    merged = base.validate_merged_checkpoints(worker_args, config_hash)
    worker_reports = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(runtime.logs_dir.glob("embedding_worker_*.json"))
    ]
    payload = {
        **config,
        "config_sha256": config_hash,
        "model_revision": "recorded in Kaggle model snapshot/cache",
        "pooling": "SentenceTransformer model-card last-token pooling",
        "query_instruction": base.TASK_INSTRUCTION,
        "requested_batch_size": args.batch_size,
        "effective_batch_size": min(
            (row["effective_batch_size"] for row in worker_reports), default=args.batch_size
        ),
        "table_count": base.EXPECTED_TABLES,
        "completed_shards": list(range(shard_count)),
        "wall_seconds_this_run": max((row["wall_seconds"] for row in worker_reports), default=0.0),
        "peak_gpu_memory_bytes": max(
            (row["peak_gpu_memory_bytes"] for row in worker_reports), default=0
        ),
        "merged_validation": merged,
        "run_class": "FULL_PRECISION_BASELINE_DUAL_T4",
        "kaggle_workers": args.worker_count,
    }
    base.atomic_json(runtime.embeddings_dir / "embedding_manifest.json", payload)
    print(json.dumps({"complete": True, "manifest": payload}, indent=2))
    return 0


def status(args: argparse.Namespace) -> int:
    base = load_base(args.root)
    runtime = paths(args.root)
    manifest = json.loads((runtime.input_dir / "input_manifest.json").read_text(encoding="utf-8"))
    worker_args = embedding_args(args, runtime)
    config_hash = base.canonical_hash(base.embedding_config(worker_args, manifest))
    shard_count = (base.EXPECTED_TABLES + args.shard_size - 1) // args.shard_size
    complete = checkpoint_status(base, runtime, config_hash, shard_count)
    print(
        json.dumps(
            {
                "completed": len(complete),
                "expected": shard_count,
                "completed_shards": complete,
                "missing_shards": sorted(set(range(shard_count)) - set(complete)),
            },
            indent=2,
        )
    )
    return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--mode", choices=("worker", "finalize", "status"), required=True)
    parser.add_argument("--worker-id", type=int, default=0)
    parser.add_argument("--worker-count", type=int, default=2)
    parser.add_argument("--deadline-epoch", type=float, default=0.0)
    parser.add_argument("--minimum-seconds-for-new-shard", type=int, default=5400)
    parser.add_argument("--shard-size", type=int, default=5000)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--max-length", type=int, default=2048)
    args = parser.parse_args()
    if not 0 <= args.worker_id < args.worker_count:
        parser.error("worker-id must be in [0, worker-count)")
    if args.mode == "worker":
        raise SystemExit(run_worker(args))
    if args.mode == "finalize":
        raise SystemExit(finalize(args))
    raise SystemExit(status(args))


if __name__ == "__main__":
    main()
