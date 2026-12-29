"""Build a CRM handoff ZIP from verified copies of the four archived studies.

python3 -B fetch_pinned.py crm saved
python3 -B build_crm.py saved review.zip

Uses no network and never runs code from the saved directory.
"""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import fetch_pinned as fetch


def build(folder):
    groups = fetch.index()
    entries = {"START-HERE.md": (Path(__file__).parent / "crm/README.md").read_text(encoding="utf8").encode()}
    table = StringIO(newline="")
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["Study", "Local path", "Revision", "SHA-256", "Source URL"])
    for key in fetch.CRM:
        for path, (url, digest) in sorted(groups[key].items()):
            name = key + "/" + path
            body = fetch.read_saved(folder, folder / name)
            if sha256(body).hexdigest() != digest:
                raise ValueError("Source changed: " + name)
            writer.writerow([key, name, url.split("/")[5], digest, url])
            entries[name] = body
    entries["SOURCES.csv"] = table.getvalue().encode()
    output = BytesIO()
    with ZipFile(output, "w") as z:
        for name, data in entries.items():
            info = ZipInfo("crm-handoff/" + name, (2026, 12, 28, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        payload = build(args.folder)
        with args.output.open("xb") as stream:
            stream.write(payload)
        print(sha256(payload).hexdigest(), args.output)
    except (OSError, ValueError) as err:
        parser.exit(1, f"Cannot build archive. {err}\n")
