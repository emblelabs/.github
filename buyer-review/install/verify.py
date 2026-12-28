"""Compare one installed skill with the Emble Labs release record. Read only."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import sys

RECORD = Path(__file__).resolve().parents[1] / 'current' / 'files.csv'
COUNTS = {'ai-agent-supplier-test': 7, 'ticket-routing-audit': 10}


def verify(folder):
    if folder.name not in COUNTS or folder.is_symlink() or not folder.is_dir():
        raise ValueError('Choose the installed skill directory named in the catalog.')
    with RECORD.open(encoding='utf-8', newline='') as source:
        rows = [row for row in csv.DictReader(source) if row['tool'] == folder.name]
    expected = {row['file']: row for row in rows}
    if len(rows) != COUNTS[folder.name] or len(rows) != len(expected):
        raise ValueError('Unexpected release record. Check the source revision.')
    todo = [folder]
    seen = set()
    directories = {p.as_posix() for name in expected for p in Path(name).parents}
    while todo:
        for path in todo.pop().iterdir():
            name = path.relative_to(folder).as_posix()
            if path.is_symlink():
                raise ValueError('Found a symbolic link in the skill.')
            if name in directories and path.is_dir():
                todo.append(path)
                continue
            if name not in expected or not path.is_file():
                raise ValueError('Unexpected file or folder in the skill.')
            row = expected[name]
            if path.stat().st_size != int(row['bytes']) or sha256(path.read_bytes()).hexdigest() != row['verified_sha256']:
                raise ValueError(f'Content mismatch in {name}')
            seen.add(name)
    if seen != expected.keys():
        raise ValueError('The installation is incomplete.')
    return len(seen)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    try:
        print(f'{folder.name} • {verify(folder)} files match the published record.')
    except (OSError, ValueError, KeyError, csv.Error) as error:
        sys.exit(str(error))
