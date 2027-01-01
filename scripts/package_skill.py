"""Build and verify the one-folder upload ZIP using an explicit list of public files."""

import argparse
import hashlib
from pathlib import Path
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = 'page-for-page'
SOURCE = ROOT / 'skills' / NAME
FILES = (
    'SKILL.md', 'LICENSE',
    'assets/pages.js', 'assets/reader.css', 'assets/reader.js',
    'scripts/bind.py', 'scripts/language.py',
    'scripts/layout.py', 'scripts/lending.py', 'scripts/marks.py', 'scripts/pdf.py', 'scripts/reader.py', 'scripts/sources.py',
)


def build(destination):
    destination = Path(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    members = {}
    for name in FILES:
        source = SOURCE / name
        if source.is_symlink() or source.resolve() != source:
            raise ValueError(f'Unexpected link for {name}')
        members[f'{NAME}/{name}'] = source.read_bytes()
    if not members[f'{NAME}/SKILL.md'].startswith(b'---'):
        raise ValueError('Missing skill metadata')
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        path = Path(folder) / destination.name
        with zipfile.ZipFile(path, 'w') as archive:
            for name, data in members.items():
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() or archive.namelist() != list(members):
                raise ValueError('Invalid package')
            for name, expected in members.items():
                if archive.read(name) != expected:
                    raise ValueError(f'Unexpected content in {name}')
        path.replace(destination)
    checksum = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix('.zip.sha256').write_bytes(f'{checksum}  {destination.name}\n'.encode())
    return checksum


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'dist' / f'{NAME}.zip')
    args = parser.parse_args()
    print(build(args.output), args.output.name)
