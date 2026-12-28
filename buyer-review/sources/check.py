"""Compare one local file with the named version in records.json. No network access."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path


def check(key, label, path, studies):
    hashes = [record["sha256"] for study in studies if study["key"] == key
              for record in study["proof"] if record["label"] == label]
    if len(hashes) != 1:
        raise ValueError("Choose a listed study and file label.")
    if not path.is_file():
        raise ValueError("Choose a regular file.")
    digest = sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest() == hashes[0]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="*", help='study key, "file label", local path')
    args = parser.parse_args()
    try:
        studies = json.loads(Path(__file__).with_name("records.json").read_text(encoding="utf-8"))
        if not args.source:
            for study in studies:
                print(study["key"], "·", ", ".join(r["label"] for r in study["proof"]))
            return 0
        if len(args.source) != 3:
            parser.error('Supply a study key, quoted file label and local path.')
        key, label, path = args.source
        match = check(key, label, Path(path), studies)
    except (ValueError, KeyError, OSError, TypeError):
        parser.exit(2, "Could not verify. Check the study key, file label and local file.\n")
    print("Match for this revision." if match else "Different bytes. Check the revision and file format.")
    return 0 if match else 1


if __name__ == "__main__":
    raise SystemExit(main())
