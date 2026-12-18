"""server.py — local-only HTTP server on 127.0.0.1:18860 (stdlib)."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import analyze, demo_analysis
from .web import pagina_html


def make_server(port=18860):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                self._send(200, pagina_html(), "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._send(200, json.dumps({"ok": True, "agente": "ara1886", "porta": 18860}))
            elif self.path == "/api/demo":
                self._send(200, json.dumps(demo_analysis()))
            else:
                self._send(404, json.dumps({"error": "not found"}))

        def do_POST(self):
            if self.path != "/api/build":
                self._send(404, json.dumps({"error": "not found"}))
                return
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 1_000_000)
                payload = json.loads(self.rfile.read(length) or b"{}")
                self._send(200, json.dumps(analyze(payload)))
            except Exception as exc:  # noqa: BLE001 - report to client
                self._send(400, json.dumps({"error": str(exc)}))

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve():
    print("ARA 1886 Offline Travel Kit Builder at http://127.0.0.1:18860 (local only)")
    make_server().serve_forever()
