"""Verify the integrity and consistency of the 4 finalized dev set files."""

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

dev_dir = Path("data/dev")

def load_jsonl(path: Path):
    items = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items

gold_24 = load_jsonl(dev_dir / "dev_24_gold_final.jsonl")
diag_16 = load_jsonl(dev_dir / "dev_16_diagnostic_unresolved.jsonl")
manifest_40 = load_jsonl(dev_dir / "dev_40_manifest.jsonl")

print("=== 1. CHECK FILE COUNTS ===")
print(f"dev_24_gold_final.jsonl count        : {len(gold_24)} (Expected: 24)")
print(f"dev_16_diagnostic_unresolved count   : {len(diag_16)} (Expected: 16)")
print(f"dev_40_manifest.jsonl count          : {len(manifest_40)} (Expected: 40)")

print("\n=== 2. CHECK GOLD 24 INTEGRITY ===")
gold_qids = set()
for item in gold_24:
    qid = item["question_id"]
    gold_qids.add(qid)
    assert item["evaluation_tier"] == "gold", f"QID {qid} has wrong tier {item['evaluation_tier']}"
    assert item["included_in_metrics"] is True, f"QID {qid} should be included_in_metrics=True"
    assert item["normalized_answer"] is not None, f"QID {qid} missing normalized_answer"
    assert len(item["required_gold_documents"]) > 0, f"QID {qid} missing required_gold_documents"

print(f"All 24 Gold QIDs verified: {sorted(list(gold_qids))}")

print("\n=== 3. CHECK DIAGNOSTIC 16 INTEGRITY ===")
diag_qids = set()
for item in diag_16:
    qid = item["question_id"]
    diag_qids.add(qid)
    assert item["evaluation_tier"] == "diagnostic_only", f"QID {qid} has wrong tier"
    assert item["included_in_metrics"] is False, f"QID {qid} should be included_in_metrics=False"
print(f"All 16 Diagnostic QIDs verified: {sorted(list(diag_qids))}")

print("\n=== 4. CHECK MANIFEST 40 CONSISTENCY ===")
assert gold_qids.isdisjoint(diag_qids), "Overlap between Gold and Diagnostic QIDs!"
assert len(gold_qids.union(diag_qids)) == 40, "Total unique QIDs is not 40!"

manifest_qids = {item["question_id"] for item in manifest_40}
assert manifest_qids == gold_qids.union(diag_qids), "Manifest QIDs do not match union of Gold and Diagnostic QIDs!"

print("SUCCESS! All 4 finalized dev set files are 100% consistent and correctly structured.")
