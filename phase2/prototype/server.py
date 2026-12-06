#!/usr/bin/env python3
"""Local server for the Phase Two Accessible Sanctuary prototype.

Standard library only. Serves static files and read-only example data.
It stores nothing, sets no cookies, makes no outside requests, and does not
log client addresses. Binds to 127.0.0.1 by default.

    python3 phase2/prototype/server.py [--port 8765] [--host 127.0.0.1]
"""
import argparse
import mimetypes
import pathlib
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
STATIC = HERE / "static"
EXAMPLES = HERE.parent / "examples"
# URL prefix -> (directory, allowed file names or None for all)
ROUTES = {
    "/static/": (STATIC, None),
    "/data/": (EXAMPLES, {"example-findings.json", "prototype-accounting.json", "swarm-mock-runs.json"}),
}
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
HEADERS = {
    "Content-Security-Policy": CSP,
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


def resolve(path):
    """Map a URL path to a file under an allowed directory, or None."""
    path = path.split("?", 1)[0].split("#", 1)[0]
    if path in ("/", "/index.html"):
        return STATIC / "index.html"
    for prefix, (root, allowed) in ROUTES.items():
        if path.startswith(prefix):
            name = path[len(prefix):]
            if not name or "/" in name or "\\" in name or name.startswith(".") or "%" in name:
                return None
            if allowed is not None and name not in allowed:
                return None
            f = (root / name).resolve()
            if f.parent == root.resolve() and f.is_file():
                return f
            return None
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "SanctuaryPrototype"
    sys_version = ""

    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", head=False):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in HEADERS.items():
            self.send_header(k, v)
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def _serve(self, head):
        if self.path.split("?", 1)[0] == "/healthz":
            return self._send(200, b"ok\n", head=head)
        f = resolve(self.path)
        if f is None:
            return self._send(404, b"Not found\n", head=head)
        ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/json", "application/javascript"):
            ctype += "; charset=utf-8"
        self._send(200, f.read_bytes(), ctype, head)

    def do_GET(self):
        self._serve(False)

    def do_HEAD(self):
        self._serve(True)

    def _no(self):
        self._send(405, b"Read-only server. Nothing can be sent to it.\n")

    do_POST = do_PUT = do_DELETE = do_PATCH = _no

    def log_message(self, fmt, *args):  # no client addresses in logs
        sys.stderr.write("%s\n" % (fmt % args))


def make_server(host="127.0.0.1", port=8765):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = make_server(a.host, a.port)
    print("Sanctuary prototype at http://%s:%d/  (Ctrl+C to stop)" % (a.host, srv.server_address[1]))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
