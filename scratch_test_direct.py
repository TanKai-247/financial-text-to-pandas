from pathlib import Path
from finpandas.domain.questions import Question
from finpandas.pipeline.planned import CorpusAnswerEngine
from finpandas.ingestion import ViFinQADataset

dataset = ViFinQADataset(Path("data/vifinqa"))
engine = CorpusAnswerEngine(
    dataset=dataset,
    corpus_database=Path("data/processed/vifinqa_corpus/corpus.sqlite"),
    index_database=Path("data/indexes/vifinqa_bm25/index.sqlite")
)

# Test a few direct questions from dataset.
count = 0
success = 0
for q in dataset.dev_questions[:10]:
    # Try to answer 5 direct questions
    ans = engine.answer(q)
    plan_type = type(ans.calculation.plan).__name__
    if plan_type == "ProgramPlan":
        print(f"Q{q.id}: {q.text}")
        print(f"Result: {ans.answer}")
        print(f"Code: {ans.program.code.splitlines()[-1]}")
        print("---")
        success += 1
        count += 1
    if count >= 5:
        break
print(f"Direct tests passed: {success}/{count}")
