"""Train on 8,036 examples with exactly the 24,110-record reference update budget."""
import argparse
import os
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FOLDER = Path('local/duration')


def launch(seed, index, n):
    assert sha256(Path('scripts/train.py').read_bytes()).hexdigest() == (
        '409067ba7550cfb739a77d4f775e1838f485f6a7ba05001d476895df91c981b6')
    uid, used = subprocess.check_output(['nvidia-smi', '-i', str(index), '--query-gpu=uuid,memory.used',
                                         '--format=csv,noheader,nounits'], text=True).strip().split(', ')
    if int(used) >= 129:
        # A second 20k-pair job fits alongside our own primary 20k-pair run.
        receipt = Path('local/advance-r6/ref-80366-cuda/supervisor.jsonl')
        owner = json.loads(receipt.read_text().splitlines()[-1])
        pids = subprocess.check_output(['nvidia-smi', '-i', str(index),
            '--query-compute-apps=pid', '--format=csv,noheader,nounits'], text=True).split()
        assert seed == 123 and index == owner['physical_index'] and int(used) < 4200
        assert pids == [str(owner['pid'])], 'GPU has other work'
        command = Path(f'/proc/{pids[0]}/cmdline').read_bytes().split(b'\0')
        assert b'local/advance-r6/ref-80366-cuda' in command
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=uid, MKL_NUM_THREADS='1',
               OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    FOLDER.mkdir(parents=True, exist_ok=True)
    out = FOLDER / f'fit-{seed}-{n}'
    if n == 8036:
        fit = ['scripts/train.py',str(out),'--fraction','0.01','--seed',str(seed),
               '--draw','0','--epochs','75','--device','cuda',
               '--max-pairs', '100000' if seed == 42 else '20000']
    else:
        fit = [str(HERE/'short.py'), str(out), '--seed',str(seed),'--n',str(n)]
    print('run', *fit, flush=True)
    with out.with_suffix('.log').open('ab') as log:
        subprocess.run([sys.executable, '-B', '-u', *fit], check=True, env=env,
                       stdout=log, stderr=subprocess.STDOUT)
    rec = json.loads((out / 'report.json').read_text())
    assert rec['config']['seed'] == seed
    print('PASS', seed, n, rec['end_utc'], flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('seed', type=int, choices=[42,123])
    cli.add_argument('device', type=int)
    cli.add_argument('n', type=int, nargs='+', choices=[8036,24110,80366])
    args = cli.parse_args()
    for size in args.n:
        launch(args.seed, args.device, size)
