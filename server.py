#!/usr/bin/env python3
"""Remixer web server: serves the page and runs the engine.

POST /remix  JSON: {"prompt": "...", "duration": 30,
                    "files": [{"name": "song.mp3", "b64": "<base64 audio>"}, ... up to 3]}
Returns:     {"ok": true, "mp3": "/output/remix-XXXX.mp3", "info": {...}}

Rendering is synchronous and can take a while on CPU. One render at a
time; the page shows a working state until the file is ready.
"""
import base64, json, os, threading, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if self.path.startswith("/output/") and self.path.endswith(".mp3"):
            p = os.path.join(HERE, self.path.lstrip("/"))
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    return self._send(200, f.read(), "audio/mpeg")
        return self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/remix":
            return self._send(404, {"ok": False, "error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            req = json.loads(self.rfile.read(n) or b"{}")
            files = req.get("files", [])[:3]
            prompt = (req.get("prompt") or "").strip()
            duration = max(5, min(30, int(req.get("duration", 30))))
            if not files:
                return self._send(400, {"ok": False, "error": "add at least one song"})
            if not prompt:
                return self._send(400, {"ok": False, "error": "add a prompt"})
            job = uuid.uuid4().hex[:8]
            paths = []
            for i, f in enumerate(files):
                ext = os.path.splitext(f.get("name", "song.mp3"))[1] or ".mp3"
                p = os.path.join(OUT, f"ref-{job}-{i}{ext}")
                with open(p, "wb") as fh:
                    fh.write(base64.b64decode(f["b64"]))
                paths.append(p)
            if not LOCK.acquire(blocking=False):
                return self._send(429, {"ok": False, "error": "a render is already running, wait for it"})
            try:
                import engine
                info = engine.remix(paths, prompt, duration, os.path.join(OUT, f"remix-{job}"))
            finally:
                LOCK.release()
            return self._send(200, {"ok": True, "mp3": f"/output/remix-{job}.mp3", "info": info})
        except Exception as e:
            return self._send(500, {"ok": False, "error": str(e)})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"Remixer on http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
