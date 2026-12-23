#!/usr/bin/env python3
"""Local web UI (stdlib only): upload a receipt photo, see VisionPsy2's raw
reading, the arithmetic verdict, and correct/confirm before saving to ledger.
Run: python3 src/web.py  ->  http://127.0.0.1:8090  (llama-server on :8080)
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from strukaman import check

ROOT = Path(__file__).resolve().parent.parent
PAGE = """<!doctype html><meta charset=utf-8><title>StrukAman</title>
<style>body{font-family:system-ui;max-width:760px;margin:2rem auto;padding:0 1rem}
.verdict{font-size:1.4rem;font-weight:700}.ACCEPT{color:green}.HUMAN_CONFIRM{color:#b26a00}
.NEED_RETAKE{color:#c00}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.3rem .6rem}
pre{background:#111;color:#eee;padding:1rem;overflow:auto}</style>
<h1>StrukAman — cek struk warung, 100% lokal</h1>
<p>Foto struk dibaca oleh <b>QVAC VisionPsy2-850M</b> di perangkat ini.
Kode hanya memeriksa hitungan: kalau total tidak cocok, buram, atau ada yang
tidak terbaca, aplikasi <b>berhenti dan minta manusia memeriksa</b> — tidak
pernah mengarang angka.</p>
<form method=post enctype=multipart/form-data>
<input type=file name=photo accept=image/* required>
<button>Cek struk</button></form>{result}"""

def render(r):
    rows = "".join(f"<tr><td>{i['name']}</td><td>{i['qty']}</td><td>Rp{i['price']:,}</td>"
                   f"<td>Rp{i['line_total']:,}</td></tr>" if i['price'] is not None else
                   f"<tr><td>{i['name']}</td><td colspan=3>tidak terbaca</td></tr>"
                   for i in r.get("items", []))
    return (f"<p class='verdict {r['verdict']}'>{r['verdict']}</p><p>{r['reason']}</p>"
            f"<table><tr><th>Item<th>Qty<th>Harga<th>Jumlah</tr>{rows}</table>"
            f"<p>Hitungan item: Rp{r['computed_total']:,} · Total tercetak: "
            f"{('Rp{:,}'.format(r['printed_total'])) if r['printed_total'] is not None else '—'}"
            f" · {r['latency_s']}s lokal</p>"
            f"<h3>Jawaban mentah VisionPsy2</h3><pre>{r['model_raw']}</pre>")

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(PAGE.format(result=""))
    def do_POST(self):
        n = int(self.headers["Content-Length"]); body = self.rfile.read(n)
        # minimal multipart extraction: first file part payload
        start = body.find(b"\r\n\r\n") + 4
        end = body.rfind(b"\r\n--")
        p = ROOT / "results" / "upload.png"; p.parent.mkdir(exist_ok=True)
        p.write_bytes(body[start:end])
        try:
            self._send(PAGE.format(result=render(check(p))))
        except Exception as e:
            self._send(PAGE.format(result=f"<p class='verdict NEED_RETAKE'>Model lokal tidak terjangkau: {e}</p>"))
    def _send(self, html):
        b = html.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("StrukAman UI: http://127.0.0.1:8090")
    HTTPServer(("127.0.0.1", 8090), H).serve_forever()
