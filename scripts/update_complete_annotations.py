"""Update Dev Set annotations for the 8 EVIDENCE_COMPLETE questions and attach slot metadata to all 40 questions."""

from __future__ import annotations

import json
from pathlib import Path
from dev_40_slot_metadata import get_slot_metadata

def main() -> None:
    ann_path = Path("data/dev/dev_40_annotations.jsonl")
    with ann_path.open("r", encoding="utf-8") as f:
        annotations = [json.loads(line) for line in f if line.strip()]

    updated_count = 0
    approved_count = 0

    for ann in annotations:
        qid = ann["question_id"]
        meta = get_slot_metadata(qid)

        # Attach slot metadata fields
        ann["evidence_status"] = meta["evidence_status"]
        ann["scope_resolution"] = meta["scope_resolution"]
        ann["required_evidence_slots"] = meta["required_evidence_slots"]
        ann["covered_evidence_slots"] = meta["covered_evidence_slots"]
        ann["missing_evidence_slots"] = meta["missing_evidence_slots"]
        ann["calculation_formula"] = meta["calculation_formula"]
        ann["calculation_inputs"] = meta["calculation_inputs"]
        ann["source_raw_value"] = meta["source_raw_value"]
        ann["source_unit"] = meta["source_unit"]
        ann["target_unit"] = meta["target_unit"]
        ann["normalized_answer"] = meta["normalized_answer"]

        # For the 8 COMPLETE questions, update verified values and set approved
        if meta["evidence_status"] == "EVIDENCE_COMPLETE":
            ann["verified_raw_value"] = meta["source_raw_value"]
            ann["verified_unit"] = meta["target_unit"]
            ann["confidence"] = "high"
            ann["review_status"] = "approved"
            if "row_label" in meta:
                ann["primary_evidence_locator"]["row_label"] = meta["row_label"]
            approved_count += 1
        elif ann.get("review_status") == "approved" and meta["evidence_status"] != "EVIDENCE_COMPLETE":
            # Keep draft/pending for partial/insufficient unless already handled
            pass

        updated_count += 1

    with ann_path.open("w", encoding="utf-8") as f:
        for ann in annotations:
            f.write(json.dumps(ann, ensure_ascii=False) + "\n")

    print(f"Updated {updated_count} questions in {ann_path}. ({approved_count} marked EVIDENCE_COMPLETE & approved)")

if __name__ == "__main__":
    main()
