"""Bind inference to a checked idle physical GPU and retain its full output."""
from pathlib import Path
from datetime import datetime, timezone
import os
import subprocess
import sys

here = Path(__file__).resolve().parent
index, log, *models = sys.argv[1:]
uid, used = subprocess.check_output(['nvidia-smi', '-i', str(int(index)),
    '--query-gpu=uuid,memory.used', '--format=csv,noheader,nounits'], text=True).strip().split(', ')
if int(used) > 128:
    raise RuntimeError(f'Device {index} is occupied')
assert Path(log).name == log and log.endswith('.log') and models
env = dict(os.environ, CUDA_VISIBLE_DEVICES=uid, OPENBLAS_NUM_THREADS='1',
           MKL_NUM_THREADS='1', OMP_NUM_THREADS='1', NUMEXPR_NUM_THREADS='1')
cmd = [sys.executable, '-B', '-u', str(here / 'predict.py'), *models, '--device', 'cuda']
with (here / log).open('a') as out:
    print(datetime.now(timezone.utc).isoformat(), 'device', index, 'fits', *models, file=out, flush=True)
    subprocess.run(cmd, env=env, stdout=out, stderr=subprocess.STDOUT, check=True)
    print(datetime.now(timezone.utc).isoformat(), 'PASS', file=out)
