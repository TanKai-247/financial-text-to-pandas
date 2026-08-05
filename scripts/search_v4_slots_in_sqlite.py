"""Search SQLite corpus directly for exact tables and cells matching V4 slots."""

import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

db_path = Path("data/processed/vifinqa_corpus/corpus.sqlite")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def search_corpus(ticker: str, fiscal_year: int, scope: str, keywords: list[str]):
    query = """
    SELECT r.report_id, r.scope, t.table_id, t.page, t.title, c.row_label, c.column_label, c.raw_value
    FROM reports r
    JOIN tables t ON r.report_id = t.report_id
    JOIN cells c ON t.table_id = c.table_id
    WHERE r.ticker = ? AND r.fiscal_year = ?
    """
    params = [ticker, fiscal_year]
    if scope:
        query += " AND r.scope = ?"
        params.append(scope)
    
    kw_clauses = []
    for kw in keywords:
        kw_clauses.append("c.row_label LIKE ?")
        params.append(f"%{kw}%")
    
    if kw_clauses:
        query += " AND (" + " OR ".join(kw_clauses) + ")"
        
    cursor.execute(query + " LIMIT 15", params)
    return cursor.fetchall()

print("=== Q119: NVL 2021 Thành Công ===")
results = search_corpus("NVL", 2021, "", ["Thành Công", "Chứng khoán Thành Công"])
print("Count:", len(results))
for r in results:
    print(r)

print("=== Q119: NVL 2022 Thành Công ===")
results = search_corpus("NVL", 2022, "", ["Thành Công", "Chứng khoán Thành Công"])
print("Count:", len(results))
for r in results:
    print(r)

print("=== Q146: HBC 2018 Chi phí trả trước (Bảng cân đối) ===")
results = search_corpus("HBC", 2018, "", ["Chi phí trả trước"])
print("Count:", len(results))
for r in results:
    print(r)

print("=== Q582: MCH 2021 và 2023 Vay ngắn hạn ===")
r21 = search_corpus("MCH", 2021, "", ["Vay và nợ thuê tài chính ngắn hạn", "Vay ngắn hạn"])
print("MCH 2021 Count:", len(r21))
for r in r21[:3]:
    print(r)
r23 = search_corpus("MCH", 2023, "", ["Vay và nợ thuê tài chính ngắn hạn", "Vay ngắn hạn"])
print("MCH 2023 Count:", len(r23))
for r in r23[:3]:
    print(r)
