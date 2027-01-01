#!/usr/bin/env python3
"""Independent Decimal replay of per-sample state and clipped-area counts."""
import csv
from datetime import datetime, timezone
from decimal import Decimal, localcontext
import json
from pathlib import Path

with localcontext() as ctx:
    ctx.prec=40
    by_sample={}
    with Path('data/baseline_M64_v4/basins.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            group=by_sample.setdefault(int(row['sample']),[0,0,Decimal(0)])
            area=Decimal(row['area']); root=Decimal(row['root_area'])
            group[0]+=1
            if abs(area-root)<Decimal('1e-9')*max(Decimal(1),area):
                group[1]+=1; group[2]+=area
    ref=json.loads(Path('results/sampling_laws.json').read_text())
    assert len(by_sample)==12 and sum(v[0] for v in by_sample.values())==777
    assert sum(v[1] for v in by_sample.values())==425
    for row in ref['samples']:
        n,k,area=by_sample[row['sample']]
        assert n==row['states'] and k==row['singleton_states']
        assert abs(area/64-Decimal(str(row['uniform_start_fraction'])))<Decimal('1e-14')
    state_mean=sum(Decimal(k)/n for n,k,a in by_sample.values())/12
    start_mean=sum(a/64 for n,k,a in by_sample.values())/12
    output={'generated_utc':datetime.now(timezone.utc).isoformat(),
            'method':'independent decimal read and per-sample sum of stored clipped basin areas',
            'states':777,'singletons':425,'samples':len(by_sample),
            'equal_disorder_state_mean':str(state_mean),
            'equal_disorder_start_mean':str(start_mean),'result':'pass'}
    print(json.dumps(output,indent=2))
