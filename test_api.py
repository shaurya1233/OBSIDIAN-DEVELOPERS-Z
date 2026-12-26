import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import app

# example.com is reserved for tests
GOOD = {"ref": "OD-1", "name": "Test", "email": "test@example.com", "brief": "Hello", "website": ""}


class Quiet(app.Handler):
    def log_message(self, *args):
        pass


class EnquiryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ["ENQUIRY_FILE"] = os.path.join(cls.tmp.name, "enquiries.jsonl")
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def status(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        request = Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urlopen(request) as response:
                return response.status
        except HTTPError as error:
            error.close()
            return error.code

    def test_valid_enquiry(self):
        self.assertEqual(self.status("/api/enquiry", GOOD), 200)

    def test_bad_email(self):
        self.assertEqual(self.status("/api/enquiry", {**GOOD, "email": "nope"}), 400)

    def test_spam_trap(self):
        self.assertEqual(self.status("/api/enquiry", {**GOOD, "website": "spam"}), 400)

    def test_pages_served(self):
        self.assertEqual(self.status("/about/"), 200)
        self.assertEqual(self.status("/projects/"), 200)

    def test_source_files_hidden(self):
        self.assertEqual(self.status("/app.py"), 404)
        self.assertEqual(self.status("/.gitignore"), 404)


if __name__ == "__main__":
    unittest.main()
