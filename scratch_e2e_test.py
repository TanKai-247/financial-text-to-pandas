import sys
sys.stdout = open("e2e_output.txt", "w", encoding="utf-8")

from pathlib import Path
from finpandas.domain.questions import Question
from finpandas.pipeline.planned import CorpusAnswerEngine
from finpandas.ingestion import ViFinQADataset
from finpandas.submission import validate_pandas_query, execute_pandas_query

dataset = ViFinQADataset(Path("data/vifinqa"))
engine = CorpusAnswerEngine(
    dataset=dataset,
    corpus_database=Path("data/processed/vifinqa_corpus/corpus.sqlite"),
    index_database=Path("data/indexes/vifinqa_bm25/index.sqlite")
)

q524 = Question(
    id=524,
    text=(
        "Trong các năm 2017, 2018, 2021 và 2022, số dư cuối năm quỹ khen thưởng và phúc lợi "
        "của Ngân hàng TMCP Phương Đông tại năm có giá trị cho vay các tổ chức kinh tế "
        "và cá nhân trong nước lớn nhất là bao nhiêu tỷ đồng?"
    )
)

q476 = Question(
    id=476,
    text=(
        "Từ năm 2021 đến 2022, trong ba mã cổ phiếu BSR, PLX và PVT, "
        "doanh nghiệp có tỷ lệ tăng doanh thu thuần cao nhất có tổng chi phí bán hàng "
        "và chi phí quản lý doanh nghiệp tăng bao nhiêu %?"
    )
)

def run_test(q: Question):
    print(f"\n================ Question {q.id} ================")
    ans = engine.answer(q)
    
    plan_type = type(ans.calculation.plan).__name__
    print(f"1. Plan type: {plan_type}")
    
    print(f"2. Total Evidence Slots: {len(ans.coverage.slots)}")
    print(f"3. Unresolved Slots: {ans.links.unresolved_slot_ids}")
    
    print("4. CellReferences:")
    from finpandas.domain.planning import flatten_plan_inputs
    plan_inputs = flatten_plan_inputs(ans.calculation.plan)
    for name, ref in plan_inputs.items():
        print(f"   - {name}: table_id={ref.table_id}, r={ref.row_index}, c={ref.column_index}, val={ref.raw_value}, unit={ref.unit}")
        
    print("\n5. Generated pandas code:")
    print(ans.program.code)
    
    # Validation step
    try:
        validate_pandas_query(ans.program.code)
        print("   -> PASS: validate_pandas_query")
    except Exception as e:
        print(f"   -> FAIL: validate_pandas_query - {e}")
        
    print(f"\n6. CompiledProgram.table_ids: {ans.program.table_ids}")
    
    # Simulate batch.py evidence gathering
    ordered = sorted(ans.bindings.items(), key=lambda item: int(item[1][2:]))
    relevant_tables = tuple(ans.tables[table_id].identity.dashboard_reference for table_id, _ in ordered)
    relevant_docs = tuple(dict.fromkeys(ans.tables[table_id].report_id for table_id, _ in ordered))
    
    print(f"7. relevant_tables (length={len(relevant_tables)}): {relevant_tables}")
    print(f"8. relevant_docs (length={len(relevant_docs)}): {relevant_docs}")
    
    print(f"\n9. Final Result: {ans.answer}")

run_test(q524)
run_test(q476)
