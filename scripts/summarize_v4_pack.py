"""Summarize coverage of all 31 questions in V4 pack."""

import sys
from pathlib import Path
import re

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

content = Path("data/dev/dev_40_missing_evidence_pack_v2.md").read_text("utf-8")

blocks = content.split("# QID ")[1:]
print(f"Total QIDs in pack: {len(blocks)}")

complete_count = 0
partial_count = 0
zero_count = 0

for b in blocks:
    qid_match = re.match(r"(\d+)", b)
    qid = qid_match.group(1) if qid_match else "?"
    cov_match = re.search(r"\*\*coverage:\*\* \*\*`([\d\.]+)%`\*\*", b)
    cov = float(cov_match.group(1)) if cov_match else 0.0
    status_match = re.search(r"\*\*status:\*\* `([^`]+)`", b)
    status = status_match.group(1) if status_match else "?"
    
    print(f"QID {qid:>4}: Coverage = {cov:>5.1f}% | {status}")
    if cov == 100.0:
        complete_count += 1
    elif cov > 0.0:
        partial_count += 1
    else:
        zero_count += 1

print(f"\nSummary: Complete (100%) = {complete_count} | Partial (>0%) = {partial_count} | Zero (0%) = {zero_count}")
