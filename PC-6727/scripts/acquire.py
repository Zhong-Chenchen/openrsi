"""Fetch only public data inputs pinned by digest. Without --download verify local inputs."""
import argparse
import base64
import json
from hashlib import sha256
from pathlib import Path
import subprocess


def check(entry, file):
    data = file.read_bytes()
    if entry['b64_json']:
        data = base64.b64decode(json.loads(data)['content'])
    if sha256(data).hexdigest() != entry['sha256']:
        raise ValueError(f'Input hash mismatch for {file}')


def acquire(entry, download):
    folder = Path('.cache/sources')
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / entry['filename']
    if not path.exists() and download:
        temp = path.with_suffix(path.suffix + '.part')
        subprocess.run(['curl', '-q', '--proto', '=https', '-fsSL', '--connect-timeout', '20',
                        '--max-time', '120', '--max-filesize', '55000000', '--retry', '2',
                        '-o', str(temp), entry['url']], check=True)
        check(entry, temp)
        temp.replace(path)
    check(entry, path)
    print(path.name, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--download', action='store_true')
    opts = parser.parse_args()
    for item in json.loads(Path('evidence/inputs.json').read_text()):
        acquire(item, opts.download)
