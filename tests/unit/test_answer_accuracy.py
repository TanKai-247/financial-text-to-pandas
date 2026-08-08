from finpandas.evaluation.answer_accuracy import answers_match


def test_answers_match_uses_official_absolute_tolerance() -> None:
    assert answers_match(10.0, 10.01)
    assert not answers_match(10.0, 10.010001)
    assert not answers_match(10.686258919, 10.627982478)


def test_answers_match_rejects_non_numeric_and_non_finite_values() -> None:
    assert not answers_match(None, 1)
    assert not answers_match("not-a-number", 1)
    assert not answers_match(float("nan"), float("nan"))
    assert not answers_match(float("inf"), float("inf"))
