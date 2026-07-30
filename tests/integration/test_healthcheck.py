from typer.testing import CliRunner

from finpandas.cli.healthcheck import app

runner = CliRunner()


def test_healthcheck_command() -> None:
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 0
    assert "Repository scaffold is ready" in result.stdout
