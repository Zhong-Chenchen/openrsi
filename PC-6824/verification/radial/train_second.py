"""Run the original ALIGNN training entry point for the independent seed.

Run from PC-6824. Only the source-only cache is visible to the training code.
The device is selected by physical index in nvidia-smi, then pinned by UUID.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import subprocess
import sys

BASE = Path('local/radial')
TRAIN = Path('scripts/train.py')
EXPECTED = '409067ba7550cfb739a77d4f775e1838f485f6a7ba05001d476895df91c981b6'
SIZES = {'8036': '0.01', '24110': '0.03', '80366': '0.1'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sizes', nargs='+', choices=SIZES)
    parser.add_argument('--device', required=True, type=int)
    args = parser.parse_args()
    assert hashlib.sha256(TRAIN.read_bytes()).hexdigest() == EXPECTED
    BASE.mkdir(exist_ok=True)
    for size in args.sizes:
        request = ['nvidia-smi', '-i', str(args.device), '--query-gpu=uuid,memory.used',
                   '--format=csv,noheader,nounits']
        uid, used = subprocess.check_output(request, text=True).strip().split(', ')
        if int(used) > 128:
            raise SystemExit(f'Device {args.device} is occupied, skipped {size}')
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=uid, MKL_NUM_THREADS='1',
                   OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
        path = BASE / f'seed42-{size}'
        cmd = [sys.executable, '-B', str(TRAIN), str(path), '--fraction', SIZES[size],
               '--seed', '42', '--draw', '0', '--epochs', '25', '--device', 'cuda',
               '--max-pairs', '100000']
        print(datetime.now(timezone.utc).isoformat(), *cmd, flush=True)
        with path.with_suffix('.out').open('ab') as stdout, path.with_suffix('.err').open('ab') as stderr:
            subprocess.run(cmd, env=env, stdout=stdout, stderr=stderr, check=True)
        print(datetime.now(timezone.utc).isoformat(), 'complete', size, flush=True)


if __name__ == '__main__':
    main()
