from finpandas.query_understanding.rules import _operation
from finpandas.domain.enums import OperationType

def test_argmax_period_parsing():
    assert _operation("Năm nào có doanh thu lớn nhất?") == OperationType.ARGMAX_PERIOD
    assert _operation("Năm nào có doanh thu thấp nhất?") == OperationType.ARGMIN_PERIOD
    assert _operation("Doanh thu lớn nhất là bao nhiêu?") == OperationType.MAXIMUM
    assert _operation("Doanh thu nhỏ nhất là bao nhiêu?") == OperationType.MINIMUM
    assert _operation("giai đoạn nào cao nhất") == OperationType.ARGMAX_PERIOD
    assert _operation("thời điểm nào nhỏ nhất") == OperationType.ARGMIN_PERIOD
