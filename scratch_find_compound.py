import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from finpandas.ingestion import ViFinQADataset
from finpandas.query_understanding.rules import fold_text

dataset = ViFinQADataset('data/vifinqa')
qs = dataset.load_questions()

for q in qs:
    folded = fold_text(q.text)
    if 'tai nam co' in folded or 'tai cong ty' in folded or 'trong cac nam' in folded or 'trong so cac' in folded:
        print(q.id, q.text)
