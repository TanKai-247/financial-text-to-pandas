"""Minimal command used to verify that the package is installed correctly."""

from __future__ import annotations

import platform
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from finpandas import __version__

app = typer.Typer(add_completion=False, help="Check the FinPandas environment.")
console = Console()


@app.callback()
def root() -> None:
    """FinPandas project utility commands."""


def _project_root() -> Path:
    """Return the repository root when running from a source checkout."""
    return Path(__file__).resolve().parents[3]


@app.command()
def check() -> None:
    """Print a small environment report and exit successfully."""
    root = _project_root()
    table = Table(title="FinPandas health check")
    table.add_column("Item")
    table.add_column("Value")
    table.add_row("Version", __version__)
    table.add_row("Python", sys.version.split()[0])
    table.add_row("Platform", platform.platform())
    table.add_row("Project root", str(root))
    table.add_row("Configs present", str((root / "configs").exists()))
    table.add_row("Tests present", str((root / "tests").exists()))
    console.print(table)
    console.print("[bold green]Repository scaffold is ready.[/bold green]")


def main() -> None:
    """CLI entry point."""
    app()


if __name__ == "__main__":
    main()
