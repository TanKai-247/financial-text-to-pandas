import pytest
from finpandas.domain.enums import OperationType
from finpandas.query_understanding.rules import parse_query_intent

def test_patch2_synthetic_formulas():
    tests = [
        ("Tỷ lệ vay ngân hàng ngắn hạn trên tổng nợ phải trả tài chính là bao nhiêu phần trăm?", OperationType.RATIO),
        ("Doanh thu bán hàng cho bên liên quan chiếm bao nhiêu phần trăm tổng doanh thu?", OperationType.RATIO),
        ("Biên lợi nhuận ròng năm 2024 là bao nhiêu?", OperationType.PROFIT_MARGIN),
        ("Tỷ suất lợi nhuận trên vốn chủ sở hữu bình quân là bao nhiêu?", OperationType.RETURN_ON_AVERAGE_EQUITY),
        ("Tốc độ tăng trưởng doanh thu từ năm 2022 đến 2025 là bao nhiêu phần trăm?", OperationType.GROWTH_RATE),
        ("Tổng thù lao trong ba năm là bao nhiêu?", OperationType.SUM),
        ("Tổng tài sản năm 2024 là bao nhiêu?", OperationType.LOOKUP)
    ]
    
    for text, expected_op in tests:
        intent = parse_query_intent(text, {})
        assert intent.operation == expected_op, f"Failed for '{text}'. Expected {expected_op}, got {intent.operation}"
