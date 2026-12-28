"""Small browser dashboard for the Topic 10 validation pipeline."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from src.common.samples import CASES
from src.common.trace import Tracer
from src.task4_quarantine.quarantine import Rejected, validate
from src.task5_metrics.metrics import measure

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Topic 10 | Validation Dashboard</title>
<style>
:root{font-family:Inter,system-ui,Arial;color:#172033;background:#f4f6fb}*{box-sizing:border-box}
body{margin:0}.wrap{max-width:1080px;margin:38px auto;padding:0 20px}.hero{background:#18243b;color:white;padding:28px;border-radius:18px}
h1{margin:0 0 8px;font-size:28px}.muted{color:#aebbd0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:18px 0}
.card{background:white;padding:18px;border:1px solid #e5e9f1;border-radius:14px;box-shadow:0 3px 12px #14213d08}
.metric{font-size:26px;font-weight:750;margin-top:7px}.label{font-size:13px;color:#64748b}
section{background:white;padding:20px;border-radius:14px;margin:16px 0;border:1px solid #e5e9f1}
button,select{padding:10px 14px;border:1px solid #cbd5e1;border-radius:9px;background:#fff;font:inherit}
button{background:#3157d5;color:white;border:0;cursor:pointer}button:hover{background:#2446b8}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.status{font-weight:700}.pass{color:#13834b}.fail{color:#c0392b}
pre{white-space:pre-wrap;background:#f6f8fc;padding:14px;border-radius:10px;overflow:auto;font-size:13px}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #edf0f5;font-size:14px}
footer{font-size:12px;color:#64748b;margin:20px 2px}
</style></head><body><main class="wrap">
<div class="hero"><h1>Topic 10 — Validation Dashboard</h1><div class="muted">Validator chain · business rules · safety checks · quarantine · metrics</div></div>
<div class="grid">
<div class="card"><div class="label">Validators in chain</div><div class="metric">7</div></div>
<div class="card"><div class="label">Metrics sample size</div><div class="metric">100 runs</div></div>
<div class="card"><div class="label">Output policy</div><div class="metric">Fail closed</div></div>
<div class="card"><div class="label">Data source</div><div class="metric">Synthetic</div></div>
</div>
<section><h2>Validator pass rates</h2><p class="label">Deterministic simulation over 100 synthetic payload selections. Not live model output.</p>
<button onclick="loadMetrics()">Refresh metrics</button><div id="metrics" style="margin-top:14px">Loading…</div></section>
<section><h2>Test a sample payload</h2><div class="row"><select id="case">
<option value="good">Valid ticket</option><option value="secret">Secret detected</option><option value="pii">PII detected</option>
<option value="schema">Invalid schema</option><option value="range">Severity out of range</option><option value="customer">Unknown customer</option>
<option value="banned">Banned phrase</option><option value="owner">Critical ticket without owner</option><option value="parse">Invalid JSON</option>
</select><button onclick="runCheck()">Run validation</button></div><div id="result" style="margin-top:14px">Choose a sample and run validation.</div></section>
<section><h2>How the pipeline works</h2><ol><li>Check secrets and personally identifiable information.</li><li>Check schema and business rules in a fixed order.</li><li>Stop at the first failed validator.</li><li>Write rejected data to the quarantine folder after redaction.</li><li>Return only validated payloads.</li></ol></section>
<footer>Topic 10 practical assessment · synthetic demonstration only · no API key is required for this dashboard.</footer>
</main><script>
async function loadMetrics(){const el=document.getElementById('metrics');el.textContent='Calculating…';try{const d=await (await fetch('/api/metrics')).json();let rows=Object.entries(d.pass_rate_pct).map(([k,v])=>'<tr><td>'+k+'</td><td>'+v.toFixed(1)+'%</td></tr>').join('');el.innerHTML='<p><b>Overall pass rate:</b> '+d.overall_pass_pct.toFixed(1)+'% · <b>Runs:</b> '+d.runs+'</p><table><tr><th>Validator</th><th>Pass rate</th></tr>'+rows+'</table>';}catch(e){el.textContent='Could not load metrics: '+e}}
async function runCheck(){const c=document.getElementById('case').value;const el=document.getElementById('result');el.textContent='Running…';try{const d=await (await fetch('/api/validate?case='+encodeURIComponent(c))).json();el.innerHTML='<p class="status '+(d.ok?'pass':'fail')+'">'+(d.ok?'PASS — validated output':'BLOCKED — '+d.rule)+'</p><pre>'+JSON.stringify(d,null,2)+'</pre>';}catch(e){el.textContent='Request failed: '+e}}
loadMetrics();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type="application/json; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            return self.respond(200, HTML, "text/html; charset=utf-8")
        if parsed.path == "/health":
            return self.respond(200, '{"status":"ok"}')
        if parsed.path == "/api/metrics":
            return self.respond(200, json.dumps(measure(100)))
        if parsed.path == "/api/validate":
            case = parse_qs(parsed.query).get("case", ["good"])[0]
            if case not in CASES and case != "parse":
                return self.respond(400, json.dumps({"ok": False, "error": "Unknown sample"}))
            raw = "not json" if case == "parse" else json.dumps(CASES[case])
            try:
                result = validate(raw, Tracer("dashboard"))
                return self.respond(200, json.dumps({"ok": True, "payload": result}, indent=2))
            except Rejected as exc:
                return self.respond(200, json.dumps({"ok": False, "rule": exc.rule,
                    "reason": str(exc), "quarantined": True}, indent=2))
        return self.respond(404, '{"error":"not found"}')

    def log_message(self, fmt, *args):
        # Avoid logging request data or payloads to stdout.
        return

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Topic 10 dashboard listening on port {port}", flush=True)
    server.serve_forever()
