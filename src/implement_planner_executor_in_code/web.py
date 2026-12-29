"""Minimal free-tier HTTP wrapper for the deterministic assessment demo."""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .contract import Plan, Step
from .core import DeterministicAdapter, execute_plan
from .evidence import result_record


ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "examples" / "implement_planner_executor_in_code.json"


def run_demo() -> dict:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    plan = Plan(
        data["correlation_id"],
        data["plan_id"],
        data["revision"],
        data["owner"],
        data["scope"],
        tuple(Step(item["name"], item.get("arguments", {})) for item in data["steps"]),
    )
    return result_record(execute_plan(plan, adapter=DeterministicAdapter()))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/health":
            body = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
        elif path == "/":
            body = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Planner-Executor Demo</title><style>
body{font:16px system-ui;max-width:760px;margin:48px auto;padding:0 20px;color:#20242b}
button{padding:10px 16px;border:0;border-radius:8px;background:#2457c5;color:white;cursor:pointer}
pre{white-space:pre-wrap;background:#f3f5f8;padding:16px;border-radius:8px;overflow:auto}
</style></head><body><h1>Planner-Executor Demo</h1>
<p>Run the deterministic assessment fixture. No external providers or personal data are used.</p>
<button id="run">Run demo</button><pre id="result">Ready.</pre>
<script>document.getElementById('run').onclick=async()=>{const out=document.getElementById('result');out.textContent='Running…';try{const r=await fetch('/run',{method:'POST'});const data=await r.json();out.textContent=JSON.stringify(data,null,2)}catch(e){out.textContent=String(e)}}</script>
</body></html>""".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        else:
            body = b'{"error":"not found"}'
            self.send_response(404)
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/run":
            body = b'{"error":"not found"}'
            self.send_response(404)
        else:
            try:
                body = json.dumps(run_demo(), indent=2).encode("utf-8")
                self.send_response(200)
            except Exception as exc:
                body = json.dumps({"error": str(exc)}).encode("utf-8")
                self.send_response(500)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
