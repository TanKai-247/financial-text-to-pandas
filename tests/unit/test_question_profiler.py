import json
from pathlib import Path

import pytest

from finpandas.benchmark import profile_questions, write_question_profile
from finpandas.domain.questions import Question

COMPANIES = {
    "AAA": "Công ty Cổ phần An Phát",
    "BBB": "Công ty Cổ phần Bình Minh",
    "FPT": "Công ty Cổ phần FPT",
    "FTS": "CTCP Chứng khoán FPT",
    "NKG": "CTCP Thép Nam Kim",
    "SHB": "Ngân hàng TMCP Sài Gòn \N{EN DASH} Hà Nội",
}


def test_profile_questions_summarizes_routing_dimensions() -> None:
    questions = [
        Question(2, "ROE của Công ty Cổ phần Bình Minh (BBB) năm 2023 là bao nhiêu %?"),
        Question(
            1,
            "Doanh thu công ty mẹ Công ty Cổ phần An Phát (AAA) "
            "năm 2022 và 2023 chênh lệch bao nhiêu triệu đồng?",
        ),
    ]

    profile = profile_questions(questions, COMPANIES)

    assert profile.question_count == 2
    assert [item.id for item in profile.questions] == [1, 2]
    assert profile.summary["operations"] == {
        "difference": 1,
        "return_on_average_equity": 1,
    }
    assert profile.summary["period_cardinality"] == {"multiple": 1, "single": 1}
    assert profile.summary["scopes"] == {"separate": 1, "unknown": 1}
    assert profile.summary["tickers"] == {"AAA": 1, "BBB": 1}
    assert "multi_period" in profile.questions[0].flags
    assert "formula_definition_required" not in profile.questions[1].flags


def test_profile_json_is_deterministic_and_utf8(tmp_path: Path) -> None:
    profile = profile_questions(
        [Question(1, "Doanh thu của Công ty Cổ phần An Phát (AAA) năm 2023?")],
        COMPANIES,
    )
    first = write_question_profile(profile, tmp_path / "first.json")
    second = write_question_profile(profile, tmp_path / "second.json")

    assert first.read_bytes() == second.read_bytes()
    payload = json.loads(first.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "1.0"
    assert payload["questions"][0]["tickers"] == ["AAA"]


def test_profile_questions_rejects_duplicate_ids() -> None:
    with pytest.raises(ValueError, match="Duplicate question IDs"):
        profile_questions([Question(1, "Câu hỏi A"), Question(1, "Câu hỏi B")], {})


def test_profiler_prefers_specific_company_name_and_expands_legal_form() -> None:
    profile = profile_questions(
        [
            Question(1, "Lợi nhuận của CTCP Chứng khoán FPT năm 2023?"),
            Question(2, "Chi phí của Công ty Cổ phần Thép Nam Kim năm 2021?"),
            Question(3, "Tiền gửi của Ngân hàng TMCP Sài Gòn - Hà Nội năm 2020?"),
        ],
        COMPANIES,
    )

    assert profile.questions[0].tickers == ("FTS",)
    assert profile.questions[1].tickers == ("NKG",)
    assert profile.questions[2].tickers == ("SHB",)
