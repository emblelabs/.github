"""Offline regression checks for the release comparison."""
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import warnings
from zipfile import ZipFile, ZipInfo

import verify as v


def packed(rows, symlink=False):
    result = BytesIO()
    with ZipFile(result, "w") as z:
        for name, data in rows:
            item = ZipInfo(name)
            item.create_system = 3
            item.external_attr = ((stat.S_IFLNK if symlink else stat.S_IFREG) | 0o644) << 16
            z.writestr(item, data)
    return result.getvalue()


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.skills, self.entries, self.data, self.requests = [], [], {}, []
        for name, (_, _, digest, _) in v.PINS.items():
            location = v.resource(name, digest)
            self.skills.append(dict(name=name, type="archive", url=location, digest="sha256:" + digest))
            self.entries.append(dict(identifier=f"urn:air:emblelabs.com:{name}:skill",
                                     type="application/agent-skills+zip", url=v.SITE + location,
                                     digest="sha256:" + digest))

    def read(self, url):
        self.requests.append(url)
        if url == v.INDEX:
            return json.dumps(dict(skills=self.skills)).encode()
        if url == v.CATALOG:
            return json.dumps(dict(entries=self.entries)).encode()
        return self.data[url]

    def test_both_catalogs_in_either_order(self):
        self.skills.reverse()
        v.catalogs(self.read)
        self.assertEqual(self.requests, [v.INDEX, v.CATALOG])

    def test_changed_link_or_digest_cannot_trigger_a_download(self):
        for rows in (self.skills, self.entries):
            for field in ("url", "digest", "type"):
                with self.subTest(field=field), patch.dict(rows[0], {field: "https://example.org/change"}):
                    with self.assertRaises(ValueError):
                        v.report(self.read)
        self.assertEqual(set(self.requests), {v.INDEX, v.CATALOG})

    def test_required_record_missing_or_repeated(self):
        for rows in (self.skills, self.entries):
            with self.subTest(rows=rows):
                row = rows.pop()
                with self.assertRaises(ValueError):
                    v.catalogs(self.read)
                rows.extend([row, row])
                with self.assertRaises(ValueError):
                    v.catalogs(self.read)
                rows.pop()

    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError, "Duplicate catalog field"):
            v.catalogs(lambda _: b'{"skills":[],"skills":[]}')

    def test_names_and_types_are_exact(self):
        good = [("a", b"one"), ("b", b"two")]
        self.assertEqual(v.unpack(packed(good), ["b", "a"]), dict(good))
        for rows in (good[1:], good + [("c", b"")], good + good[:1],
                     [("a", b"one"), ("../b", b"two")]):
            with self.subTest(names=[x[0] for x in rows]), warnings.catch_warnings():
                warnings.filterwarnings("ignore", "Duplicate name")
                with self.assertRaisesRegex(ValueError, "filename"):
                    v.unpack(packed(rows), ["a", "b"])
        with self.assertRaisesRegex(ValueError, "Unexpected ZIP entry"):
            v.unpack(packed(good, symlink=True), ["a", "b"])

    def test_altered_zip_even_if_members_unchanged(self):
        blob = packed([("a", b"one")])
        with self.assertRaisesRegex(ValueError, "ZIP changed"):
            v.archive(lambda _: blob + b"tail", v.ROUTING, sha256(blob).hexdigest())

    def test_changed_source(self):
        files = {key: b"test" for key in v.PINS[v.ROUTING][3]}
        files["scripts/crm.py"] = b"changed"
        with self.assertRaisesRegex(ValueError, "crm.py"):
            list(v.compare(lambda _: b"test", v.ROUTING, files, None))

    def test_snapshot_only_does_not_require_catalogs(self):
        old = packed([("a", b"old")])
        new = packed([("a", b"new")])
        before, after = [sha256(data).hexdigest() for data in (old, new)]
        with patch.object(v, "PINS", {v.APPOINTMENT: (".github", "rev", after, ("a",))}), \
                patch.object(v, "PREVIOUS", before):
            self.data[v.SITE + v.resource(v.APPOINTMENT, before)] = old
            self.data[v.SITE + v.resource(v.APPOINTMENT, after)] = new
            self.data[v.source(v.APPOINTMENT, "a")] = b"new"
            self.assertEqual(next(csv.DictReader(StringIO(v.report(self.read, True))))["comparison"], "changed")
        self.assertNotIn(v.CATALOG, self.requests)
        self.assertNotIn(v.INDEX, self.requests)

    def test_local_file_contents_decide_regardless_of_name(self):
        with TemporaryDirectory() as folder:
            sample = Path(folder) / "ticket-routing-audit.zip"
            sample.write_bytes(b"old")
            with patch.object(v, "PREVIOUS", sha256(b"old").hexdigest()):
                self.assertIn("December 27 appointment", v.identify(sample))
                sample.write_bytes(b"altered")
                with self.assertRaisesRegex(ValueError, "No exact match"):
                    v.identify(sample)

    def test_record_agrees_with_december_27(self):
        folder = Path(__file__).resolve().parent
        with (folder.parent / "release-files.csv").open(encoding="utf-8", newline="") as f:
            old = {row["file"]: row["updated_zip_sha256"] for row in csv.DictReader(f)}
        with (folder / "files.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 17)
        self.assertEqual(old, {r["file"]: r["dec27_appointment_sha256"]
                              for r in rows if r["tool"] == v.APPOINTMENT})
        self.assertEqual(sorted(r["file"] for r in rows if r["comparison"] == "changed"),
                         ["SKILL.md", "scripts/trial.py"])
        self.assertEqual(sum(r["comparison"] == "same" for r in rows), 5)


if __name__ == "__main__":
    unittest.main()
