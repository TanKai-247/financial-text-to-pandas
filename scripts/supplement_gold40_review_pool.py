import json
import csv
from pathlib import Path
import random
import sys
sys.path.append(str(Path(__file__).parent))
from build_gold40_candidates import classify_question
from finpandas.ingestion.vifinqa import ViFinQADataset
from build_gold40_candidates import classify_question

RANDOM_SEED = 20260806

def main():
    # Load dataset
    dataset = ViFinQADataset(Path("data/vifinqa"))
    questions = dataset.load_questions()
    
    # Load companies for classifying
    companies = {}
    with open('data/vifinqa/code_stock.csv', 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                companies[row[0].strip()] = row[1].strip()
                
    # 1. Excluded from original sets
    EXCLUDED_QIDS = {
        # Dev-24
        13, 55, 60, 74, 119, 130, 146, 224,
        339, 359, 476, 524, 582, 592, 609, 616,
        650, 688, 701, 742, 760, 857, 931, 1006,
        # Dev-16
        369, 385, 406, 466, 471, 481, 490, 508,
        534, 545, 686, 712, 766, 784, 920, 962
    }
    
    # 2. Excluded from existing review pool (whether reviewed or not)
    pool_paths = [
        Path("data/evaluation/gold40/gold40_review_pool_reviewed.jsonl"),
        Path("data/evaluation/gold40/gold40_review_pool.jsonl")
    ]
    
    pool_qids = set()
    for p in pool_paths:
        if p.exists():
            with p.open("r", encoding="utf-8") as f:
                for line in f:
                    q_data = json.loads(line)
                    pool_qids.add(q_data["question_id"])
                    
    ALL_EXCLUDED = EXCLUDED_QIDS.union(pool_qids)
    
    # Filter valid questions
    valid_candidates = []
    
    for q in questions:
        if int(q.id) in ALL_EXCLUDED:
            continue
            
        bucket, op, tickers, years, scope, is_comp, pattern = classify_question(q.text, companies)
        if bucket == "financial_formula":
            valid_candidates.append({
                "question_id": q.id,
                "question": q.text,
                "split": "development", # Hardcoded supplement split
                "proposed_bucket": "financial_formula",
                "reviewed_bucket": None,
                "approved_for_proposed_bucket": None,
                "review_notes": None,
                "parsed_operation": op,
                "parsed_tickers": tickers,
                "parsed_years": years,
                "parsed_scope": scope,
                "is_compound": is_comp,
                "compound_pattern": pattern,
                "gold_answer": None,
                "required_documents": [],
                "required_tables": [],
                "required_metrics": [],
                "required_years": [],
                "gold_scope": None,
                "gold_row_labels": [],
                "gold_column_labels": [],
                "annotation_notes": None
            })
            
    # Sample minimum 8 or all available
    random.seed(RANDOM_SEED)
    valid_candidates.sort(key=lambda x: x["question_id"])
    random.shuffle(valid_candidates)
    
    selected_count = min(len(valid_candidates), 8)
    if selected_count == 0:
        print("No eligible financial_formula candidates remaining!")
        return
        
    selected_records = valid_candidates[:selected_count]
    
    out_dir = Path("data/evaluation/gold40")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    jsonl_path = out_dir / "gold40_financial_formula_development_supplement.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in selected_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            
    csv_path = out_dir / "gold40_financial_formula_development_supplement.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["question_id", "split", "proposed_bucket", "question", "parsed_operation", "parsed_tickers", "parsed_years", "parsed_scope", "is_compound", "compound_pattern"])
        for r in selected_records:
            writer.writerow([r["question_id"], r["split"], r["proposed_bucket"], r["question"], r["parsed_operation"], r["parsed_tickers"], r["parsed_years"], r["parsed_scope"], r["is_compound"], r["compound_pattern"]])
            
    print(f"Generated {len(selected_records)} supplement candidates in {out_dir}")

if __name__ == "__main__":
    main()
