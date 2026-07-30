"""Display the repository tree without requiring an external `tree` command."""

from __future__ import annotations

from pathlib import Path

IGNORED = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def walk(path: Path, prefix: str = "") -> None:
    children = sorted(
        (child for child in path.iterdir() if child.name not in IGNORED),
        key=lambda item: (item.is_file(), item.name.lower()),
    )
    for index, child in enumerate(children):
        last = index == len(children) - 1
        branch = "└── " if last else "├── "
        print(f"{prefix}{branch}{child.name}")
        if child.is_dir():
            walk(child, prefix + ("    " if last else "│   "))


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    print(root.name)
    walk(root)


if __name__ == "__main__":
    main()
