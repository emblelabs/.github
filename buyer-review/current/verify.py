"""Read two public Emble Labs tools as bytes. No installation or extraction."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import stat
import sys
from urllib.request import HTTPRedirectHandler, build_opener
from zipfile import BadZipFile, ZIP_STORED, ZipFile

SITE = "https://emblelabs.com"
INDEX = SITE + "/.well-known/agent-skills/index.json"
CATALOG = SITE + "/.well-known/ai-catalog.json"
RAW = "https://raw.githubusercontent.com/emblelabs/"
APPOINTMENT = "ai-agent-supplier-test"
ROUTING = "ticket-routing-audit"
# Names come from the two source directories at these commits, not from the ZIP.
PINS = {
    APPOINTMENT: (
        ".github", "e01f62f648820693c3500d8be36daa295e009e5a",
        "907bc02a91266af4eeb1b8fe9a110d479c1bcfcab087f83b7227ec1b940f7843",
        ("SKILL.md", "agents/openai.yaml", "assets/alert-polls.csv",
         "assets/brief.md", "references/alerts.md", "scripts/recovery.py", "scripts/trial.py"),
    ),
    ROUTING: (
        "support-ticket-routing", "5c1926e8ca51815985f7e2cd2f4ba8e19cb54bc8",
        "d6f58c1046666d4b3624b288c68ee40fd07f673d7a1501c92d241fb179fa0a08",
        ("SKILL.md", "assets/baseline.csv", "assets/candidate.csv", "assets/crm-blank.csv",
         "assets/crm-ticket.csv", "assets/key.csv", "scripts/compare.py", "scripts/crm.py",
         "scripts/test_compare.py", "scripts/test_crm.py"),
    ),
}
PREVIOUS = "44b5d8b80607859a8a840b013ff633357fc3facaa0b78b6125b628e875b7f4cc"
LIMIT = 256 * 1024


def resource(name, digest):
    return f"/assets/resources/{name}-{digest[:12]}.zip"


def source(name, path):
    repo, commit = PINS[name][:2]
    return f"{RAW}{repo}/{commit}/skills/{name}/{path}"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url):
    # Only literal URLs and URLs built from PINS and PREVIOUS reach this function.
    with build_opener(NoRedirect).open(url, timeout=20) as response:
        data = response.read(LIMIT + 1)
        if response.status != 200 or len(data) > LIMIT:
            raise ValueError(f"Unexpected response from {url}")
        return data


def unique_keys(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError("Duplicate catalog field")
    return result


def catalogs(read):
    # Never follow links supplied by either catalog.
    skills = json.loads(read(INDEX), object_pairs_hook=unique_keys)["skills"]
    entries = json.loads(read(CATALOG), object_pairs_hook=unique_keys)["entries"]
    for name, (_, _, digest, _) in PINS.items():
        path = resource(name, digest)
        urn = f"urn:air:emblelabs.com:{name}:skill"
        for records, key, identifier, url, kind in (
            (skills, "name", name, path, "archive"),
            (entries, "identifier", urn, SITE + path, "application/agent-skills+zip"),
        ):
            matches = [row for row in records if row[key] == identifier]
            if len(matches) != 1:
                raise ValueError(f"Missing or duplicate catalog record for {name}")
            row = matches[0]
            if (row["url"], row["digest"], row["type"]) != (url, "sha256:" + digest, kind):
                raise ValueError(f"Catalog {key} for {name} differs from the December 28 release")


def unpack(data, paths):
    with ZipFile(BytesIO(data)) as archive:
        items = archive.infolist()
        if sorted(i.orig_filename for i in items) != sorted(paths):
            raise ValueError("Missing, extra or duplicate ZIP filename")
        for i in items:
            if (i.filename != i.orig_filename or not stat.S_ISREG(i.external_attr >> 16)
                    or i.compress_type != ZIP_STORED or i.flag_bits & 1 or i.file_size > LIMIT):
                raise ValueError(f"Unexpected ZIP entry for {i.filename}")
        return {i.filename: archive.read(i) for i in items}


def archive(read, name, digest):
    path = resource(name, digest)
    data = read(SITE + path)
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"ZIP changed at {path}")
    return unpack(data, PINS[name][3])


def compare(read, name, files, previous):
    _, revision, _, paths = PINS[name]
    for path in paths:
        if read(source(name, path)) != files[path]:
            raise ValueError(f"Source differs for {name}/{path}")
        digest = sha256(files[path]).hexdigest()
        prior = sha256(previous[path]).hexdigest() if previous is not None else ""
        change = ("same" if digest == prior else "changed") if prior else "no baseline"
        yield (name, path, revision, len(files[path]), digest, prior, change)


def report(read, snapshot=False):
    if not snapshot:
        catalogs(read)
    old = archive(read, APPOINTMENT, PREVIOUS)
    text = StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(("tool", "file", "source_revision", "bytes", "verified_sha256",
                     "dec27_appointment_sha256", "comparison"))
    for name, (_, _, digest, _) in PINS.items():
        files = archive(read, name, digest)
        writer.writerows(compare(read, name, files, old if name == APPOINTMENT else None))
    return text.getvalue()


def identify(path):
    """Match a retained download to one of the three recorded byte sequences."""
    if not path.is_file():
        raise ValueError("Choose an existing ZIP file")
    with path.open("rb") as f:
        digest = sha256(f.read(LIMIT + 1)).hexdigest()
    if digest == PREVIOUS:
        return "December 27 appointment tool. The newer trial packet checks are absent."
    for name, (_, revision, expected, _) in PINS.items():
        if digest == expected:
            return f"December 28 release record. {name} at source {revision}."
    raise ValueError("No exact match among the three recorded ZIPs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", action="store_true", help="Skip live catalogs and check pinned releases only")
    parser.add_argument("--csv", action="store_true", help="Print a fresh file comparison instead of checking files.csv")
    parser.add_argument("--identify", type=Path, metavar="FILE", help="Check one saved ZIP locally without network access")
    args = parser.parse_args()
    if args.identify is not None:
        if args.snapshot or args.csv:
            parser.error("--identify must be used alone")
        print(identify(args.identify))
        return
    data = report(download, args.snapshot)
    if args.csv:
        sys.stdout.write(data)
        return
    if data != Path(__file__).with_name("files.csv").read_text(encoding="utf-8"):
        raise ValueError("File comparison differs from files.csv")
    print("Pinned ZIPs only. Live catalogs skipped." if args.snapshot else "Both catalogs match the pinned ZIPs.")
    print("Appointment 7/7 and routing 10/10 match source. All 17 rows match files.csv.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, BadZipFile, KeyError, TypeError) as exc:
        sys.exit(f"Could not verify the December 28 release. {exc}")
