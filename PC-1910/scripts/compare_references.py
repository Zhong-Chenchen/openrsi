"""Compare native and unified unary-reference JARVIS predictions."""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

from structures import jarvis_records
from uniform import formation, unary_energies

SIZES=(20000,55000)
MODELS=('graph','composition','frozen')

def read(path):
 with path.open(newline='') as f: return list(csv.DictReader(f))

def rows(task):
 t=read(Path('evidence/coverage')/f'{task}.csv')
 return t,np.array([int(r['row']) for r in t]),[r['formula'] for r in t]

def pred(task,size,model):
 t=read(Path('evidence/estimates')/f'{task}-{size}-{model}.csv')
 key='frozen' if model=='frozen' else 'ensemble'
 return np.array([float(r[key]) for r in t])

def groups(formulas, poor, n):
 d=defaultdict(list)
 high=2*poor>=n
 for i,f in enumerate(formulas): d[f].append(i)
 binary={f:(np.array([i for i in ids if not high[i]]),np.array([i for i in ids if high[i]]))
         for f,ids in d.items() if any(not high[i] for i in ids) and any(high[i] for i in ids)}
 return binary

def main():
 rec=jarvis_records(); refs=unary_energies()
 out=[]
 for task in ('J5','J4'):
  table,idx,formulas=rows(task)
  native=np.array([float(rec[i]['formation_energy_peratom']) for i in idx])
  unified=np.array([formation(rec[i],refs) for i in idx])
  shift=np.abs(unified-native)
  for size in SIZES:
   poor=np.array([int(r[f'poor{size}']) for r in table]); n=np.array([int(r['sites']) for r in table])
   groups_now=groups(formulas,poor,n)
   low=np.concatenate([x[0] for x in groups_now.values()]); high=np.concatenate([x[1] for x in groups_now.values()])
   for model in MODELS:
    pn=pred(task,size,model); pu=pred('U'+task[1:],size,model)
    en=np.abs(pn-native); eu=np.abs(pu-unified)
    for scope,ids in [('all',np.arange(len(idx))),('binary_high',high),('binary_low',low)]:
     out.append(dict(task=task,size=size,model=model,scope=scope,rows=len(ids),
      native_mae=f'{en[ids].mean():.12g}',uniform_mae=f'{eu[ids].mean():.12g}',
      native_hit100=int((en[ids]<.1).sum()),uniform_hit100=int((eu[ids]<.1).sum()),
      native_hit050=int((en[ids]<.05).sum()),uniform_hit050=int((eu[ids]<.05).sum()),
      mean_prediction_shift=f'{np.abs(pu-pn).mean():.12g}',max_prediction_shift=f'{np.abs(pu-pn).max():.12g}'))
  outdir=Path('evidence/audit'); outdir.mkdir(exist_ok=True)
  with (outdir/'uniform-vs-native.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n'); w.writeheader(); w.writerows(out)
  with (outdir/'uniform-label-shifts.csv').open('w',newline='') as f:
   w=csv.writer(f,lineterminator='\n'); w.writerow(['task','rows','median_abs_shift','q90_abs_shift','q99_abs_shift','max_abs_shift','gt_1e-3','gt_1e-2','gt_1e-1'])
   for task in ('J5','J4'):
    _,idx,_=rows(task); a=np.array([abs(formation(rec[i],refs)-float(rec[i]['formation_energy_peratom'])) for i in idx])
    w.writerow([task,len(a),*map(lambda x:f'{x:.12g}',np.quantile(a,[.5,.9,.99,1.])),int((a>.001).sum()),int((a>.01).sum()),int((a>.1).sum())])
  print('wrote',len(out),'comparison rows')
if __name__=='__main__': main()
