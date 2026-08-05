import os
import time
from pathlib import Path

root = Path("d:/financial-text-to-pandas")
files_with_mtime = []

for p in root.rglob("*"):
    if p.is_file() and ".git" not in str(p) and ".gemini" not in str(p):
        try:
            mtime = p.stat().st_mtime
            files_with_mtime.append((mtime, p))
        except Exception:
            pass

files_with_mtime.sort(key=lambda x: x[0], reverse=True)

print("Top 25 most recently modified files:")
for mtime, p in files_with_mtime[:25]:
    rel_path = p.relative_to(root)
    t_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
    print(f"{t_str} | {rel_path}")
