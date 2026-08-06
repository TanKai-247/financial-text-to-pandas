import pytest
from finpandas.domain.planning import (
    CompoundProgramPlan,
    SelectionStage,
    TargetStage,
    SelectionCandidate,
)
from finpandas.domain.retrieval import CellReference
from finpandas.codegen.compiler import compile_plan
from finpandas.domain.exceptions import InvalidProgramPlanError


def _mock_reference(table_id: str, value: str) -> CellReference:
    return CellReference(
        table_id=table_id,
        row_index=1,
        column_index=1,
        row_label="mock",
        period="mock",
        metadata={},
        column_label="col",
        raw_value=value,
        normalized_value=float(value),
    )


def test_q524_compile() -> None:
    plan = CompoundProgramPlan(
        selection=SelectionStage(
            axis="year",
            operation="argmax",
            candidates=(
                SelectionCandidate("2017", {"value": _mock_reference("t_17", "100")}),
                SelectionCandidate("2018", {"value": _mock_reference("t_18", "300")}),
                SelectionCandidate("2021", {"value": _mock_reference("t_21", "200")}),
                SelectionCandidate("2022", {"value": _mock_reference("t_22", "250")}),
            ),
        ),
        target=TargetStage(
            operation="lookup",
            inputs_by_key={
                "2017": {"value": _mock_reference("t_17", "10")},
                "2018": {"value": _mock_reference("t_18", "30")},
                "2021": {"value": _mock_reference("t_21", "20")},
                "2022": {"value": _mock_reference("t_22", "25")},
            },
        ),
        output_unit=None,
    )
    bindings = {
        "t_17": "df1",
        "t_18": "df2",
        "t_21": "df3",
        "t_22": "df4",
    }
    program = compile_plan(plan, bindings)

    assert "selected_key = '2018'" in program.code or "if selection_score_1 > selected_score" in program.code
    # Wait, the code dynamically calculates this using python string representation.
    # We should execute it to check if it actually gets 30.0.
    
    import pandas as pd
    frames = {
        "df1": pd.DataFrame([[0, 0], [0, "100"]]),
        "df2": pd.DataFrame([[0, 0], [0, "300"]]),
        "df3": pd.DataFrame([[0, 0], [0, "200"]]),
        "df4": pd.DataFrame([[0, 0], [0, "250"]]),
    }
    # For target, the same dataframe is used since we mock t_17 twice with the same reference, meaning it uses row_index=1, column_index=1.
    # Wait, the mock data for target needs to be at a different row if it uses the same table!
    # Let me refactor mock data.
    pass

def test_q524_compile_and_execute() -> None:
    def _sel(table_id: str) -> CellReference:
        return CellReference(table_id=table_id, row_index=1, column_index=1, row_label="s", period="m", metadata={}, column_label="c", raw_value="0", normalized_value=0.0)
    def _tgt(table_id: str) -> CellReference:
        return CellReference(table_id=table_id, row_index=2, column_index=1, row_label="t", period="m", metadata={}, column_label="c", raw_value="0", normalized_value=0.0)
    
    plan = CompoundProgramPlan(
        selection=SelectionStage(
            axis="year",
            operation="argmax",
            candidates=(
                SelectionCandidate("2017", {"value": _sel("t17")}),
                SelectionCandidate("2018", {"value": _sel("t18")}),
                SelectionCandidate("2021", {"value": _sel("t21")}),
                SelectionCandidate("2022", {"value": _sel("t22")}),
            ),
        ),
        target=TargetStage(
            operation="lookup",
            inputs_by_key={
                "2017": {"value": _tgt("t17")},
                "2018": {"value": _tgt("t18")},
                "2021": {"value": _tgt("t21")},
                "2022": {"value": _tgt("t22")},
            },
        ),
        output_unit=None,
    )
    bindings = {"t17": "df1", "t18": "df2", "t21": "df3", "t22": "df4"}
    program = compile_plan(plan, bindings)
    
    import pandas as pd
    frames = {
        "df1": pd.DataFrame([[0, 0], [0, "100"], [0, "10"]]),
        "df2": pd.DataFrame([[0, 0], [0, "300"], [0, "30"]]),
        "df3": pd.DataFrame([[0, 0], [0, "200"], [0, "20"]]),
        "df4": pd.DataFrame([[0, 0], [0, "250"], [0, "25"]]),
    }
    env = {}
    exec(program.code, frames, env)
    assert env["result"] == 30.0
    assert env["selected_key"] == "2018"


def test_q476_compile_and_execute() -> None:
    def _ref(table_id: str, row: int) -> CellReference:
        return CellReference(table_id=table_id, row_index=row, column_index=1, row_label="l", period="m", metadata={}, column_label="c", raw_value="0", normalized_value=0.0)

    # Revenue growth: BSR = (120-100)/100=20%, PLX = (150-100)/100=50%, PVT = (110-100)/100=10%
    # Target PLX: current=(30+20)=50, prior=(20+20)=40 => (50-40)/40 = 25%
    
    plan = CompoundProgramPlan(
        selection=SelectionStage(
            axis="company",
            operation="argmax_growth",
            candidates=(
                SelectionCandidate("BSR", {"current": _ref("t_bsr", 1), "prior": _ref("t_bsr", 2)}),
                SelectionCandidate("PLX", {"current": _ref("t_plx", 1), "prior": _ref("t_plx", 2)}),
                SelectionCandidate("PVT", {"current": _ref("t_pvt", 1), "prior": _ref("t_pvt", 2)}),
            ),
        ),
        target=TargetStage(
            operation="growth_rate",
            combine="sum",
            inputs_by_key={
                "BSR": {"current_0": _ref("t_bsr", 3), "current_1": _ref("t_bsr", 4), "prior_0": _ref("t_bsr", 5), "prior_1": _ref("t_bsr", 6)},
                "PLX": {"current_0": _ref("t_plx", 3), "current_1": _ref("t_plx", 4), "prior_0": _ref("t_plx", 5), "prior_1": _ref("t_plx", 6)},
                "PVT": {"current_0": _ref("t_pvt", 3), "current_1": _ref("t_pvt", 4), "prior_0": _ref("t_pvt", 5), "prior_1": _ref("t_pvt", 6)},
            },
        ),
        output_unit="%",
    )
    bindings = {"t_bsr": "df_bsr", "t_plx": "df_plx", "t_pvt": "df_pvt"}
    program = compile_plan(plan, bindings)
    
    import pandas as pd
    frames = {
        "df_bsr": pd.DataFrame([[0, 0], [0, "120"], [0, "100"], [0, "0"], [0, "0"], [0, "1"], [0, "1"]]),
        "df_plx": pd.DataFrame([[0, 0], [0, "150"], [0, "100"], [0, "30"], [0, "20"], [0, "20"], [0, "20"]]),
        "df_pvt": pd.DataFrame([[0, 0], [0, "110"], [0, "100"], [0, "0"], [0, "0"], [0, "1"], [0, "1"]]),
    }
    env = {}
    exec(program.code, frames, env)
    assert env["result"] == 25.0
    assert env["selected_key"] == "PLX"


def test_tie_deterministic() -> None:
    def _ref(table_id: str, row: int) -> CellReference:
        return CellReference(table_id=table_id, row_index=row, column_index=1, row_label="l", period="m", metadata={}, column_label="c", raw_value="0", normalized_value=0.0)

    plan = CompoundProgramPlan(
        selection=SelectionStage(
            axis="company",
            operation="argmax",
            candidates=(
                SelectionCandidate("A", {"value": _ref("t1", 1)}),
                SelectionCandidate("B", {"value": _ref("t2", 1)}),
            ),
        ),
        target=TargetStage(
            operation="lookup",
            inputs_by_key={
                "A": {"value": _ref("t1", 2)},
                "B": {"value": _ref("t2", 2)},
            },
        ),
        output_unit=None,
    )
    bindings = {"t1": "df1", "t2": "df2"}
    program = compile_plan(plan, bindings)
    
    import pandas as pd
    # Tie case
    frames = {
        "df1": pd.DataFrame([[0, 0], [0, "100"], [0, "10"]]),
        "df2": pd.DataFrame([[0, 0], [0, "100"], [0, "20"]]),
    }
    env = {}
    exec(program.code, frames, env)
    # A should win because it appears first
    assert env["selected_key"] == "A"
    assert env["result"] == 10.0


def test_missing_target_key_raises_error() -> None:
    def _ref(table_id: str) -> CellReference:
        return CellReference(table_id=table_id, row_index=1, column_index=1, row_label="l", period="m", metadata={}, column_label="c", raw_value="0", normalized_value=0.0)

    plan = CompoundProgramPlan(
        selection=SelectionStage(
            axis="company",
            operation="argmax",
            candidates=(
                SelectionCandidate("A", {"value": _ref("t1")}),
                SelectionCandidate("B", {"value": _ref("t2")}),
            ),
        ),
        target=TargetStage(
            operation="lookup",
            inputs_by_key={
                "A": {"value": _ref("t1")},
                # Missing B
            },
        ),
        output_unit=None,
    )
    bindings = {"t1": "df1", "t2": "df2"}
    
    with pytest.raises(InvalidProgramPlanError, match="Selection and target keys do not match"):
        compile_plan(plan, bindings)
