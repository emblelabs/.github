"""Save the evidence cited by one study, the four CRM trials, or all studies, or verify an existing copy offline."""
import argparse
from hashlib import sha256
from http.client import HTTPException
import json
from pathlib import Path
import re
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

INDEX = Path(__file__).with_name("records.json")
INDEX_HASH = "ae9bf737135be6039474c9c17265b990fc937a9cab11f14f377bd7c1a9ba2b13"
CRM = ("handoff", "restart", "shift", "exit")
LIMIT = 2 * 1024 * 1024


def source(repo, rev, url):
    prefix = f"https://github.com/emblelabs/{repo}/blob/{rev}/"
    path = url.removeprefix(prefix)
    if (not re.fullmatch(r"\.github|[a-z0-9-]+", repo)
            or not re.fullmatch(r"[a-f0-9]{40}", rev)
            or not url.startswith(prefix)
            or (not re.fullmatch(r"(?:[a-z0-9-]+/)*[A-Za-z0-9_-]+\.(?:md|csv|py|json)", path)
                and (repo, path) != (".github", "buyer-review/workflow-audit/client/requirements.txt"))):
        raise ValueError("Expected a pinned Emble Labs GitHub file")
    return path, f"https://raw.githubusercontent.com/emblelabs/{repo}/{rev}/{path}"


def index():
    # Bind the exact reviewed list to this script. Git may translate text line endings.
    text = INDEX.read_text(encoding="utf-8")
    if sha256(text.encode()).hexdigest() != INDEX_HASH:
        raise ValueError("Use fetch_pinned.py and records.json from the same revision")
    files = {}
    for study in json.loads(text):
        group = files[study["key"]] = {}
        for item in study["proof"]:
            path, url = source(study["repo"], study["rev"], item["url"])
            group[path] = (url, item["sha256"])
    return files


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url):
    with build_opener(ProxyHandler({}), NoRedirect()).open(url, timeout=30) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Unexpected response for " + url)
        return response.read(LIMIT + 1)


def read_saved(folder, path):
    relative = path.relative_to(folder)
    if path.is_symlink() or any((folder / p).is_symlink() for p in relative.parents):
        raise ValueError(f"Link in saved folder: {path}")
    if not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError(f"Missing or invalid file: {path}")
    return path.read_bytes()


def collect(groups, folder, study, verify=False):
    if study == "all":
        chosen = groups
    elif study == "crm":
        chosen = {key: groups[key] for key in CRM}
    else:
        chosen = {study: groups[study]}
    if not verify and (folder.exists() or folder.is_symlink()):
        raise ValueError("Choose a new folder or use --verify")
    saved = {}
    for key, records in chosen.items():
        for name, (url, digest) in records.items():
            path = folder / key / name
            data = read_saved(folder, path) if verify else download(url)
            if len(data) > LIMIT or sha256(data).hexdigest() != digest:
                raise ValueError(f"Different bytes for {path}")
            saved[path] = data

    # Create no output until every download matches. Never execute a downloaded file.
    if not verify:
        folder.mkdir()
        for path, data in saved.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(data)
    return len(saved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        groups = index()
        parser.add_argument("study", choices=[*groups, "crm", "all"])
        parser.add_argument("folder", type=Path)
        parser.add_argument("--verify", action="store_true", help="Check selected files offline")
        args = parser.parse_args()
        count = collect(groups, args.folder, args.study, args.verify)
    except (ValueError, OSError, HTTPException) as error:
        parser.exit(1, f"Check failed. {error}\n")
    print(f"{count} files matched the cited revisions in {args.folder}.")


if __name__ == "__main__":
    main()
