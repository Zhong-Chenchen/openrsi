#!/usr/bin/env python3
"""Compare the singleton fraction with the already-recorded Delaunay baseline."""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path


def main(basins, prediction, out):
    with open(basins,newline='') as f:
        rows=list(csv.DictReader(f))
    counts={}
    for r in rows:
        area=float(r['area']); root=float(r['root_area'])
        # n_simplex counts clipped pieces: a single periodic root may straddle
        # the fundamental square. Equality of total areas avoids that artifact.
        single=abs(area-root)<1e-9*max(1.,area)
        s=int(r['sample'])
        c=counts.setdefault(s,{'states':0,'singletons':0,'n_simplex_one':0})
        c['states']+=1; c['singletons']+=single; c['n_simplex_one']+=int(r['n_simplex'])==1
    for c in counts.values(): c['fraction']=c['singletons']/c['states']
    n=sum(x['states'] for x in counts.values())
    k=sum(x['singletons'] for x in counts.values())
    theory=json.load(open(prediction))['unconditional_singleton_fraction_shape_quadrature']
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),
       'source':basins,'states':n,'singletons':k,'pooled_state_fraction':k/n,
       'equal_disorder_mean_fraction':sum(x['fraction'] for x in counts.values())/len(counts),
       'infinite_poisson_state_palm_prediction_quadrature':theory,
       'sample_results':counts,
       'scope':'12 finite periodic samples with exactly 64 iid obstacles each; states in a sample are correlated, so no iid binomial significance claim',
       'singleton_measurement':'basin area equals summed root area; not n_simplex because periodic clipping splits root pieces'}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text)
    print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--basins',default='data/baseline_M64_v4/basins.csv')
    p.add_argument('--prediction',default='results/lune_singleton.json')
    p.add_argument('--out',default='results/lune_baseline_compare.json')
    a=p.parse_args()
    main(a.basins,a.prediction,a.out)
