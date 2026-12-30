"""Offline tests. Run python3 -B -m unittest test_fetch_pinned from this directory."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fetch_pinned as fetch


class PinnedFiles(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "demo"
        self.data = b"saved\n"
        entry = ("https://example.invalid", sha256(self.data).hexdigest())
        self.groups = {"a": {"README.md": entry, "second/README.md": entry}, "b": {"demo.csv": entry}}

    def test_current_index(self):
        groups = fetch.index()
        self.assertEqual(len(groups), 18)
        self.assertEqual(sum(map(len, groups.values())), 93)
        self.assertEqual(set(groups["desks"]), {"results/decisions.csv", "sampling/two-way/README.md",
                                                 "sampling/two-way/desks.csv", "sampling/two-way/verify.py"})
        self.assertIn("crm-handoff/attempts.csv", groups["handoff"])
        self.assertIn("warning-recovery/views.csv", groups["restart"])
        self.assertNotEqual(groups["handoff"]["crm-handoff/final.csv"], groups["restart"]["warning-recovery/final.csv"])
        self.assertEqual(len(groups["receipts"]), 4)
        for key, records in groups.items():
            self.assertRegex(key, r"^[a-z]+$")
            for url, digest in records.values():
                self.assertTrue(url.startswith("https://raw.githubusercontent.com/emblelabs/"))
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
        with patch.object(Path, "read_text", return_value="[]"), self.assertRaises(ValueError):
            fetch.index()

    def test_mcp_replay_is_self_contained(self):
        base = "buyer-review/workflow-audit/client/"
        required = {"README.md", "requirements.txt", "offline.py", "verify.py",
                    "baseline.json", "candidate.json", "public.json", "fixtures.json"}
        self.assertEqual(set(fetch.index()["mcp"]), {base + name for name in required})
        for repo, path in (("another", base + "requirements.txt"), (".github", "requirements.txt"),
                           (".github", base + "other.txt"), (".github", base + "../requirements.txt")):
            with self.subTest(repo=repo, path=path), self.assertRaises(ValueError):
                fetch.source(repo, "a"*40, f"https://github.com/emblelabs/{repo}/blob/{'a'*40}/{path}")

    def test_firm_demo_evidence(self):
        groups = fetch.index()
        for name, path, count in (("allocation", "review/results.csv", 6),
                                  ("reception", "reception/result.json", 5),
                                  ("forecast", "supplier-confirmation-lab/forecast/forecast.csv", 4)):
            self.assertEqual(len(groups[name]), count)
            self.assertIn(path, groups[name])
            with self.assertRaises(ValueError):
                fetch.source("emble", "b"*40, "https://github.com/emblelabs/emble/blob/" + "b"*40 + "/task.json.exe")

    def test_crm_handover_evidence(self):
        groups = fetch.index()
        records = {row["key"]: row for row in json.loads(fetch.INDEX.read_text(encoding="utf-8"))}
        folder = fetch.INDEX.parent
        csl = {row["id"]: row for row in json.loads((folder / "emble.json").read_text(encoding="utf-8"))}
        bib = (folder / "emble.bib").read_text(encoding="utf-8")
        guide = (folder / "README.md").read_text(encoding="utf-8")
        for key, exports in (("shift", {"queues.csv", "saved.csv"}),
                             ("exit", {"incoming.csv", "accounts.csv", "forms.csv"})):
            with self.subTest(study=key):
                files = exports | {"README.md", "verify.py", "test_verify.py"}
                expected = {f"{key}-review/{name}" for name in files}
                if key == "exit":
                    expected.update("exit-review/desk/" + name for name in (
                        "README.md", "handover.py", "test_handover.py", "hold-queue.csv", "final-view.csv"))
                    expected.update("warning-recovery/" + name for name in (
                        "tasks.csv", "final.csv", "views.csv", "events.csv"))
                self.assertEqual(set(groups[key]), expected)
                study = records[key]
                ref = csl["emble-" + key]
                self.assertEqual(ref["title"], study["title"])
                self.assertEqual(ref["URL"], study["proof"][0]["url"])
                self.assertEqual(ref["issued"]["date-parts"][0], list(map(int, study["date"].split("-"))))
                self.assertIn(study["rev"], ref["note"])
                entry = bib.split("@techreport{emble-" + key + ",", 1)[1].split("\n}", 1)[0]
                for field in ("title", "URL", "note"):
                    self.assertIn(ref[field], entry)
                for field in ("decision", "outcome", "note"):
                    self.assertIn(study[field], guide)
                for item in study["proof"]:
                    self.assertIn("[{label}]({url})".format(**item), guide)

    def test_crm_selection_is_complete_and_independent(self):
        groups = fetch.index()
        self.assertEqual(set(fetch.CRM), {"handoff", "restart", "shift", "exit"})
        self.assertEqual(set(groups["handoff"]), {"crm-handoff/" + name for name in (
            "README.md", "final.csv", "comments.csv", "attempts.csv", "issues.csv", "verify.py", "test_verify.py")})
        self.assertEqual(set(groups["restart"]), {"warning-recovery/" + name for name in (
            "README.md", "tasks.csv", "final.csv", "steps.csv", "events.csv", "views.csv", "score.py",
            "example.csv", "blank.csv", "test_score.py", "verify.py", "test_verify.py")})
        with patch.object(fetch, "download", return_value=self.data):
            demo = {key: self.groups["b"] for key in groups}
            self.assertEqual(fetch.collect(demo, self.root, "crm"), 4)
            self.assertEqual(set(p.name for p in self.root.iterdir()), set(fetch.CRM))
        with patch.object(fetch, "download", side_effect=AssertionError):
            self.assertEqual(fetch.collect(demo, self.root, "crm", True), 4)
            (self.root / "restart/demo.csv").unlink()
            with self.assertRaises(ValueError):
                fetch.collect(demo, self.root, "crm", True)

    def test_exact_organization_repository_revision_and_path(self):
        rev = "a" * 40
        base = f"https://github.com/emblelabs/.github/blob/{rev}/notes.csv"
        self.assertEqual(fetch.source(".github", rev, base), (
            "notes.csv", f"https://raw.githubusercontent.com/emblelabs/.github/{rev}/notes.csv"))
        for old, new in [("https", "http"), ("github.com", "github.com.invalid"),
                         ("emblelabs", "other"), (".github", "other"), (rev, "b"*40),
                         ("notes.csv", "../bad.csv"), ("notes.csv", "/bad.csv"),
                         ("notes.csv", "%2e%2e/bad.csv"), ("notes.csv", "a.csv?x")]:
            self.assertRaises(ValueError, fetch.source, ".github", rev, base.replace(old, new))

    def test_redirects_and_response(self):
        self.assertIsNone(fetch.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.invalid"))
        for status, url in [(200, "target"), (302, "target"), (200, "other")]:
            with patch.object(fetch, "build_opener") as opener:
                response = BytesIO(self.data)
                response.status, response.geturl = status, lambda: url
                opener.return_value.open.return_value = response
                if status == 200 and url == "target":
                    self.assertEqual(fetch.download("target"), self.data)
                else:
                    self.assertRaises(ValueError, fetch.download, "target")

    def test_one_study_without_overwrite(self):
        with patch.object(fetch, "download", return_value=self.data) as download:
            self.assertEqual(fetch.collect(self.groups, self.root, "a"), 2)
            self.assertEqual(fetch.collect(self.groups, self.root, "a", True), 2)
            self.assertFalse((self.root / "b").exists())
            self.assertRaises(ValueError, fetch.collect, self.groups, self.root, "a")
            self.assertEqual(download.call_count, 2)

    def test_failed_fetch_leaves_no_folder(self):
        with patch.object(fetch, "download", side_effect=[self.data, self.data, b"different"]):
            self.assertRaises(ValueError, fetch.collect, self.groups, self.root, "all")
        self.assertFalse(self.root.exists())

    def test_verify_is_offline_and_fails_on_changed_missing_or_linked_record(self):
        with patch.object(fetch, "download", return_value=self.data):
            self.assertEqual(fetch.collect(self.groups, self.root, "all"), 3)
        with patch.object(fetch, "download", side_effect=AssertionError):
            self.assertEqual(fetch.collect(self.groups, self.root, "all", True), 3)
            path = self.root / "a/second/README.md"
            path.write_bytes(b"saved\r\n")
            self.assertRaises(ValueError, fetch.collect, self.groups, self.root, "all", True)
            path.unlink()
            self.assertRaises(ValueError, fetch.collect, self.groups, self.root, "all", True)
            try:
                path.symlink_to(self.root / "a/README.md")
            except OSError:
                self.skipTest("Symlink creation unavailable")
            self.assertRaises(ValueError, fetch.collect, self.groups, self.root, "all", True)
