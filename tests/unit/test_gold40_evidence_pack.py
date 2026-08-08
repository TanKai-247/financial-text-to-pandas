import json
import sqlite3
from pathlib import Path

def test_gold40_evidence_pack():
    pack_path = Path("data/evaluation/gold40/evidence/gold40_evidence_pack.jsonl")
    gold_path = Path("data/evaluation/gold40/gold40_candidates.jsonl")
    corpus_db = Path("data/processed/vifinqa_corpus/corpus.sqlite")

    assert pack_path.exists()
    assert gold_path.exists()
    assert corpus_db.exists()

    pack_records = []
    with pack_path.open("r", encoding="utf-8") as f:
        for line in f:
            pack_records.append(json.loads(line))

    gold40_qids = []
    with gold_path.open("r", encoding="utf-8") as f:
        for line in f:
            gold40_qids.append(json.loads(line)["question_id"])

    # Basic counts
    assert len(pack_records) == 40
    assert len({r["question_id"] for r in pack_records}) == 40
    
    pack_qids = [r["question_id"] for r in pack_records]
    assert set(pack_qids) == set(gold40_qids)

    # Database validation
    conn = sqlite3.connect(str(corpus_db))
    cursor = conn.cursor()

    for record in pack_records:
        assert record.get("question")
        assert record.get("split") in {"development", "holdout"}
        assert record.get("bucket")
        assert "baseline" in record
        assert "candidate_reports" in record
        assert "candidate_tables" in record
        assert "annotation" in record

        # Gold-40 is locked and fully reviewed.
        annotation = record["annotation"]
        assert annotation["gold_answer"] is not None
        assert annotation["required_documents"]
        assert annotation["required_tables"]
        assert annotation["annotation_status"] == "reviewed"

        # Check paths
        for report in record["candidate_reports"]:
            source_path = Path(report["source_path"])
            assert source_path.exists(), f"Path not found: {source_path}"

        # Check table_ids in corpus
        for table in record["candidate_tables"]:
            cursor.execute("SELECT 1 FROM tables WHERE table_id = ?", (table["table_id"],))
            res = cursor.fetchone()
            assert res is not None, f"Table {table['table_id']} not found in corpus database"

        # Baseline validation
        bl = record["baseline"]
        assert "primary_status" in bl
        assert "fallback_used" in bl
        if bl.get("rejection_reason") == "internal_error":
            assert bl.get("error_type") is not None
            assert bl.get("error_message") is not None
            assert bl.get("error_traceback") is not None
            
        # Ensure at least some schema links and plans are generated
        # Actually, the user requirement says:
        # schema_candidate_count không được bằng 0 cho cả 40 câu
        # calculation_plan không được null cho cả 40 câu
        # (This is checked at the aggregate level below)

    conn.close()

    # Aggregate checks
    import csv
    with open("data/evaluation/gold40/evidence/gold40_baseline_summary.csv", "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        total_schema_cands = 0
        valid_plans = 0
        for row in reader:
            total_schema_cands += int(row["schema_candidate_count"])
            if row["primary_plan"] and row["primary_plan"] != "None":
                valid_plans += 1
                
    assert total_schema_cands > 0, "schema_candidate_count == 0 for all 40 questions"
    assert valid_plans > 0, "calculation_plan is null for all 40 questions"

    print("All tests passed.")
