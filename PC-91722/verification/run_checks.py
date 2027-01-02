"""Reproduce the numerical checks; mathematical claims remain analytic."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
for name in ('rectangle_baseline.py', 'check_trapezoid_trial.py', 'general_conditions.py'):
    print(f'$ python -B -I verification/{name}', flush=True)
    subprocess.run([sys.executable, '-B', '-I', str(root / 'verification' / name)], cwd=root, env=env, check=True)
print('All checks passed.', flush=True)
