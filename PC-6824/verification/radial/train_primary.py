"""Supervise the fixed primary CUDA study, leaving successful checkpoints in place."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

BASE = Path('local/advance-r6')
DEVICES = {8036: 0, 24110: 4, 80366: 6}


def launch(run):
    n = run['n']
    device = DEVICES[n]
    target = BASE / f'ref-{n}-cuda'
    target.mkdir(exist_ok=True)
    command = ['nvidia-smi', '-i', str(device), '--query-gpu=uuid,memory.used',
               '--format=csv,noheader,nounits']
    uid, used = subprocess.check_output(command, text=True).strip().split(', ')
    if int(used) > 128 or (target / 'report.json').exists():
        print('skipped occupied or completed', device, n, flush=True)
        return
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=uid, OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMEXPR_NUM_THREADS='1',
               PYTHONDONTWRITEBYTECODE='1')
    assert run['seed'] == 123 and run['draw'] == 0 and run['max_pairs'] == 20000
    assert run['epochs'] == 25 and run['probe'] == 256 and run['batch_size'] == 16
    assert int(803669 * run['fraction']) == n
    cmd = [sys.executable, '-B', '-u', 'scripts/train.py', str(target),
           '--fraction', str(run['fraction']), '--seed', '123', '--draw', '0',
           '--epochs', '25', '--device', 'cuda', '--max-pairs', '20000', '--probe', '256']
    with (target / 'stdout.log').open('ab') as out, (target / 'stderr.log').open('ab') as err:
        process = subprocess.Popen(cmd, env=env, stdout=out, stderr=err)
        recorded = dict(start=datetime.now(timezone.utc).isoformat(), pid=process.pid,
                        physical_index=device, command=cmd[3:])
        with (target / 'supervisor.jsonl').open('a') as f:
            f.write(json.dumps(recorded) + '\n')
        print(recorded, flush=True)
        result = process.wait()
        print(datetime.now(timezone.utc).isoformat(), n, result, flush=True)
        if result:
            raise RuntimeError(f'Fit {n} exited {result}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('sizes', type=int, nargs='+', choices=DEVICES)
    args = parser.parse_args()
    design = json.loads((BASE / 'design.json').read_text())
    for name, expected in design['code_sha256'].items():
        assert sha256((Path('scripts') / name).read_bytes()).hexdigest() == expected
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(launch, [r for r in design['runs'] if r['n'] in args.sizes]))
