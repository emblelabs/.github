"""Offline checks. From the repository root run python3 -B -m unittest discover -s buyer-review/data."""
from email.message import Message
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fetch


class StudyFiles(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "inputs"
        self.item = fetch.manifest()["inbox"][0]

    def test_pinned_addresses_and_paths(self):
        files = fetch.manifest()
        self.assertEqual((len(files), sum(map(len, files.values()))), (7, 17))
        for study, items in files.items():
            self.assertRegex(study, "^[a-z]+$")
            names = set()
            for item in items:
                self.assertRegex(item["url"], r"^https://emblelabs\.com/assets/research/(?:[a-z0-9-]+/)?[a-z0-9_-]+\.(csv|zip)$")
                names.add(Path(item["url"]).name)
            self.assertEqual(len(names), len(items))
        with patch.object(Path, "read_text", return_value='{"other": []}'), self.assertRaises(ValueError):
            fetch.manifest()

    def test_no_redirect_or_login(self):
        self.assertIsNone(fetch.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org/"))
        for change in ("type", "encoding", "length", "url", "status", "ok"):
            response = BytesIO(b"ok")
            response.status = 302 if change == "status" else 200
            response.geturl = lambda: "https://example.org/" if change == "url" else self.item["url"]
            response.headers = Message()
            response.headers["Content-Type"] = "text/html" if change == "type" else "text/csv; charset=UTF-8"
            if change == "encoding":
                response.headers["Content-Encoding"] = "gzip"
            if change == "length":
                response.headers["Content-Length"] = "3"
            with self.subTest(change=change), patch.object(fetch, "build_opener") as opener:
                opener.return_value.open.return_value = response
                if change == "ok":
                    self.assertEqual(fetch.download(self.item), b"ok")
                else:
                    self.assertRaises(ValueError, fetch.download, self.item)

    def test_collisions_corruption_and_existing_folder(self):
        records = {}
        for key in ("approvals", "inbox", "routing"):
            item = next(r for r in fetch.manifest()[key] if r["url"].endswith("/decisions.csv"))
            records[key] = [dict(item, size=len(key), sha256=sha256(key.encode()).hexdigest())]
        with patch.object(fetch, "download", side_effect=[b"approvals", b"inbox", b"xxxxxxx"]):
            self.assertRaises(ValueError, fetch.collect, records, self.folder, False)
            self.assertFalse(self.folder.exists())
        with patch.object(fetch, "download", side_effect=[s.encode() for s in records]):
            self.assertEqual(fetch.collect(records, self.folder, False), 3)
        with patch.object(fetch, "download", side_effect=AssertionError("Unexpected request")):
            self.assertRaises(ValueError, fetch.collect, records, self.folder, False)
            self.assertEqual(fetch.collect(records, self.folder, True), 3)
            path = self.folder / "inbox" / "decisions.csv"
            path.write_bytes(b"xxxxx")
            self.assertRaises(ValueError, fetch.collect, records, self.folder, True)
            path.unlink()
            self.assertRaises(ValueError, fetch.collect, records, self.folder, True)
