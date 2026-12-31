#!/usr/bin/env python3
"""Run the complete analysis in a temporary directory and compare all outputs."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path.cwd()
environment = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
                   PYTHONDONTWRITEBYTECODE='1')
with tempfile.TemporaryDirectory(prefix='pc1269-replay-') as directory:
    target = Path(directory)
    for name in ('analyze.py', 'verify.py'):
        shutil.copy2(source / name, target / name)
    shutil.copytree(source / 'data', target / 'data')
    commands = [
        [sys.executable, 'analyze.py', '--simulations', '5000', '--noise-draws', '1000', '--seed', '1269'],
        [sys.executable, 'verify.py'],
    ]
    outputs = []
    for command in commands:
        run = subprocess.run(command, cwd=target, env=environment, check=True,
                             capture_output=True, text=True)
        outputs.append(run.stdout)
    for name in ('results/summary.json', 'results/envelope.csv'):
        original = hashlib.sha256((source / name).read_bytes()).hexdigest()
        replayed = hashlib.sha256((target / name).read_bytes()).hexdigest()
        assert original == replayed, (name, original, replayed)
        print('PASS isolated replay byte-identical', name, original)
    recorded_output = (source / 'check_output.txt').read_text()
    assert recorded_output.startswith(''.join(outputs))
    print('PASS isolated replay full analysis and numerical audit output byte-identical')
