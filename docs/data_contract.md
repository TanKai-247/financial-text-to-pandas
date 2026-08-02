# Data Contract

The public ViFinQA release contains three source contracts:

- `code_stock.csv`: `Mã CK,Tên công ty`;
- `questions/questions.jsonl`: one `{id, question}` object per line;
- `financial_statements/TICKER/YEAR/DOCUMENT/*_extracted.txt`: UTF-8 OCR text.

Page boundaries use `===== PAGE N =====`. Detected tables are inline HTML. The adapter
maps `question` to `Question.text` and derives ticker, year, and report scope from the
path. Whole reports retain their original text and checksum. Parsed pages, tables, and
cells retain a `SourceSpan` with the source file, absolute lines, character offsets, and
page number.

The public release does not provide answer, program, evidence, difficulty, or normalized
table contracts. These fields must not be treated as gold labels.
