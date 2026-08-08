from finpandas.query_understanding.compound import parse_compound_intent


def test_parses_year_argmax_then_cash_lookup() -> None:
    parsed = parse_compound_intent(
        "Trong cac nam 2019, 2022, 2023, 2024 va 2025, "
        "tien mat cuoi nam cua cong ty me DCM tai nam co so du cuoi nam cua "
        "lai du thu tien gui co ky han cao nhat la bao nhieu ty dong?"
    )

    assert parsed is not None
    assert parsed.selection.axis == "year"
    assert parsed.selection.operation == "argmax"
    assert parsed.selection.years == [2019, 2022, 2023, 2024, 2025]
    assert parsed.selection.metric == "lai du thu tien gui co ky han"
    assert parsed.target.operation == "lookup"
    assert parsed.target.metric == "tien mat"


def test_parses_year_argmax_then_counterparty_sales_lookup() -> None:
    parsed = parse_compound_intent(
        "Trong cac nam 2015, 2016, 2017 va 2019 cua GAS, gia tri ban hang voi "
        "Tong cong ty Dien luc Dau khi Viet Nam trong nam co so du thue va cac "
        "khoan khac phai nop Nha nuoc cuoi nam lon nhat la bao nhieu?"
    )

    assert parsed is not None
    assert parsed.selection.years == [2015, 2016, 2017, 2019]
    assert parsed.selection.metric == "thue va cac khoan khac phai nop nha nuoc"
    assert (
        parsed.target.metric
        == "ban hang voi tong cong ty dien luc dau khi viet nam"
    )
