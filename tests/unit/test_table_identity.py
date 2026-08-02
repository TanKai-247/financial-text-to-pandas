import pytest

from finpandas.domain.table_identity import TableIdentity, TableReferenceStyle


def test_table_identity_supports_dashboard_and_labeled_styles() -> None:
    identity = TableIdentity("AAA_financial_statements_2015_consolidated", 350)

    assert identity.format() == "AAA_financial_statements_2015_consolidated|table_350"
    assert (
        identity.format(TableReferenceStyle.LABELED)
        == "AAA_financial_statements_2015_consolidated|table_350"
    )
    assert (
        identity.format(TableReferenceStyle.POSITION)
        == "AAA_financial_statements_2015_consolidated|350"
    )
    assert TableIdentity.parse(identity.format(TableReferenceStyle.POSITION)) == identity
    assert TableIdentity.parse(identity.canonical) == identity
    assert identity.dashboard_reference == "AAA_financial_statements_2015_consolidated|351"
    assert TableIdentity.parse_dashboard(identity.dashboard_reference) == identity
    assert identity.benchmark_reference == "AAA_financial_statements_2015_consolidated|table_351"
    assert TableIdentity.parse_benchmark(identity.benchmark_reference) == identity


@pytest.mark.parametrize("value", ["DOC|0", "DOC|table_1", "DOC|-1", "DOC"])
def test_invalid_dashboard_references_are_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        TableIdentity.parse_dashboard(value)


@pytest.mark.parametrize("value", ["DOC|table_0", "DOC|1", "DOC|table_-1", "DOC"])
def test_invalid_benchmark_references_are_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        TableIdentity.parse_benchmark(value)


@pytest.mark.parametrize("value", ["", "DOC", "DOC|table_-1", "DOC|x", "A|B|1"])
def test_invalid_table_references_are_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        TableIdentity.parse(value)
