"""Cross-platform local environment bootstrap."""

from __future__ import annotations

import subprocess
import sys


def run(*args: str) -> None:
    subprocess.run([sys.executable, *args], check=True)


def main() -> None:
    run("-m", "pip", "install", "--upgrade", "pip")
    run("-m", "pip", "install", "-e", ".[dev]")
    print("Environment installed. Run: python -m finpandas check")


if __name__ == "__main__":
    main()
