"""Compare what changed with what was checked. Python 3.10+, no dependencies."""
import argparse
import csv
import re
import sys
from pathlib import Path

COLUMNS = ["release", "file", "kind", "build_sha256", "stage_sha256", "public_sha256"]
DIGEST = re.compile(r"[0-9a-f]{64}")
HERE = Path(__file__).resolve().parent


def read(stream):
    data = csv.reader(stream, strict=True)
    if next(data, None) != COLUMNS:
        raise ValueError("Expected the six columns in files.csv, in order")
    builds = {}
    kinds = {}
    for line, row in enumerate(data, 2):
        release, key, kind, candidate, stage, live = row
        if not (re.fullmatch(r"0|[1-9][0-9]{0,4}", release)
                and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", key)
                and re.fullmatch(r"[a-z0-9]{1,12}", kind)
                and DIGEST.fullmatch(candidate)):
            raise ValueError(f"Malformed evidence in row {line}")
        number = int(release)
        group = builds.setdefault(number, {})
        if key in group or kinds.setdefault(key, kind) != kind:
            raise ValueError(f"Duplicate or inconsistent file in row {line}")
        if (not number and (stage or live)) or any(v and v != candidate for v in (stage, live)):
            raise ValueError(f"Unexpected or mismatched comparison in row {line}")
        group[key] = (candidate, stage, live)
    if len(builds) < 2 or sorted(builds) != list(range(len(builds))):
        raise ValueError("Need a baseline 0 and consecutive releases starting at 1")
    return builds, kinds


def evaluate(stream):
    builds, kinds = read(stream)
    previous = builds[0]
    results = []
    for n in range(1, len(builds)):
        current = builds[n]
        changed = {k for k, row in current.items() if k not in previous or row[0] != previous[k][0]}
        staged = {k for k, row in current.items() if row[1]}
        published = {k for k, row in current.items() if row[2]}
        results.append(dict(
            release=n, files=len(current), new=len(current.keys()-previous.keys()),
            removed=len(previous.keys()-current.keys()), changed=len(changed),
            staged=len(staged), published=len(published), both=len(staged & published),
            missing_stage=sorted((k, kinds[k]) for k in changed-staged),
            missing_public=sorted((k, kinds[k]) for k in changed-published)))
        previous = current
    return results


def render(results):
    lines = ["| Release | Changed or added | Checked before | Matched after | All staging checks | Removed |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for r in results:
        c = r["changed"]
        lines.append(f'| {r["release"]} | {c} | {c-len(r["missing_stage"])} | '
                     f'{c-len(r["missing_public"])} | {r["staged"]} | {r["removed"]} |')
    for r in results:
        for phase in ("stage", "public"):
            if r["missing_"+phase]:
                items = ", ".join(f"{k} ({t})" for k, t in r["missing_"+phase])
                lines.append(f'\nRelease {r["release"]} has no {phase} digest for {items}.')
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", nargs="?", type=Path, default=HERE / "files.csv")
    cli.add_argument("--check", choices=["latest", "all"],
                     help="Exit 1 on missing staging or public evidence for changed files")
    args = cli.parse_args()
    try:
        with args.file.open(newline="", encoding="utf-8") as stream:
            reports = evaluate(stream)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Could not verify the records. {exc}", file=sys.stderr)
        return 2
    print(render(reports))
    if args.check:
        selected = reports if args.check == "all" else reports[-1:]
        if any(r["missing_stage"] or r["missing_public"] for r in selected):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
