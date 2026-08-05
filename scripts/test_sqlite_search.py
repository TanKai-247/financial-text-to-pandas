"""Test SQLite corpus queries for key V4 questions."""

import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

db_path = Path("data/processed/vifinqa_corpus/corpus.sqlite")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def find_table_by_metric(ticker: str, fiscal_year: int, keywords: list[str], scope: str = ""):
    query = """
    SELECT DISTINCT r.report_id, r.scope, t.table_id, t.page, t.title, c.row_label, c.column_label, c.raw_value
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
    
    cursor.execute(query + " LIMIT 5", params)
    return cursor.fetchall()

print("=== Q582: MCH 2021 Vay và nợ thuê tài chính ngắn hạn ===")
for r in find_table_by_metric("MCH", 2021, ["Vay và nợ thuê tài chính ngắn hạn", "%Vay ngắn hạn%"]):
    print(r)

print("=== Q582: MCH 2023 Vay và nợ thuê tài chính ngắn hạn ===")
for r in find_table_by_metric("MCH", 2023, ["Vay và nợ thuê tài chính ngắn hạn", "%Vay ngắn hạn%"]):
    print(r)

print("=== Q592: BID 2024 Dự phòng rủi ro cho vay khách hàng ===")
for r in find_table_by_metric("BID", 2024, ["%Dự phòng rủi ro cho vay khách hàng%"]):
    print(r)

print("=== Q616: VJC 2015 Tài sản cố định hữu hình ===")
for r in find_table_by_metric("VJC", 2015, ["%hữu hình%"]):
    print(r)

print("=== Q616: VJC 2018 Tài sản cố định hữu hình ===")
for r in find_table_by_metric("VJC", 2018, ["%hữu hình%"]):
    print(r)
