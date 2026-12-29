import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import build_crm
import fetch_pinned as fetch


class CrmAudit(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.file = Path(__file__).parent / "crm/crm-handoff.zip"
        self.groups = fetch.index()
        with ZipFile(self.file) as z:
            names = {f"crm-handoff/{k}/{p}" for k in fetch.CRM for p in self.groups[k]}
            names.update({"crm-handoff/START-HERE.md", "crm-handoff/SOURCES.csv"})
            self.assertEqual(set(z.namelist()), names)
            self.assertEqual(len(z.namelist()), 41)
            z.extractall(self.folder)
        self.root = self.folder / "crm-handoff"

    def test_manifest_matches_pinned_revisions(self):
        with patch.object(fetch, "download", side_effect=AssertionError):
            self.assertEqual(fetch.collect(self.groups, self.root, "crm", True), 39)
        rows = list(csv.DictReader(StringIO((self.root / "SOURCES.csv").read_text(encoding="utf8"))))
        self.assertEqual(len(rows), 39)
        self.assertEqual(len({r["Local path"] for r in rows}), 39)
        for row in rows:
            study, path = row["Local path"].split("/", 1)
            url, digest = self.groups[study][path]
            self.assertEqual(study, row["Study"])
            self.assertEqual(url, row["Source URL"])
            self.assertRegex(row["Revision"], "^[a-f0-9]{40}$")
            self.assertIn("/" + row["Revision"] + "/", url)
            self.assertEqual(digest, row["SHA-256"])
            self.assertEqual(sha256((self.root / row["Local path"]).read_bytes()).hexdigest(), digest)

    def test_stable_build_excludes_local_notes(self):
        (self.root / "exit/private.csv").write_bytes(b"not part of the study")
        self.assertEqual(build_crm.build(self.root), self.file.read_bytes())

    def test_invalid_input(self):
        file = self.root / "handoff/crm-handoff/issues.csv"
        file.write_bytes(b"other study")
        with self.assertRaisesRegex(ValueError, "changed"):
            build_crm.build(self.root)
        file.unlink()
        with self.assertRaises(ValueError):
            build_crm.build(self.root)
