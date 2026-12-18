import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from .core import analyze, demo_request
from .web import PAGE

PORT = 19060


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, ctype, body):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/":
            self._send(200, "text/html; charset=utf-8", PAGE)
        elif self.path == "/api/health":
            self._send(200, "application/json", json.dumps({"ok": True, "agente": "ara1906", "porta": PORT}))
        elif self.path == "/api/demo":
            self._send(200, "application/json", json.dumps(analyze(demo_request()), ensure_ascii=False))
        else:
            self._send(404, "application/json", json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/analyze":
            self._send(404, "application/json", json.dumps({"error": "not found"}))
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length).decode("utf-8"))
            self._send(200, "application/json", json.dumps(analyze(req), ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001 - report as 400
            self._send(400, "application/json", json.dumps({"error": str(exc)}))

    def log_message(self, *args):
        pass


def serve():
    print("ARA 1906 Fermentation Logbook at http://127.0.0.1:%d" % PORT)
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
