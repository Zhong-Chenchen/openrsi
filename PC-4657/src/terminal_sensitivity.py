#!/usr/bin/env python3
"""Per-disorder/per-protocol terminal-key frequency sensitivity, not basin volumes."""
from __future__ import annotations
import argparse, csv, json, math
from collections import Counter
from pathlib import Path
import numpy as np


def metrics(rows):
    if not rows:
        return {'n':0,'unique_keys':0,'singleton_fraction':None,
                'var_log_key_uniform':None,'var_log_key_frequency_weighted':None}
    counts=np.asarray(list(Counter(r['state'] for r in rows).values()),float)
    probs=counts/counts.sum(); logs=np.log(probs); mean=np.average(logs,weights=probs)
    return {'n':len(rows),'unique_keys':len(counts),'singleton_fraction':float(np.mean(counts==1)),
            'var_log_key_uniform':float(np.var(logs)),
            'var_log_key_frequency_weighted':float(np.average((logs-mean)**2,weights=probs))}


def main(a):
    rows=list(csv.DictReader(open(a.runs,newline=''))); rechecks={}
    if a.recheck_records:
        for rec in csv.DictReader(open(a.recheck_records,newline='')):
            rechecks[(int(rec['sample']),int(rec['start']),rec['mode'])]=rec
    for r in rows:
        r['sample']=int(r['sample']); r['start']=int(r['start']); r['radius']=float(r['radius'])
    pairs={(r['sample'],r['start'],r['mode']):r for r in rows}
    rmode=math.sqrt(1/math.pi); out={'runs':len(rows),'bands':[],
         'scope':'Four-decimal contact/position keys; counts can split continuous endpoint families and do not prove basin volumes.'}
    for sample in sorted({r['sample'] for r in rows}):
      for mode in ('coupled','no_pair'):
       for eps in (.04,.08,.12):
        sub=[r for r in rows if r['sample']==sample and r['mode']==mode and abs(r['radius']-rmode)<=eps]
        def pair_records(r):
            c=pairs.get((sample,r['start'],'coupled')); q=pairs.get((sample,r['start'],'no_pair'))
            return (c,q) if c and q else ()
        subsets={'all':sub,
                 'bounded_lp_tolerance_pass':[r for r in sub if r.get('bounded_lp_tolerance_pass',r.get('converged'))=='1'],
                 'paired_no_retries':[r for r in sub if pair_records(r) and all(int(p['retry_count'])==0 for p in pair_records(r))],
                 'observed_full_rank':[r for r in sub if int(r['nullity'])==0]}
        if rechecks:
            subsets['paired_raw_lp_pass']=[r for r in sub if all(rechecks.get((sample,r['start'],m),{}).get('raw_pass')=='1' for m in ('coupled','no_pair'))]
        out['bands'].append({'sample':sample,'mode':mode,'epsilon':eps,
                             'selection':{k:metrics(v) for k,v in subsets.items()}})
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+chr(10));print(json.dumps(out,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--runs',required=True);p.add_argument('--out',required=True)
    p.add_argument('--recheck-records'); main(p.parse_args())

