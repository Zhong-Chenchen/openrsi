"""Replay a PC follow-up in a temporary workspace using its archived command manifest."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root, expected):
    for name, checksum in expected.items():
        if digest(root / name) != checksum:
            raise RuntimeError(f'Checksum mismatch for {name}')


def main():
    base = Path(__file__).resolve().parent
    source = base.parents[1]
    manifest = json.loads((base / 'manifest.json').read_text())
    verify(base, {row['output']:row['sha256'] for row in manifest['runs']})
    verify(source, manifest['checked'])
    with tempfile.TemporaryDirectory(prefix='pc-replay-') as tmp:
        work = Path(tmp)/'study'
        exclude = shutil.ignore_patterns('.git', '.private', '.venv', '.cache', '__pycache__',
                                         'local', 'trace', 'sources', 'advance-replay', '.env')
        shutil.copytree(source, work, ignore=exclude)
        environment = dict(os.environ, OMP_NUM_THREADS='1', MKL_NUM_THREADS='1',
                           NUMEXPR_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
                           MPLCONFIGDIR=str(Path(tmp)/'mpl'), PYTHONDONTWRITEBYTECODE='1')
        for step in manifest['runs']:
            args = step['args']
            print('Running', *args, flush=True)
            subprocess.run([sys.executable, *args], cwd=work, env=environment, check=True)
        verify(work,manifest['checked'])
        print('PASS', manifest['problem'], len(manifest['runs']), 'commands,',
              len(manifest['checked']), 'archived artifact hashes matched')


if __name__ == '__main__':
    main()
