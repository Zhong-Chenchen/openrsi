#!/usr/bin/env python3
"""Compare deterministic outputs of the clean exported and current harnesses."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

root=Path('.')
export=root/'verification/export-a406da3'
assert not (export/'issue.md').exists()
exact=[
    'data/baseline_M64_v4/basins.csv',
    'data/baseline_M64_v4/bands.csv',
    'data/check_baseline/basins.csv',
    'data/check_baseline/samples.json',
    'data/check_multibody/runs.csv',
    'data/check_motif/motif.json',
]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
byte_checks=[]
for name in exact:
    a=digest(root/name); b=digest(export/name)
    byte_checks.append({'path':name,'sha256':a,'same':a==b})
    assert a==b,name
json_names=['results/check_lune_singleton.json','results/check_lune_geometry.json',
            'results/check_sampling_laws.json','results/check_sampling_laws_independent.json',
            'results/check_shape_isolation.json','results/check_shape_isolation_independent.json']
json_checks=[]
for name in json_names:
    a=json.loads((root/name).read_text()); b=json.loads((export/name).read_text())
    a.pop('generated_utc',None); b.pop('generated_utc',None)
    json_checks.append({'path':name,'same_excluding_generation_time':a==b})
    assert a==b,name
check=(export/'check_output.txt').read_text()
assert '"reproducibility_harness": "pass"' in check
print(json.dumps({'generated_utc':datetime.now(timezone.utc).isoformat(),
                  'source_commit':'a406da3', 'issue_omitted':True,
                  'byte_checks':byte_checks,'json_checks':json_checks,
                  'harness':'pass'},indent=2))
