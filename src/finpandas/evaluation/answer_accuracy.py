"""Answer-accuracy matching compatible with the ViFinQA evaluator."""

from __future__ import annotations

import math
from typing import Any

ANSWER_ABS_TOLERANCE = 0.01


def answers_match(
    expected: Any,
    actual: Any,
    *,
    abs_tolerance: float = ANSWER_ABS_TOLERANCE,
) -> bool:
    """Return whether two finite numeric answers match within absolute tolerance."""
    try:
        expected_value = float(expected)
        actual_value = float(actual)
    except (TypeError, ValueError):
        return False

    if not math.isfinite(expected_value) or not math.isfinite(actual_value):
        return False
    return math.isclose(
        expected_value,
        actual_value,
        rel_tol=0.0,
        abs_tol=abs_tolerance,
    )
