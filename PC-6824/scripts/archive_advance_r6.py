#!/usr/bin/env python3
"""Archive compact, reproducible r6 outputs after all three runs pass checks."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil


ROOT = Path('local/advance-r6')
DEST = Path('results/advance-r6')
RUNS = ('ref-8036-cuda', 'ref-24110-cuda', 'ref-80366-cuda')


def digest(path: Path) -> str:
    h = sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=DEST)
    args = parser.parse_args()
    scores = json.loads((ROOT / 'scores.json').read_text())
    mechanism = json.loads((ROOT / 'mechanism.json').read_text())
    verification = (ROOT / 'verification.txt').read_text()
    if scores.get('status') != 'complete' or mechanism.get('status') != 'complete':
        raise RuntimeError('scores and mechanism must be complete before archive')
    if not verification.startswith('PASS:'):
        raise RuntimeError('independent verification did not pass')

    args.out.mkdir(parents=True, exist_ok=True)
    source_files = {
        'design.json': ROOT / 'design.json',
        'scores.json': ROOT / 'scores.json',
        'scores.csv': ROOT / 'scores.csv',
        'mechanism.json': ROOT / 'mechanism.json',
        'mechanism.csv': ROOT / 'mechanism.csv',
        'verification.txt': ROOT / 'verification.txt',
    }
    for name in RUNS:
        folder = ROOT / name
        for suffix in ('report.json', 'progress.jsonl', 'probes.npz'):
            source_files[f'{name}-{suffix}'] = folder / suffix
    if not all(path.is_file() for path in source_files.values()):
        missing = [str(path) for path in source_files.values() if not path.is_file()]
        raise FileNotFoundError(missing)

    copied = {}
    for name, source in source_files.items():
        target = args.out / name
        shutil.copyfile(source, target)
        copied[name] = {
            'sha256': digest(target),
            'bytes': target.stat().st_size,
        }
    manifest = {
        'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'label_blind_training': True,
        'label_phase': 'posthoc_final_only',
        'runs': list(RUNS),
        'files': copied,
        'code_sha256': {
            name: digest(Path('scripts') / name)
            for name in ('train.py', 'advance_r6_plan.py', 'score_advance_r6.py',
                         'mechanism_advance_r6.py', 'verify_advance_r6.py',
                         'archive_advance_r6.py')
        },
        'h_labels_sha256': digest(Path('results/h-labels.csv')),
    }
    (args.out / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + chr(10))
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
