"""Test loading wide_json dict from sqlite."""

import sqlite3
import json
import pandas as pd
from pathlib import Path

db_path = Path("data/processed/vifinqa_corpus/corpus.sqlite")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT table_id, wide_json FROM tables WHERE table_id = ?", ("NVL_financial_statements_2022_consolidated|table_66",))
row = cursor.fetchone()
if row:
    data = json.loads(row[1])
    print("Keys:", data.keys())
    for k, v in data.items():
        print("k:", k, "len(v):", len(v))
        print("v[:2]:", v[:2])
        break
