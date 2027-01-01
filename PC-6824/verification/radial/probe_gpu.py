"""Run one specified downstream probe on a free device and record the output."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import os
import subprocess
import sys

here = Path(__file__).resolve().parent
cli = argparse.ArgumentParser()
cli.add_argument('device', type=int)
cli.add_argument('mode', choices=['control','swap'])
cli.add_argument('seeds', choices=['42','123','both'])
cli.add_argument('sizes', nargs='+', choices=['8036','24110','80366'])
args = cli.parse_args()
for seed in ['42','123'] if args.seeds == 'both' else [args.seeds]:
    uid, memory = subprocess.check_output(['nvidia-smi', '-i', str(args.device),
        '--query-gpu=uuid,memory.used', '--format=csv,noheader,nounits'], text=True).strip().split(', ')
    if int(memory)>128:
        raise RuntimeError('Selected device is occupied')
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=uid, OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1', OMP_NUM_THREADS='1', NUMEXPR_NUM_THREADS='1')
    cmd = [sys.executable, '-B','-u',str(here/'paths.py'),args.mode,seed,*args.sizes,'--device','cuda']
    log = here / ('-'.join([args.mode,seed,*args.sizes])+'.log')
    with log.open('a') as f:
        print(datetime.now(timezone.utc).isoformat(), args.device, *cmd[4:], file=f, flush=True)
        subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.STDOUT, check=True)
        print(datetime.now(timezone.utc).isoformat(), 'PASS', file=f)
    print('PASS', log.name, flush=True)
