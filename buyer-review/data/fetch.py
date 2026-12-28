"""Fetch selected Emble Labs research files into a new folder or verify saved copies offline."""
import argparse
import json
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener


def manifest():
    # Pin the entire reviewed list, including study keys, URLs, sizes and hashes.
    text = Path(__file__).with_name("manifest.json").read_text(encoding="utf-8")
    if sha256(text.encode()).hexdigest() != "85c2173d73491a433ebdf74217876e4805bcee776881a8667df1643899caf40a":
        raise ValueError("Use fetch.py and the unchanged manifest.json from the same release")
    return json.loads(text)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(item):
    # No cookies, credentials, proxy settings or redirects.
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(item["url"], timeout=30) as response:
        headers = response.headers
        if (response.status != 200 or response.geturl() != item["url"]
                or headers.get_content_type() != item["content_type"]
                or headers.get("Content-Encoding", "identity").lower() != "identity"
                or headers.get("Content-Length", str(item["size"])) != str(item["size"])):
            raise ValueError("Unexpected response for " + item["url"])
        return response.read(item["size"] + 1)


def collect(studies, root, verify):
    if not verify and (root.exists() or root.is_symlink()):
        raise ValueError("Choose a new directory or use --verify")
    saved = {}
    for key, items in studies.items():
        for item in items:
            path = root / key / item["url"].rsplit("/", 1)[-1]
            if verify:
                if (root.is_symlink() or path.parent.is_symlink() or path.is_symlink()
                        or not path.is_file() or path.stat().st_size != item["size"]):
                    raise ValueError(f"Missing file, link or wrong size: {path}")
                data = path.read_bytes()
            else:
                data = download(item)
            if len(data) != item["size"] or sha256(data).hexdigest() != item["sha256"]:
                raise ValueError(f"File differs from this release: {path}")
            saved[path] = data

    # All 17 files together are under 1 MB. Verify all bytes before writing any.
    if not verify:
        root.mkdir()
        for key in studies:
            (root / key).mkdir()
        for path, data in saved.items():
            with path.open("xb") as file:
                file.write(data)
    return len(saved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        studies = manifest()
        parser.add_argument("study", choices=[*studies, "all"])
        parser.add_argument("folder", type=Path)
        parser.add_argument("--verify", action="store_true", help="Check selected files without network access")
        args = parser.parse_args()
        if args.study != "all":
            studies = {args.study: studies[args.study]}
        count = collect(studies, args.folder, args.verify)
    except (OSError, ValueError, HTTPException) as error:
        parser.exit(1, f"Could not complete the check. {error}\n")
    print(f"{count} files matched the manifest in {args.folder}.")


if __name__ == "__main__":
    main()
