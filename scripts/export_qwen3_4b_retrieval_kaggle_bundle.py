"""Create the compact Kaggle T4x2 input bundle from the frozen Colab input."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path: Path, payload: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def deterministic_zip(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with zipfile.ZipFile(
        temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as archive:
        for path in sorted(item for item in source.rglob("*") if item.is_file()):
            relative = Path(source.name) / path.relative_to(source)
            info = zipfile.ZipInfo(str(relative).replace("\\", "/"))
            info.date_time = (2026, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    temporary.replace(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source-root",
        type=Path,
        default=ROOT
        / "outputs/handoffs/qwen3_4b_retrieval_v1_colab/financial-text-to-pandas-colab",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=ROOT
        / "outputs/handoffs/qwen3_4b_retrieval_v1_kaggle/financial-text-to-pandas-kaggle",
    )
    args = parser.parse_args()
    source_manifest = json.loads(
        (args.source_root / "handoff_manifest.json").read_text(encoding="utf-8")
    )
    bad = [
        relative
        for relative, expected in source_manifest["files"].items()
        if not (args.source_root / relative).is_file()
        or sha256(args.source_root / relative) != expected
    ]
    if bad:
        raise RuntimeError(f"source handoff hash mismatch: {bad}")
    if args.output_root.exists():
        shutil.rmtree(args.output_root)
    for name in (
        "input",
        "scripts",
        "embedding_checkpoints",
        "embeddings",
        "index",
        "retrieval",
        "reranker",
        "outputs",
        "logs",
    ):
        (args.output_root / name).mkdir(parents=True, exist_ok=True)
    shutil.copytree(args.source_root / "input", args.output_root / "input", dirs_exist_ok=True)
    shutil.copy2(
        ROOT / "scripts/run_qwen3_4b_retrieval_colab.py",
        args.output_root / "scripts/run_qwen3_4b_retrieval_colab.py",
    )
    shutil.copy2(
        ROOT / "scripts/run_qwen3_4b_embedding_kaggle_worker.py",
        args.output_root / "scripts/run_qwen3_4b_embedding_kaggle_worker.py",
    )
    shutil.copy2(
        ROOT / "notebooks/phase3_step1_qwen4b_kaggle.ipynb",
        args.output_root / "phase3_step1_qwen4b_kaggle.ipynb",
    )
    files = [path for path in args.output_root.rglob("*") if path.is_file()]
    manifest_path = args.output_root / "kaggle_handoff_manifest.json"
    atomic_json(
        manifest_path,
        {
            "schema_version": "1.0",
            "accelerator": "Kaggle GPU T4 x2",
            "checkpoint_storage": "/kaggle/working",
            "resume_source": "attached prior Kaggle Notebook Output",
            "cell_catalog_included": False,
            "files": {
                str(path.relative_to(args.output_root)).replace("\\", "/"): sha256(path)
                for path in sorted(files)
            },
        },
    )
    zip_path = args.output_root.parent / "qwen3_4b_kaggle_input_bundle.zip"
    deterministic_zip(args.output_root, zip_path)
    print(
        json.dumps(
            {
                "bundle": str(args.output_root),
                "zip": str(zip_path),
                "zip_bytes": zip_path.stat().st_size,
                "zip_sha256": sha256(zip_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
