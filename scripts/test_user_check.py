import json

DEV_ANNOTATION_PATH = "data/dev_24_gold_final.jsonl"

with open(DEV_ANNOTATION_PATH, encoding="utf-8") as f:
    dev_data = [json.loads(line) for line in f if line.strip()]

print(len(dev_data))
