#!/usr/bin/env python3
"""Compare the published outputs with a separate PC7794_OUTPUT replay."""
from hashlib import sha256
from pathlib import Path
files=('baseline_output.txt','baseline.json','baseline.csv','diagnostics_output.txt',
       'diagnostics.json','word_scores.csv','null_samples.npz','sensitivity_output.txt',
       'sensitivity.json','sensitivity_null_samples.npz')
for name in files:
    a=Path('results',name).read_bytes(); b=Path('.private/replay',name).read_bytes()
    if a!=b: raise AssertionError(f'replay differs: {name}')
    print(f'{name}: identical sha256={sha256(a).hexdigest()}')
print('ALL REPLAY FILES IDENTICAL')
