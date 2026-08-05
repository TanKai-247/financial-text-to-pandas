import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

details_path = Path("artifacts/dev_retrieval/baseline_report_details.jsonl")

question_details = []
with details_path.open("r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            question_details.append(json.loads(line))

failed = [item for item in question_details if not item["all_required_found_at_5"]]

print("=== 5 QID BỊ THIẾU EVIDENCE (all_required_found_at_5 == False) ===")
for item in failed:
    print(f"QID {item['question_id']}: missing {item['required_missing_at_5']}")

primary_failed = [item for item in question_details if not item["primary_found_at_5"]]
print("\n=== 3 QID KHÔNG TÌM THẤY PRIMARY GOLD TRONG TOP 5 (primary_found_at_5 == False) ===")
for item in primary_failed:
    print(f"QID {item['question_id']}: primary_gold={item['primary_gold_document_id']}, primary_rank={item['primary_rank']}")
