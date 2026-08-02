# Local annotation web UI

Start the reviewer against an existing evidence bundle:

```powershell
python -m finpandas serve-annotation-workbench `
  --bundle-root data/development/workbench_v1 `
  --port 8765
```

The command opens `http://127.0.0.1:8765/`. It deliberately cannot bind to a public
network interface. Use `--no-open-browser` when running from a terminal-only session.

The UI supports question search and status filters, candidate decisions, original row
indices, notes, progress counts, and save-and-next navigation. Evidence CSVs are rendered
inside the page. Multiple tables can be accepted for one question.

Every save replaces `review.csv` atomically and appends a before/after event to
`review_history.jsonl`. Close Excel or another spreadsheet editor before saving if it
locks the CSV on Windows. A random per-process token protects write requests; restarting
the server issues a new token without changing existing decisions.

After review, stop the server with Ctrl+C and run `apply-annotation-review` as described
in [annotation_workbench.md](annotation_workbench.md). The web server edits only the
review CSV; the validated annotation JSON remains a separate explicit import step.
