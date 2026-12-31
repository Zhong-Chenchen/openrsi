"""Fetch only public PDFs used in the reproducible analysis, one at a time."""
import csv
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def download(record, directory):
    path = directory / record['local_filename']
    if path.is_file():
        if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
            raise ValueError(f'Existing file {path.name} differs from manifest')
        print('Verified', path.name)
        return
    with tempfile.NamedTemporaryFile(dir=directory, prefix=path.name+'.', delete=False) as tmp:
        part = Path(tmp.name)
    subprocess.run(['curl','-q','-fsSL','--proto','=https','--max-time','180','--retry','2',
                    '--max-filesize','32000000','--output',str(part),record['url']],check=True)
    if hashlib.sha256(part.read_bytes()).hexdigest() != record['sha256']:
        raise ValueError(f'Retrieved file differs from manifest, retained at {part}')
    part.replace(path)
    print('Downloaded and verified', path.name)


if __name__ == '__main__':
    cache = ROOT/'.private/sources'
    cache.mkdir(parents=True,exist_ok=True)
    with (ROOT/'sources.tsv').open() as handle:
        for row in csv.DictReader(handle, delimiter='\t'):
            if row['local_filename'].endswith('.pdf') and row['local_filename'] != 'erratum.pdf':
                download(row, cache)
