"""Loopback-only HTTP UI for reviewing annotation workbench bundles."""

# ruff: noqa: E501

from __future__ import annotations

import csv
import json
import secrets
import threading
import webbrowser
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any
from urllib.parse import parse_qs, urlparse

from finpandas.evaluation.workbench import REVIEW_FIELDS, VALID_DECISIONS

MAX_REQUEST_BYTES = 1_000_000
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


class ReviewStore:
    """Thread-safe reader and atomic writer for one workbench review file."""

    def __init__(self, bundle_root: Path | str) -> None:
        self.root = Path(bundle_root).resolve()
        self.review_path = self.root / "review.csv"
        self.manifest_path = self.root / "manifest.json"
        if not self.review_path.is_file() or not self.manifest_path.is_file():
            raise FileNotFoundError("Workbench requires review.csv and manifest.json.")
        self._lock = threading.Lock()
        self._validate_manifest()

    def _validate_manifest(self) -> None:
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        if manifest.get("review_file") != self.review_path.name:
            raise ValueError("Workbench manifest points to a different review file.")

    def _read_rows(self) -> list[dict[str, str]]:
        with self.review_path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            missing = set(REVIEW_FIELDS) - set(reader.fieldnames or ())
            if missing:
                raise ValueError(f"Review CSV is missing columns: {sorted(missing)}")
            return [{field: row.get(field, "") for field in REVIEW_FIELDS} for row in reader]

    @staticmethod
    def _status(rows: list[dict[str, str]]) -> str:
        decisions = {row["decision"].strip().casefold() for row in rows}
        if "accept" in decisions:
            return "annotated"
        if "skip" in decisions:
            return "skipped"
        return "pending"

    def snapshot(self) -> dict[str, Any]:
        """Return grouped questions and progress without exposing filesystem paths."""
        with self._lock:
            rows = self._read_rows()
        grouped: dict[int, list[dict[str, str]]] = {}
        for row in rows:
            grouped.setdefault(int(row["question_id"]), []).append(row)
        questions: list[dict[str, Any]] = []
        counts = {"pending": 0, "annotated": 0, "skipped": 0}
        for question_id, candidates in grouped.items():
            status = self._status(candidates)
            counts[status] += 1
            first = candidates[0]
            questions.append(
                {
                    "question_id": question_id,
                    "question": first["question"],
                    "stratum": first["stratum"],
                    "operation": first["operation"],
                    "tickers": first["tickers"],
                    "periods": first["periods"],
                    "status": status,
                    "candidates": [
                        {
                            key: row[key]
                            for key in (
                                "table_rank",
                                "table_id",
                                "report_id",
                                "table_score",
                                "page",
                                "title",
                                "suggested_rows",
                                "evidence_csv",
                                "decision",
                                "selected_rows",
                                "notes",
                            )
                        }
                        for row in candidates
                    ],
                }
            )
        return {"counts": counts, "questions": questions}

    @staticmethod
    def _validate_selected_rows(value: str, question_id: int) -> None:
        if not value.strip():
            return
        try:
            rows = [int(item.strip()) for item in value.split(";") if item.strip()]
        except ValueError as error:
            raise ValueError(
                f"Question {question_id} has invalid selected_rows {value!r}."
            ) from error
        if any(row < 0 for row in rows) or len(rows) != len(set(rows)):
            raise ValueError(f"Question {question_id} has invalid or duplicate row indices.")

    def update_question(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Update mutable cells for exactly one question and append an audit event."""
        question_id = int(payload.get("question_id", -1))
        updates = payload.get("candidates")
        if not isinstance(updates, list):
            raise ValueError("candidates must be a list.")
        with self._lock:
            rows = self._read_rows()
            question_rows = [row for row in rows if int(row["question_id"]) == question_id]
            if not question_rows:
                raise KeyError(f"Unknown question ID: {question_id}")
            expected = {(row["table_rank"], row["table_id"]): row for row in question_rows}
            if len(updates) != len(expected):
                raise ValueError("Every candidate for the question must be submitted exactly once.")
            before = [dict(row) for row in question_rows]
            seen: set[tuple[str, str]] = set()
            for update in updates:
                if not isinstance(update, dict):
                    raise ValueError("Each candidate update must be an object.")
                key = (str(update.get("table_rank", "")), str(update.get("table_id", "")))
                if key not in expected or key in seen:
                    raise ValueError(f"Unknown or duplicate candidate key: {key!r}.")
                seen.add(key)
                decision = str(update.get("decision", "")).strip().casefold()
                selected_rows = str(update.get("selected_rows", "")).strip()
                notes = str(update.get("notes", "")).strip()
                if decision not in VALID_DECISIONS:
                    raise ValueError(f"Invalid decision {decision!r}.")
                if decision == "accept" and not key[1]:
                    raise ValueError("Cannot accept a candidate without a table ID.")
                if len(notes) > 2_000:
                    raise ValueError("Notes cannot exceed 2,000 characters.")
                self._validate_selected_rows(selected_rows, question_id)
                expected[key].update(decision=decision, selected_rows=selected_rows, notes=notes)
            decisions = {row["decision"] for row in question_rows}
            if "accept" in decisions and "skip" in decisions:
                raise ValueError("A question cannot contain both accept and skip decisions.")
            if sum(row["decision"] == "skip" for row in question_rows) > 1:
                raise ValueError("A question can contain at most one skip decision.")
            self._write_rows(rows)
            self._append_history(question_id, before, question_rows)
        return {"question_id": question_id, "status": self._status(question_rows)}

    def _write_rows(self, rows: list[dict[str, str]]) -> None:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8-sig",
            newline="",
            dir=self.root,
            prefix=".review-",
            suffix=".csv",
            delete=False,
        ) as file:
            temporary = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=REVIEW_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        try:
            temporary.replace(self.review_path)
        except OSError:
            temporary.unlink(missing_ok=True)
            raise

    def _append_history(
        self,
        question_id: int,
        before: list[dict[str, str]],
        after: list[dict[str, str]],
    ) -> None:
        mutable = ("table_rank", "table_id", "decision", "selected_rows", "notes")
        event = {
            "saved_at": datetime.now(UTC).isoformat(),
            "question_id": question_id,
            "before": [{key: row[key] for key in mutable} for row in before],
            "after": [{key: row[key] for key in mutable} for row in after],
        }
        with (self.root / "review_history.jsonl").open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")

    def evidence(self, relative_path: str) -> dict[str, Any]:
        """Load one bundle-owned CSV preview with path traversal protection."""
        relative = Path(relative_path)
        candidate = (self.root / relative).resolve()
        tables_root = (self.root / "tables").resolve()
        if tables_root not in candidate.parents or candidate.suffix.casefold() != ".csv":
            raise ValueError("Evidence path must reference a workbench table CSV.")
        if not candidate.is_file():
            raise FileNotFoundError(relative_path)
        with candidate.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            values = list(reader)
        return {"path": relative.as_posix(), "header": values[0], "rows": values[1:]}


class WorkbenchHTTPServer(ThreadingHTTPServer):
    """Typed HTTP server carrying isolated workbench state."""

    store: ReviewStore
    token: str


class WorkbenchRequestHandler(BaseHTTPRequestHandler):
    """Small JSON API and embedded single-page review client."""

    server: WorkbenchHTTPServer

    def _headers(self, content_type: str, length: int) -> None:
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'",
        )

    def _send(self, status: HTTPStatus, payload: bytes, content_type: str) -> None:
        self.send_response(status)
        self._headers(content_type, len(payload))
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, status: HTTPStatus, value: Any) -> None:
        payload = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self._send(status, payload, "application/json; charset=utf-8")

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                html = UI_HTML.replace("__TOKEN__", self.server.token).encode("utf-8")
                self._send(HTTPStatus.OK, html, "text/html; charset=utf-8")
            elif parsed.path == "/health":
                self._json(HTTPStatus.OK, {"status": "ok"})
            elif parsed.path == "/api/review":
                self._json(HTTPStatus.OK, self.server.store.snapshot())
            elif parsed.path == "/api/evidence":
                relative = parse_qs(parsed.query).get("path", [""])[0]
                self._json(HTTPStatus.OK, self.server.store.evidence(relative))
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
        except (ValueError, FileNotFoundError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def do_POST(self) -> None:
        if self.path != "/api/review":
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        if self.headers.get("X-Workbench-Token") != self.server.token:
            self._json(HTTPStatus.FORBIDDEN, {"error": "invalid_token"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > MAX_REQUEST_BYTES:
                raise ValueError("Invalid request size.")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Request body must be an object.")
            self._json(HTTPStatus.OK, self.server.store.update_question(payload))
        except KeyError as error:
            self._json(HTTPStatus.NOT_FOUND, {"error": str(error)})
        except OSError as error:
            self._json(
                HTTPStatus.CONFLICT,
                {"error": f"Cannot save review file; close spreadsheet editors: {error}"},
            )
        except (ValueError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def log_message(self, format: str, *args: object) -> None:
        return


def create_workbench_server(
    bundle_root: Path | str,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> WorkbenchHTTPServer:
    """Create a loopback-only server; use port 0 in tests for an ephemeral port."""
    if host not in LOOPBACK_HOSTS:
        raise ValueError("Annotation UI may bind only to a loopback host.")
    if not 0 <= port <= 65_535:
        raise ValueError("port must be between 0 and 65535.")
    server = WorkbenchHTTPServer((host, port), WorkbenchRequestHandler)
    server.store = ReviewStore(bundle_root)
    server.token = secrets.token_hex(24)
    return server


def serve_annotation_workbench(
    bundle_root: Path | str,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    open_browser: bool = True,
) -> None:
    """Serve the review UI until interrupted by the user."""
    server = create_workbench_server(bundle_root, host=host, port=port)
    actual_port = int(server.server_address[1])
    url = f"http://{host}:{actual_port}/"
    print(f"Annotation workbench: {url}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


UI_HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FinPandas Annotation Workbench</title>
<style>
:root{font-family:Inter,Segoe UI,sans-serif;color:#172033;background:#f4f6fa}*{box-sizing:border-box}
body{margin:0}header{height:64px;background:#10243e;color:white;display:flex;align-items:center;padding:0 22px;gap:18px}
header h1{font-size:18px;margin:0}.stats{display:flex;gap:9px}.pill{background:#294664;padding:5px 9px;border-radius:13px;font-size:12px}
.layout{display:grid;grid-template-columns:310px 1fr;height:calc(100vh - 64px)}aside{background:white;border-right:1px solid #dce2ea;overflow:auto}
.filters{position:sticky;top:0;background:white;padding:12px;border-bottom:1px solid #e4e8ee;z-index:2}.filters input,.filters select{width:100%;padding:8px;margin-bottom:7px}
.qitem{padding:10px 13px;border-bottom:1px solid #edf0f4;cursor:pointer}.qitem:hover,.qitem.active{background:#eaf2ff}.qitem small{color:#65758b}
main{overflow:auto;padding:20px}.question{background:white;border-radius:9px;padding:18px;box-shadow:0 1px 3px #ccd4df;margin-bottom:14px}.question h2{margin:0 0 10px;font-size:20px}
.meta{color:#64748b;font-size:13px}.candidate{background:white;border:1px solid #dce2ea;border-radius:9px;margin:12px 0;overflow:hidden}.candidate.accept{border:2px solid #159447}.candidate.reject{opacity:.72}.candidate-head{padding:12px 14px;background:#f8fafc;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.candidate-head strong{flex:1}.controls{display:grid;grid-template-columns:150px 1fr 2fr;gap:10px;padding:12px 14px}.controls input,.controls select{padding:7px}.evidence{overflow:auto;max-height:380px;border-top:1px solid #e5e9ef}
table{border-collapse:collapse;white-space:nowrap;font-size:12px;width:100%}th,td{border:1px solid #d9dee7;padding:6px 8px;text-align:left}th{position:sticky;top:0;background:#dfeafa;z-index:1}tr.selected-row{background:#fff3bd}
button{border:0;border-radius:6px;padding:8px 13px;cursor:pointer;background:#dce6f2}button.primary{background:#1769d2;color:white}.actions{position:sticky;bottom:0;background:#f4f6fa;padding:12px 0;display:flex;gap:10px}.message{padding:8px;color:#1769d2}.hidden{display:none}
@media(max-width:800px){.layout{grid-template-columns:1fr}aside{height:220px}.controls{grid-template-columns:1fr}}
</style></head><body>
<header><h1>FinPandas Annotation Workbench</h1><div class="stats" id="stats"></div></header>
<div class="layout"><aside><div class="filters"><input id="search" placeholder="Tìm câu hỏi hoặc ID"><select id="filter"><option value="all">Tất cả</option><option value="pending">Pending</option><option value="annotated">Annotated</option><option value="skipped">Skipped</option></select></div><div id="questions"></div></aside>
<main><div id="empty">Đang tải...</div><div id="workspace" class="hidden"><section class="question"><h2 id="qtitle"></h2><div id="qtext"></div><p class="meta" id="qmeta"></p></section><div id="candidates"></div><div class="actions"><button id="skip">Skip question</button><button class="primary" id="save">Lưu</button><button class="primary" id="next">Lưu & câu tiếp theo</button><span class="message" id="message"></span></div></div></main></div>
<script>
const TOKEN='__TOKEN__';let state={questions:[],counts:{}},current=null;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function load(){state=await (await fetch('/api/review')).json();renderList();renderStats();if(!current&&state.questions.length)select(state.questions[0].question_id)}
function renderStats(){document.getElementById('stats').innerHTML=['pending','annotated','skipped'].map(k=>`<span class="pill">${k}: ${state.counts[k]||0}</span>`).join('')}
function visible(){const s=document.getElementById('search').value.toLowerCase(),f=document.getElementById('filter').value;return state.questions.filter(q=>(f==='all'||q.status===f)&&(`${q.question_id} ${q.question}`).toLowerCase().includes(s))}
function renderList(){document.getElementById('questions').innerHTML=visible().map(q=>`<div class="qitem ${q.question_id===current?'active':''}" onclick="select(${q.question_id})"><b>#${q.question_id}</b> <small>${esc(q.status)}</small><div>${esc(q.question.slice(0,90))}</div></div>`).join('')}
function select(id){current=id;const q=state.questions.find(x=>x.question_id===id);if(!q)return;document.getElementById('empty').classList.add('hidden');document.getElementById('workspace').classList.remove('hidden');document.getElementById('qtitle').textContent=`Question ${q.question_id}`;document.getElementById('qtext').textContent=q.question;document.getElementById('qmeta').textContent=`${q.operation} · ${q.tickers||'no ticker'} · ${q.periods||'no period'} · ${q.stratum}`;document.getElementById('candidates').innerHTML=q.candidates.map((c,i)=>card(c,i)).join('');renderList();q.candidates.forEach((c,i)=>{if(c.evidence_csv)loadEvidence(c.evidence_csv,i)})}
function card(c,i){return `<section class="candidate ${esc(c.decision)}" id="card-${i}"><div class="candidate-head"><b>#${esc(c.table_rank)}</b><strong>${esc(c.table_id)}</strong><span>page ${esc(c.page)}</span><span>score ${esc(c.table_score)}</span></div><div class="candidate-head">${esc(c.title||'Untitled')}</div><div class="controls"><select data-i="${i}" class="decision" onchange="styleCard(${i},this.value)"><option value="" ${c.decision===''?'selected':''}>Pending</option><option value="accept" ${c.decision==='accept'?'selected':''}>Accept</option><option value="reject" ${c.decision==='reject'?'selected':''}>Reject</option><option value="skip" ${c.decision==='skip'?'selected':''}>Skip</option></select><input class="rows" data-i="${i}" value="${esc(c.selected_rows)}" placeholder="Rows; gợi ý ${esc(c.suggested_rows)}"><input class="notes" data-i="${i}" value="${esc(c.notes)}" placeholder="Ghi chú"></div><div class="evidence" id="evidence-${i}">Đang tải evidence...</div></section>`}
function styleCard(i,v){document.getElementById(`card-${i}`).className=`candidate ${v}`}
async function loadEvidence(path,i){const r=await fetch(`/api/evidence?path=${encodeURIComponent(path)}`),d=await r.json();if(!r.ok){document.getElementById(`evidence-${i}`).textContent=d.error;return}const q=state.questions.find(x=>x.question_id===current),selected=(q.candidates[i].selected_rows||'').split(';');document.getElementById(`evidence-${i}`).innerHTML=`<table><thead><tr>${d.header.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${d.rows.map(row=>`<tr class="${selected.includes(row[0])?'selected-row':''}">${row.map(x=>`<td>${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody></table>`}
function payload(){const q=state.questions.find(x=>x.question_id===current);return {question_id:current,candidates:q.candidates.map((c,i)=>({...c,decision:document.querySelector(`.decision[data-i="${i}"]`).value,selected_rows:document.querySelector(`.rows[data-i="${i}"]`).value,notes:document.querySelector(`.notes[data-i="${i}"]`).value}))}}
async function save(goNext=false){const r=await fetch('/api/review',{method:'POST',headers:{'Content-Type':'application/json','X-Workbench-Token':TOKEN},body:JSON.stringify(payload())}),d=await r.json();const m=document.getElementById('message');if(!r.ok){m.textContent=`Lỗi: ${d.error}`;return}m.textContent='Đã lưu';const old=current;await load();if(goNext){const list=visible(),i=list.findIndex(q=>q.question_id===old);if(list.length)select(list[Math.min(i+1,list.length-1)].question_id)}else select(old)}
document.getElementById('save').onclick=()=>save(false);document.getElementById('next').onclick=()=>save(true);document.getElementById('skip').onclick=()=>{document.querySelectorAll('.decision').forEach((e,i)=>{e.value=i===0?'skip':'';styleCard(i,e.value)})};document.getElementById('search').oninput=renderList;document.getElementById('filter').onchange=renderList;load();
</script></body></html>"""
