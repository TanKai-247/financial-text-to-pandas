import json
import zipfile
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "outputs/submissions/submission_dashboard.zip"

with zipfile.ZipFile(path) as z:
    data = json.loads(z.read("submission.json").decode("utf-8"))

print("=== csv_paths of first 5 questions ===")
for r in data[:5]:
    qid = r["id"]
    print(f"Q{qid}:")
    for e in r.get("evidence", []):
        print(f"  variable={e['variable']}  csv_path={e['csv_path']}")

print()
print("Dashboard example expects:")
print("  data/AAA_financial_statements_2015_consolidated_table_1.csv")
print()

# Count path patterns
patterns = {}
for r in data:
    for e in r.get("evidence", []):
        p = e["csv_path"]
        # Extract pattern: data/qNNNN_varname_tableN.csv
        import re
        m = re.match(r"data/(q\d+_\w+_table_\d+\.csv)", p)
        m2 = re.match(r"data/(REPORT_table_N\.csv)", p)
        key = "data/qNNNN_var_tableN.csv" if m else p
        patterns[key] = patterns.get(key, 0) + 1

print("=== csv_path patterns ===")
for k, v in sorted(patterns.items(), key=lambda x: -x[1])[:5]:
    print(f"  {k}: {v} occurrences")
