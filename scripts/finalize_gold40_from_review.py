import json
import csv
import sys
from pathlib import Path

QUOTA = {
    "lookup": {"development": 7, "holdout": 3},
    "maximum_minimum": {"development": 4, "holdout": 2},
    "difference": {"development": 4, "holdout": 1},
    "sum_average": {"development": 4, "holdout": 1},
    "ratio_growth": {"development": 4, "holdout": 2},
    "compound": {"development": 3, "holdout": 2},
    "financial_formula": {"development": 2, "holdout": 1},
}

def main():
    pool_path = Path("data/evaluation/gold40/gold40_review_pool_reviewed.jsonl")
    if not pool_path.exists():
        print(f"Error: {pool_path} not found. Please provide the reviewed file.")
        sys.exit(1)
        
    records = []
    with pool_path.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
            
    # Group by bucket and split
    # Since we want to preserve deterministic order from the pool, we just iterate.
    selected_records = []
    bucket_split_counts = {b: {"development": 0, "holdout": 0} for b in QUOTA}
    
    for record in records:
        bucket = record.get("proposed_bucket")
        split = record.get("split")
        
        if record.get("approved_for_proposed_bucket") is True and record.get("reviewed_bucket") == bucket:
            # Check if we need more for this bucket and split
            if bucket_split_counts[bucket][split] < QUOTA[bucket][split]:
                # We need it, keep it
                
                # Transform to final format (change proposed_bucket to bucket, etc.)
                final_record = {k: v for k, v in record.items() if k not in ["proposed_bucket", "reviewed_bucket", "approved_for_proposed_bucket", "review_notes"]}
                final_record["bucket"] = bucket
                
                selected_records.append(final_record)
                bucket_split_counts[bucket][split] += 1
                
    # Check if all quotas are met
    errors = []
    for b, q in QUOTA.items():
        if bucket_split_counts[b]["development"] < q["development"]:
            errors.append(f"Bucket '{b}' (development) needs {q['development']} but only found {bucket_split_counts[b]['development']} approved candidates.")
        if bucket_split_counts[b]["holdout"] < q["holdout"]:
            errors.append(f"Bucket '{b}' (holdout) needs {q['holdout']} but only found {bucket_split_counts[b]['holdout']} approved candidates.")
            
    if errors:
        for e in errors:
            print(e)
        print("Finalization failed due to insufficient approved candidates.")
        sys.exit(1)
        
    # Write Final Output
    out_dir = Path("data/evaluation/gold40")
    
    jsonl_path = out_dir / "gold40_candidates.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in selected_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            
    csv_path = out_dir / "gold40_candidates.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["question_id", "split", "bucket", "question", "parsed_operation", "parsed_tickers", "parsed_years", "parsed_scope", "is_compound", "compound_pattern"])
        for r in selected_records:
            writer.writerow([r["question_id"], r["split"], r["bucket"], r["question"], r["parsed_operation"], r["parsed_tickers"], r["parsed_years"], r["parsed_scope"], r["is_compound"], r["compound_pattern"]])
            
    # Write Manifest
    manifest_path = out_dir / "gold40_manifest.json"
    manifest = {
        "selected_question_count": len(selected_records),
        "development_count": sum(1 for r in selected_records if r["split"] == "development"),
        "holdout_count": sum(1 for r in selected_records if r["split"] == "holdout"),
        "bucket_counts": {b: sum(1 for r in selected_records if r["bucket"] == b) for b in QUOTA},
        "selected_qids": [r["question_id"] for r in selected_records]
    }
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        
    print(f"Successfully finalized Gold-40 dataset with {len(selected_records)} records.")

if __name__ == "__main__":
    main()
