#!/usr/bin/env python3
"""Reconstruct retry histories from the saved seeds and compare full endpoints."""
from __future__ import annotations
import argparse,csv,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from lp_calippso import solve_joint

def main(a):
    rows=list(csv.DictReader(open(a.runs,newline=''))); z=np.load(a.terminals,allow_pickle=True)
    selected=[(i,r) for i,r in enumerate(rows) if int(r['retry_count'])>0]
    if len(rows)!=len(z['radius']): raise ValueError('CSV and NPZ row counts differ')
    out=[]
    for i,r in selected:
        sample=int(r['sample']); n=int(r['n']); start=int(r['start']); mode=r['mode']
        if (sample,n,start,mode)!=(int(z['sample'][i]),int(z['n'][i]),int(z['start'][i]),str(z['mode'][i])):
            raise ValueError('CSV/NPZ row mismatch')
        rng=np.random.default_rng(a.seed0+sample*1009+n*100000)
        starts=rng.random((a.starts,n,2))*float(z['L'][0])
        res=solve_joint(starts[start],z['obstacles'][sample],float(z['L'][0]),include_pairs=(mode=='coupled'),
                        max_iter=100,trust=.35,min_increment=2e-8,terminal_tol=5e-8,gap_tol=5e-8)
        out.append({'sample':sample,'n':n,'start':start,'mode':mode,'retry_count':res.retry_count,
                    'ascent_stop_reason':res.ascent_stop_reason,'terminal_stop_reason':res.stop_reason,
                    'history':res.history,'terminal_position_bitwise_equal':bool(np.array_equal(res.positions,z['positions'][i,:n])),
                    'terminal_radius_bitwise_equal':bool(res.radius==float(z['radius'][i])),
                    'max_position_difference':float(np.max(np.abs(res.positions-z['positions'][i,:n]))),
                    'radius_difference':float(res.radius-float(z['radius'][i]))})
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),'replayed_retry_starts':len(out),
       'bitwise_equal_endpoints':sum(v['terminal_position_bitwise_equal'] and v['terminal_radius_bitwise_equal'] for v in out),
       'note':'Reconstructed deterministically after the original replay; original full-precision endpoints retained in the input NPZ.',
       'events':out}
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+chr(10))
    print(json.dumps({k:v for k,v in d.items() if k!='events'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--runs',required=True);p.add_argument('--terminals',required=True)
    p.add_argument('--out',required=True);p.add_argument('--seed0',type=int,default=20270201);p.add_argument('--starts',type=int,default=3000);main(p.parse_args())

