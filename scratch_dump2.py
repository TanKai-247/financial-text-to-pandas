import json
import csv
from pathlib import Path
import sys
sys.path.append(str(Path('scripts')))
from build_gold40_candidates import classify_question

companies = {}
with open('data/vifinqa/code_stock.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.reader(f)
    next(reader, None)
    for row in reader:
        if len(row) >= 2:
            companies[row[0].strip()] = row[1].strip()

with open('data/vifinqa/questions/questions.jsonl', 'r', encoding='utf-8') as f:
    with open('scratch_out2.txt', 'w', encoding='utf-8') as out:
        for line in f:
            q = json.loads(line)
            text = q['question'].lower()
            if 'lợi nhuận' in text and ('vốn chủ sở hữu' in text or 'tổng tài sản' in text):
                bucket, op, _, _, _, is_comp, _ = classify_question(q['question'], companies)
                out.write(f"{bucket}: {q['id']}: {q['question']}\n")
