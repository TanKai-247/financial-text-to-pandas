"""Quick check of table reference formats in a submission ZIP."""
import json
import sys
import zipfile

path = sys.argv[1] if len(sys.argv) > 1 else "outputs/submissions/submission_v4_evaluator_ids.zip"
z = zipfile.ZipFile(path)
data = json.loads(z.read("submission.json"))

print(f"Total records: {len(data)}")
print()
print("=== First 5 records relevant_tables ===")
for r in data[:5]:
    print(f"  Q{r['id']}: {r['relevant_tables']}")

print()
print("=== Sample from middle (Q500-502) ===")
for r in data[499:502]:
    print(f"  Q{r['id']}: {r['relevant_tables']}")

# Check format patterns
has_table_prefix = 0
has_plain_number = 0
for r in data:
    for t in r["relevant_tables"]:
        parts = t.split("|")
        if len(parts) == 2:
            if parts[1].startswith("table_"):
                has_table_prefix += 1
            elif parts[1].isdigit():
                has_plain_number += 1

print()
print(f"=== Format summary ===")
print(f"  With 'table_' prefix (REPORT|table_N): {has_table_prefix}")
print(f"  Plain number (REPORT|N):               {has_plain_number}")
z.close()
