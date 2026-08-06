import json
import csv
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from scripts.build_gold40_candidates import classify_question

EXPECTED_BUCKETS = {
    381: "compound",
    501: "compound",
    16: "lookup",
    298: "lookup",
    315: "lookup",
    702: "lookup",
    216: "lookup",
    493: "compound",
    736: "difference",
    431: "compound",
    419: "compound",
}

def test_classifier_buckets():
    companies = {}
    with open('data/vifinqa/code_stock.csv', 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                companies[row[0].strip()] = row[1].strip()
                
    with open('data/vifinqa/questions/questions.jsonl', 'r', encoding='utf-8') as f:
        for line in f:
            q = json.loads(line)
            qid = int(q['id'])
            if qid in EXPECTED_BUCKETS:
                bucket, _, _, _, _, _, _ = classify_question(q['question'], companies)
                assert bucket == EXPECTED_BUCKETS[qid], f"QID {qid} expected {EXPECTED_BUCKETS[qid]}, got {bucket}"

def test_gold40_review_pool_results():
    jsonl_path = Path("data/evaluation/gold40/gold40_review_pool.jsonl")
    assert jsonl_path.exists(), "The sampling script must be run before tests to generate the file."
    
    records = []
    with jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
            
    assert len(records) > 0, "Must have some records"
    assert len({record["question_id"] for record in records}) == len(records), "No duplicate QIDs allowed"
    
    development_count = sum(1 for r in records if r["split"] == "development")
    holdout_count = sum(1 for r in records if r["split"] == "holdout")
    
    EXCLUDED_QIDS = {
        13, 55, 60, 74, 119, 130, 146, 224, 339, 359, 476, 524, 582, 592, 609, 616, 650, 688, 701, 742, 760, 857, 931, 1006,
        369, 385, 406, 466, 471, 481, 490, 508, 534, 545, 686, 712, 766, 784, 920, 962
    }
    
    selected_qids = {r["question_id"] for r in records}
    assert not selected_qids.intersection(EXCLUDED_QIDS), "Excluded QIDs must not be in the sampled set"
    
    for record in records:
        assert record["reviewed_bucket"] is None
        assert record["approved_for_proposed_bucket"] is None
        assert record["review_notes"] is None
