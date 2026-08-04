import json
import zipfile

z = zipfile.ZipFile("outputs/submissions/submission.zip")
data = json.loads(z.read("submission.json").decode("utf-8"))

has_answer = sum(1 for r in data if r.get("answer") is not None)
zero_answers = sum(1 for r in data if r.get("answer") == 0.0)
has_query = sum(1 for r in data if r.get("pandas_query", "").strip())
multi_table = sum(1 for r in data if len(r.get("relevant_tables", [])) > 1)
single_doc = sum(1 for r in data if len(r.get("relevant_docs", [])) == 1)
multi_doc = sum(1 for r in data if len(r.get("relevant_docs", [])) > 1)

print(f"Total questions: {len(data)}")
print(f"Has answer: {has_answer}")
print(f"Answer == 0.0: {zero_answers}")
print(f"Has pandas_query: {has_query}")
print(f"Multi-table questions: {multi_table}")
print(f"Single doc: {single_doc}")
print(f"Multi doc: {multi_doc}")
print()

# Answer distribution
answers = [r.get("answer", 0.0) for r in data]
non_zero = [a for a in answers if a != 0.0]
print(f"Non-zero answers: {len(non_zero)}/{len(data)}")

# Check queries
print()
print("Sample Q&A (first 10):")
for r in data[:10]:
    qid = r["id"]
    ans = r.get("answer")
    docs = r.get("relevant_docs", [])
    tables = r.get("relevant_tables", [])
    query = r.get("pandas_query", "")[:60]
    print(f"  Q{qid}: answer={ans}  docs={len(docs)}  tables={len(tables)}")
    print(f"         query: {query}")
