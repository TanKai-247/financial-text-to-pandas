import pytest
from finpandas.codegen.compiler import _unit_multiplier
from finpandas.query_understanding.rules import parse_query_intent
from finpandas.domain.enums import OperationType

def test_patch3_unit_conversion():
    # Direct conversions by ratio
    assert _unit_multiplier("tỷ đồng") / _unit_multiplier("triệu đồng") == 1000
    assert _unit_multiplier("nghìn tỷ đồng") / _unit_multiplier("tỷ đồng") == 1000
    assert _unit_multiplier("trăm tỷ đồng") / _unit_multiplier("tỷ đồng") == 100
    assert _unit_multiplier("nghìn tỷ đồng") / _unit_multiplier("trăm tỷ đồng") == 10

    # Reverse conversions
    assert _unit_multiplier("triệu đồng") / _unit_multiplier("tỷ đồng") == 1/1000
    assert _unit_multiplier("tỷ đồng") / _unit_multiplier("nghìn tỷ đồng") == 1/1000

    # Aliases
    assert _unit_multiplier("tỷ") == _unit_multiplier("tỷ đồng")
    assert _unit_multiplier("triệu") == _unit_multiplier("triệu đồng")
    assert _unit_multiplier("nghìn tỷ") == _unit_multiplier("nghìn tỷ đồng")


def test_patch3_intent_unit_parsing():
    q1 = "Tổng tài sản của VNM là bao nhiêu nghìn tỷ đồng?"
    assert parse_query_intent(q1, {}).output_unit == "nghìn tỷ đồng"

    q2 = "Tổng tài sản của VNM là bao nhiêu trăm tỷ đồng?"
    assert parse_query_intent(q2, {}).output_unit == "trăm tỷ đồng"

    q3 = "Tổng tài sản của VNM là bao nhiêu tỷ đồng?"
    assert parse_query_intent(q3, {}).output_unit == "tỷ đồng"

    q4 = "Tổng tài sản của VNM là bao nhiêu triệu đồng?"
    assert parse_query_intent(q4, {}).output_unit == "triệu đồng"
