import json
import pytest
from pathlib import Path

def test_gold40_failure_audit():
    audit_jsonl = Path("data/evaluation/gold40/audit/gold40_failure_audit.jsonl")
    audit_summary = Path("data/evaluation/gold40/audit/gold40_failure_summary.json")
    audit_prio = Path("data/evaluation/gold40/audit/gold40_development_priorities.md")
    audit_csv = Path("data/evaluation/gold40/audit/gold40_failure_audit.csv")
    
    assert audit_jsonl.exists(), "Audit JSONL missing"
    assert audit_summary.exists(), "Audit Summary missing"
    assert audit_prio.exists(), "Audit Priorities missing"
    
    records = []
    with audit_jsonl.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
            
    with audit_summary.open("r", encoding="utf-8") as f:
        summary = json.load(f)
        
    assert summary["overall"]["total"] == 40
    assert summary["development"]["total"] == 28
    assert summary["holdout"]["total"] == 12
    
    assert len(records) == 40
    
    audit_dict = {r["question_id"]: r for r in records}
    
    import csv
    csv_recs = []
    with audit_csv.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            csv_recs.append(row)
            
    assert len(csv_recs) == 40
    
    selected_tables_nonempty_count = sum(1 for r in records if len(r.get("selected_tables", [])) > 0)
    assert selected_tables_nonempty_count > 0
    
    # We didn't explicitly save predicted_scope into jsonl in my current script, but we saved it to CSV
    # Let's count them from CSV
    predicted_scope_nonempty_count = sum(1 for row in csv_recs if row["predicted_scope"] and row["predicted_scope"] != "null" and row["predicted_scope"] != "None")
    predicted_unit_nonempty_count = sum(1 for row in csv_recs if row["predicted_unit"] and row["predicted_unit"] != "null" and row["predicted_unit"] != "None")
    
    assert predicted_scope_nonempty_count > 0
    assert predicted_unit_nonempty_count > 0
    
    # Q244
    q244 = audit_dict[244]
    assert "VIC_financial_statements_2016_consolidated|table_5" in q244["selected_tables"]
    assert q244["stage_checks"]["schema_linking"] is True
    
    # Q232
    q232 = audit_dict[232]
    assert q232["pipeline_semantically_correct"] is True
    assert "missing_gold_tables_in_links" not in q232["failure_tags"]
    
    # Q838
    q838 = audit_dict[838]
    assert q838["stage_checks"]["schema_linking"] is True
    
    # Q866/874/878
    for qid in [866, 874, 878]:
        q = audit_dict[qid]
        assert q["predicted_operation"] == "maximum"
        
    # Check holdout QIDs in priority MD
    prio_text = audit_prio.read_text(encoding="utf-8")
    pack = Path("data/evaluation/gold40/evidence/gold40_evidence_pack.jsonl")
    holdout_qids = []
    with pack.open("r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "holdout":
                holdout_qids.append(r["question_id"])
                
    import re
    affected_qids = re.findall(r"Affected Development QIDs: \[(.*?)\]", prio_text)
    for qlist_str in affected_qids:
        if not qlist_str.strip(): continue
        qids = [int(q.strip()) for q in qlist_str.split(",")]
        for qid in qids:
            assert qid not in holdout_qids, f"Holdout QID {qid} found in Development priorities!"
