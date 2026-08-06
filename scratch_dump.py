import json

with open('data/vifinqa/questions/questions.jsonl', 'r', encoding='utf-8') as f:
    with open('scratch_out.txt', 'w', encoding='utf-8') as out:
        for line in f:
            q = json.loads(line)
            text = q['question'].lower()
            if 'roa' in text or 'roe' in text or 'biên lợi nhuận' in text:
                out.write(f"{q['id']}: {q['question']}\n")
