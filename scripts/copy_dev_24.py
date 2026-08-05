import shutil
from pathlib import Path

src = Path("data/dev/dev_24_gold_final.jsonl")
dst = Path("data/dev_24_gold_final.jsonl")

shutil.copy2(src, dst)
print(f"Copied {src} -> {dst}")
