"""Optional self-hosted server: serves the site and accepts POST /api/enquiry. Standard library only."""
import json
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
MAX_BODY = 20_000
LIMITS = {"ref": 64, "name": 120, "email": 254, "brief": 8000}
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PUBLIC = {".html", ".css", ".js", ".jpg", ".png", ".webp", ".ico", ".xml", ".webmanifest"}


def store_path():
    # Kept outside the served folder so enquiries can never be downloaded.
    return Path(os.environ.get("ENQUIRY_FILE", Path.home() / "obsidian-enquiries.jsonl"))


def validate(data):
    if not isinstance(data, dict):
        return "Expected a JSON object"
    if data.get("website"):
        return "Rejected"
    for field, limit in LIMITS.items():
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            return f"Invalid field: {field}"
    if not EMAIL.fullmatch(data["email"]):
        return "Invalid field: email"
    return None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        hidden = any(part.startswith(".") for part in path.split("/"))
        target = Path(self.translate_path(self.path))
        if target.is_dir():
            target = target / "index.html"
        if hidden or target.suffix.lower() not in PUBLIC:
            self.send_error(404)
            return None
        return super().send_head()

    def reply(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/enquiry":
            return self.reply(404, {"ok": False, "error": "Not found"})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"ok": False, "error": "Send JSON"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= MAX_BODY:
            return self.reply(413, {"ok": False, "error": "Body missing or too large"})
        try:
            data = json.loads(self.rfile.read(length))
        except ValueError:
            return self.reply(400, {"ok": False, "error": "Bad JSON"})
        error = validate(data)
        if error:
            return self.reply(400, {"ok": False, "error": error})
        with store_path().open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({field: data[field] for field in LIMITS}) + "\n")
        return self.reply(200, {"ok": True, "ref": data["ref"]})


if __name__ == "__main__":
    address = (os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000")))
    print(f"Serving on http://{address[0]}:{address[1]}")
    ThreadingHTTPServer(address, Handler).serve_forever()
