#!/usr/bin/env python3
"""Compare deterministic outputs of the clean fixed-dimensional replay."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

root=Path('.')
export=root/'verification/export-9f67c8c'
assert not (export/'issue.md').exists()
exact=['data/dimensions/parent_dimensions-0940.jsonl','data/dimensions/parent_replay.jsonl',
       'data/baseline_M64_v4/basins.csv','data/baseline_M64_v4/bands.csv',
       'data/check_baseline/basins.csv','data/check_baseline/samples.json',
       'data/check_motif/motif.json','data/check_multibody/runs.csv']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
byte_checks=[]
for name in exact:
    a,b=digest(root/name),digest(export/name)
    byte_checks.append({'path':name,'sha256':a,'same':a==b})
    assert a==b,name
names=['results/check_dimensions.json','results/check_dimensions_independent.json',
       'results/check_marked_tv_taylor.json','results/check_marked_tv_derivatives.json',
       'results/check_lune_geometry.json','results/check_sampling_laws.json']
json_checks=[]
for name in names:
    a=json.loads((root/name).read_text());b=json.loads((export/name).read_text())
    a.pop('generated_utc',None);b.pop('generated_utc',None)
    json_checks.append({'path':name,'same_excluding_generation_time':a==b})
    assert a==b,name
out=(export/'check_output.txt').read_text()
assert '"reproducibility_harness": "pass"' in out
assert '"lp_execution": "skipped; recorded evidence reused"' in out
report={'generated_utc':datetime.now(timezone.utc).isoformat(),'source_commit':'9f67c8c',
        'issue_omitted':True,'lp_execution':'skipped','byte_checks':byte_checks,
        'json_checks':json_checks,'harness':'pass'}
print(json.dumps(report,indent=2))
