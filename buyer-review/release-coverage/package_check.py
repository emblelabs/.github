"""Verify the public release 5 download as data. No installation or execution."""
import csv
import hashlib
from io import BytesIO
from pathlib import Path
import ssl
import sys
from urllib.request import build_opener, HTTPRedirectHandler, HTTPSHandler
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
URL = "https://emblelabs.com/assets/resources/ticket-routing-audit-d6f58c104666.zip"
DIGEST = "d6f58c1046666d4b3624b288c68ee40fd07f673d7a1501c92d241fb179fa0a08"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(data):
    with (ROOT / "files.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["release"] == "5" and r["file"] == "F0300"]
    if len(rows) != 1 or rows[0]["kind"] != "zip" or any(
        rows[0][name] != DIGEST for name in ("build_sha256", "stage_sha256", "public_sha256")
    ):
        raise ValueError("The ZIP record must agree in all three columns")
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("File differs from the released ZIP")
    with ZipFile(BytesIO(data)) as z:
        if z.testzip() or len(z.namelist()) != 10 or b'--changes' not in z.read("scripts/compare.py"):
            raise ValueError("Expected the ten-file archive with local change reporting")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        client = build_opener(NoRedirect, HTTPSHandler(context=ssl.create_default_context()))
        with client.open(URL, timeout=25) as response:
            data = response.read(30583)
    elif len(sys.argv) == 2:
        with Path(sys.argv[1]).open("rb") as f:
            data = f.read(30583)
    else:
        sys.exit("Usage: python3 package_check.py [path to the downloaded ZIP]")
    check(data)
    print("Verified F0300 against all three recorded digests. The archive contains ten files.")
