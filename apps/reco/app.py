"""JSON HTTP API for course recommendations (Python standard library only)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import json
from recommender import Recommender

engine = Recommender()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        payload = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Length", str(len(payload)))
        self.end_headers(); self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type"); self.end_headers()

    def do_POST(self):
        if urlparse(self.path).path != "/_load": return self._send(404, {"error":"not found"})
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            return self._send(200, engine.load(data.get("courses", []), data.get("events", [])))
        except (ValueError, TypeError) as exc: return self._send(400, {"error":str(exc)})

    def do_GET(self):
        parsed = urlparse(self.path); q = parse_qs(parsed.query)
        try: k = max(1, min(50, int(q.get("k", [8])[0])))
        except ValueError: return self._send(400, {"error":"k must be an integer"})
        if parsed.path == "/health": return self._send(200, {"ok":True, "courses":len(engine.courses)})
        if parsed.path == "/recommend/user": items = engine.user(q.get("user_id", [""])[0], k)
        elif parsed.path == "/recommend/similar": items = engine.similar(q.get("course_id", [""])[0], k)
        elif parsed.path == "/recommend/skillgap":
            body = q; items = engine.skillgap(body.get("user_skills", [])[0].split(",") if body.get("user_skills") else [],
                                             body.get("target_skills", [])[0].split(",") if body.get("target_skills") else [], k)
        else: return self._send(404, {"error":"not found"})
        return self._send(200, {"items":items})

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
