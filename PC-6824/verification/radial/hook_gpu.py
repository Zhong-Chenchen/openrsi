"""Launch independent hook verification on an idle physical card."""
import os
from pathlib import Path
import subprocess
import sys

card = int(sys.argv[1])
seed = int(sys.argv[2])
assert seed in (42,123)
uid,used = subprocess.check_output(['nvidia-smi','-i',str(card),'--query-gpu=uuid,memory.used',
    '--format=csv,noheader,nounits'],text=True).strip().split(', ')
assert int(used)<129
here = Path(__file__).resolve().parent
with (here/f'hook-{seed}.log').open('a') as f:
    subprocess.run([sys.executable,'-B','-u',str(here/'hook_check.py'),'--device','cuda','--seed',str(seed)],
        env=dict(os.environ,CUDA_VISIBLE_DEVICES=uid),stdout=f,stderr=subprocess.STDOUT,check=True)
print('PASS',seed)
