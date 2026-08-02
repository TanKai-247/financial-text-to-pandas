from __future__ import annotations

import csv
import json
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from finpandas.evaluation import REVIEW_FIELDS, ReviewStore, create_workbench_server


def _bundle(root: Path) -> Path:
    root.mkdir()
    (root / "tables").mkdir()
    manifest = {"review_file": "review.csv", "schema_version": "1.0"}
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    row = {field: "" for field in REVIEW_FIELDS}
    row.update(
        question_id="1",
        question="Doanh thu ACB năm 2022?",
        stratum="lookup|company:one",
        operation="lookup",
        tickers="ACB",
        periods="2022",
        table_rank="1",
        table_id="report-1|table_2",
        report_id="report-1",
        table_score="1.0",
        page="3",
        title="Kết quả kinh doanh",
        suggested_rows="8",
        evidence_csv="tables/q0001.csv",
    )
    with (root / "review.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=REVIEW_FIELDS)
        writer.writeheader()
        writer.writerow(row)
    (root / "tables" / "q0001.csv").write_text(
        "__source_row_index,Chỉ tiêu,2022\n8,Doanh thu,100\n", encoding="utf-8-sig"
    )
    return root


def _payload() -> dict[str, object]:
    return {
        "question_id": 1,
        "candidates": [
            {
                "table_rank": "1",
                "table_id": "report-1|table_2",
                "decision": "accept",
                "selected_rows": "8",
                "notes": "verified",
            }
        ],
    }


def test_review_store_saves_atomically_and_appends_history(tmp_path: Path) -> None:
    store = ReviewStore(_bundle(tmp_path / "bundle"))
    assert store.snapshot()["counts"] == {"pending": 1, "annotated": 0, "skipped": 0}
    result = store.update_question(_payload())
    assert result == {"question_id": 1, "status": "annotated"}
    candidate = store.snapshot()["questions"][0]["candidates"][0]
    assert candidate["decision"] == "accept"
    assert candidate["selected_rows"] == "8"
    history = (store.root / "review_history.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(history) == 1
    assert json.loads(history[0])["question_id"] == 1


def test_http_api_requires_token_and_serves_evidence(tmp_path: Path) -> None:
    server = create_workbench_server(_bundle(tmp_path / "bundle"), port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with urlopen(f"{base}/health", timeout=5) as response:
            assert json.load(response) == {"status": "ok"}
        with urlopen(f"{base}/api/evidence?path=tables/q0001.csv", timeout=5) as response:
            evidence = json.load(response)
        assert evidence["rows"] == [["8", "Doanh thu", "100"]]

        body = json.dumps(_payload()).encode()
        denied = Request(
            f"{base}/api/review",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with pytest.raises(HTTPError) as failure:
            urlopen(denied, timeout=5)
        assert failure.value.code == 403

        accepted = Request(
            f"{base}/api/review",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "X-Workbench-Token": server.token,
            },
        )
        with urlopen(accepted, timeout=5) as response:
            assert json.load(response)["status"] == "annotated"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_server_rejects_non_loopback_binding(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="loopback"):
        create_workbench_server(_bundle(tmp_path / "bundle"), host="0.0.0.0")
