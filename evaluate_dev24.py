from pathlib import Path
import json
import time
from finpandas.domain.questions import Question
from finpandas.pipeline.planned import CorpusAnswerEngine
from finpandas.ingestion import ViFinQADataset

dataset = ViFinQADataset(Path("data/vifinqa"))
engine = CorpusAnswerEngine(
    dataset=dataset,
    corpus_database=Path("data/processed/vifinqa_corpus/corpus.sqlite"),
    index_database=Path("data/indexes/vifinqa_bm25/index.sqlite")
)

def eval_dev24():
    path = Path("data/dev_24_gold_final.jsonl")
    questions = []
    gold_answers = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            row = json.loads(line)
            q_id = row["question_id"]
            q_text = row["question"]
            gold = float(row["normalized_answer"])
            questions.append(Question(id=q_id, text=q_text))
            gold_answers[q_id] = gold
            
    correct = 0
    total = len(questions)
    
    print(f"Evaluating {total} questions from dev-24...")
    start_time = time.perf_counter()
    
    for q in questions:
        try:
            ans = engine.answer(q)
            pred = ans.answer
        except Exception as e:
            pred = 0.0
            
        gold = gold_answers[q.id]
        if gold != 0.0:
            diff = abs(pred - gold) / abs(gold)
            is_correct = diff <= 0.01
        else:
            is_correct = abs(pred) <= 1e-6
            
        if is_correct:
            correct += 1
            print(f"Q{q.id}: PASS (pred={pred}, gold={gold})")
        else:
            print(f"Q{q.id}: FAIL (pred={pred}, gold={gold})")
            
    print(f"\nElapsed: {time.perf_counter() - start_time:.2f}s")
    print(f"Score: {correct}/{total} ({correct/total*100:.1f}%)")

if __name__ == "__main__":
    eval_dev24()
