"""Restore the exact two arXiv source members used by the numerical replay."""
import argparse
import hashlib
import io
from pathlib import Path
import tarfile
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
SHA = 'bbe9384b8e5faf23bc965a3f0771a36f03ae34f0f5d38bbcd016a16efc1839ac'
MEMBERS = {
    'cosmo.tex': '800095f550151388479d6544fd20433fbfe5522a67b935f7abbf23e072330cff',
    'Fig/edd.pdf': '095d9a85f6e82c06843e5b8d996fdfa51479746d4a278188273aab1d9e34a672',
}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    if args.archive:
        raw = args.archive.read_bytes()
    else:
        with urllib.request.urlopen('https://arxiv.org/e-print/2412.19665', timeout=90) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Source version mismatch. Supply the pinned source with --archive.')
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        data = {name: archive.extractfile(name).read() for name in MEMBERS}
    for name, expected in MEMBERS.items():
        if hashlib.sha256(data[name]).hexdigest() != expected:
            raise ValueError(name)
    for name, contents in data.items():
        path = ROOT/'data/raw'/Path(name).name
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.read_bytes() != contents:
            raise FileExistsError(path)
        if not path.exists():
            path.write_bytes(contents)
        print(name, MEMBERS[name])
