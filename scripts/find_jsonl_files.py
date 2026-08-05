from pathlib import Path

root = Path("d:/financial-text-to-pandas")
for p in root.rglob("*.jsonl"):
    if ".git" not in str(p) and ".gemini" not in str(p):
        print(p.relative_to(root))
