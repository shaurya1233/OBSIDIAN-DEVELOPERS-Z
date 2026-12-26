"""Local preview server with an enquiry endpoint (GitHub Pages does not run Python)."""
import json, re, sqlite3
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import yaml

ROOT = Path(__file__).parent
PRIVATE = (".db", ".py", ".yaml", ".sql")

def validate(d):
    if not isinstance(d, dict): return False
    n, e, m = (str(d.get(k, "")).strip() for k in ("name", "email", "message"))
    return bool(0 < len(n) <= 100 and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", e) and 0 < len(m) <= 4000)

class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        if self.path.split("?")[0].lower().endswith(PRIVATE):
            self.send_error(404); return None
        return super().send_head()

    def do_POST(self):
        if self.path != "/api/enquiry": return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 10000: raise ValueError
            d = json.loads(self.rfile.read(size))
        except ValueError:
            return self.send_error(400)
        if not validate(d): return self.send_error(422)
        db = sqlite3.connect(self.server.db)
        with db:
            db.executescript((ROOT / "query.sql").read_text())
            db.execute("INSERT INTO enquiries(name,email,message) VALUES(?,?,?)", (d["name"], d["email"], d["message"]))
        db.close()
        self.send_response(201); self.end_headers()

if __name__ == "__main__":
    c = yaml.safe_load((ROOT / "config.yaml").read_text())
    s = ThreadingHTTPServer((c["host"], c["port"]), lambda *a: Handler(*a, directory=str(ROOT)))
    s.db = ROOT / c["database"]
    s.serve_forever()
