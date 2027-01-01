#!/usr/bin/env python3
"""Post hoc but fixed-model extra chains and finite-size checks, no refit."""
import argparse,csv,json
from pathlib import Path
import sys
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=HERE/'results');a=p.parse_args()
    t=run.hnc.Hankel(run.NGRID,run.RGRID)
    B=np.genfromtxt(a.out/'bridge_gamma10.csv',delimiter=',',names=True)['B_operational']
    refs={G:np.load(run.ROOT/f'baseline/results/N768_R30/G{G}.npz') for G in [10,36]}
    bases={G:{k:x[k] for k in ('g','sk','gamma')} for G,x in refs.items()}
    pred={};routes={}
    for G in [10,36]:
        pred[G],routes[G]=run.solve_with_continuation(t,G,B*(G/10),bases[G]['gamma'])
    cases=[('training_same_chain',10,64,'baseline_g10_n64_s62991001'),
           ('different_seed',10,64,'baseline_g10_n64_s62991002'),
           ('different_seed_and_size',10,100,'baseline_g10_n100_s62991003'),
           ('primary_holdout',36,100,'baseline_g36_n100_s62993601'),
           ('different_seed',36,100,'baseline_g36_n100_s62993602'),
           ('different_seed_and_size',36,64,'baseline_g36_n64_s62993603')]
    rows=[]
    for label,G,N,name in cases:
        d=run.data(run.ROOT/'simulation'/name); m,_=run.metrics(t,d,bases[G],pred[G]);
        row={'case':label,'G':G,'N':N,'data':d['id'],'blocks':len(d['blocks']),
             'g':m['g'],'S':m['S'],'solver_route':routes[G]}
        rows.append(row); print(json.dumps(row),flush=True)
    (a.out/'extra_checks.json').write_text(json.dumps(rows,indent=2)+'\n')
    with (a.out/'extra_checks.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['case','gamma','N','data','nblocks','g_hnc_rmse',
             'g_bridge_rmse','g_ratio','S_hnc_rmse','S_bridge_rmse','S_ratio'])
        for d in rows:
            w.writerow([d['case'],d['G'],d['N'],d['data'],d['blocks'],d['g']['baseline_rmse'],
                d['g']['bridge_rmse'],d['g']['ratio_bridge_to_hnc'],d['S']['baseline_rmse'],
                d['S']['bridge_rmse'],d['S']['ratio_bridge_to_hnc']])

if __name__=='__main__':main()
