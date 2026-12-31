#!/usr/bin/env python3
"""Replay numerical checks in a source-only tree without issue.md or trace/."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FILES = (
    'analyze.py', 'verify.py', 'replay.py', 'download_data.py', 'verify_download.py',
    'adversarial.py', 'verify_adversarial.py', 'history_sensitivity.py', 'verify_history.py',
    'rolling_checks.py', 'verify_rolling.py',
    'check_output.txt', 'results/summary.json', 'results/envelope.csv',
    'results/adversarial.json', 'results/history-sensitivity.json', 'results/rolling-checks.json',
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-source', help='directory of exact already downloaded snapshots; '
                        'otherwise download in the temporary tree')
    args = parser.parse_args()
    source = Path.cwd()
    data_source = Path(args.data_source).resolve() if args.data_source else None
    environment = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
                       PYTHONDONTWRITEBYTECODE='1')
    with tempfile.TemporaryDirectory(prefix='pc1269-public-review-') as temp:
        target = Path(temp)
        for name in FILES:
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, destination)
        if data_source:
            (target / 'data').mkdir()
            for name in ('c01.dat', 'c04.txt'):
                shutil.copyfile(data_source / name, target / 'data' / name)
        assert not (target / 'issue.md').exists()
        assert not (target / 'trace').exists()
        print('PASS temporary source-only tree excludes issue.md and trace/', flush=True)
        commands = [
            ['download_data.py'] if data_source is None else ['download_data.py', '--verify-only'],
            ['verify_download.py'], ['verify.py'], ['verify_adversarial.py'],
            ['verify_history.py'], ['verify_rolling.py'], ['replay.py'],
        ]
        for command in commands:
            print('RUN', ' '.join(command), flush=True)
            result = subprocess.run([sys.executable] + command, cwd=target, env=environment,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            print(result.stdout, end='', flush=True)
            if result.returncode:
                raise SystemExit(f'FAIL {command[0]} exited {result.returncode}')
        print('PASS source-only replay with no issue.md or trace/ completed')


if __name__ == '__main__':
    main()
