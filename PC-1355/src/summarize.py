"""Summarize snapshots equally within pin maps, then across independent maps."""
import argparse
import csv
from collections import defaultdict
import math
from pathlib import Path

import numpy as np


def average(rows, key):
    return float(np.mean([float(r[key]) for r in rows]))


def fraction(rows, key):
    denom=sum(int(r['defects']) for r in rows)
    if not denom:
        return float('nan')
    numerator=sum(float(r[key]) for r in rows)
    return numerator/denom


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',nargs='+',type=Path)
    parser.add_argument('--prefix',type=Path,required=True)
    args=parser.parse_args()
    groups=defaultdict(list)
    for path in args.inputs:
        with path.open() as f:
            for r in csv.DictReader(f):
                groups[(r['run'],r['stage'],r['gap'],r['threshold'])].append(r)
    map_rows=[]
    for (name,stage,gap,threshold),rows in sorted(groups.items()):
        rows.sort(key=lambda r:int(r['frame']))
        sample=rows[0]
        initial=('commensurate' if sample['protocol']=='commensurate' else
                 'fluid' if name.startswith('base-') or name.startswith('probe-') else 'implanted')
        halfway=len(rows)//2
        first,last=rows[:halfway],rows[halfway:]
        total=sum(int(r['defects']) for r in rows)
        map_rows.append(dict(run=name,seed=int(sample['seed']),n=int(sample['n']),
                             protocol=sample['protocol'],initial=initial,stage=stage,
                             gamma_inverse=float(sample['gamma_inverse']),gap=float(gap),
                             threshold=float(threshold),frames=len(rows),defect_total=total,
                             defect_density=average(rows,'defect_density'),
                             cluster_fraction=fraction(rows,'cluster_ge6_defects'),
                             array_fraction=2*fraction(rows,'array_pairs'),
                             gb_fraction=2*fraction(rows,'gb_pairs'),
                             psi6=average(rows,'psi6'),psiT=average(rows,'psiT'),
                             drift_psi6=average(last,'psi6')-average(first,'psi6') if first else float('nan'),
                             drift_defect_density=average(last,'defect_density')-average(first,'defect_density') if first else float('nan')))
    population=defaultdict(list)
    for row in map_rows:
        key=(row['n'],row['protocol'],row['initial'],row['stage'],row['gamma_inverse'],row['gap'],row['threshold'])
        population[key].append(row)
    summary=[]
    keys=['defect_density','cluster_fraction','array_fraction','gb_fraction','psi6','psiT',
          'drift_psi6','drift_defect_density']
    for key,rows in sorted(population.items()):
        n,protocol,initial,stage,temp,gap,threshold=key
        out=dict(n=n,protocol=protocol,initial=initial,stage=stage,gamma_inverse=temp,
                 gap=gap,threshold=threshold,maps=len(rows))
        for column in keys:
            values=np.array([r[column] for r in rows],float)
            values=values[np.isfinite(values)]
            out[column+'_n']=len(values)
            out[column+'_mean']=np.mean(values) if len(values) else float('nan')
            out[column+'_sem']=np.std(values,ddof=1)/math.sqrt(len(values)) if len(values)>1 else float('nan')
        summary.append(out)
    args.prefix.parent.mkdir(parents=True,exist_ok=True)
    for suffix,rows in (('maps',map_rows),('summary',summary)):
        with args.prefix.with_name(args.prefix.name+'-'+suffix+'.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    print('summarized',len(map_rows),'run-stage-groups and',len(summary),'ensemble groups')


if __name__=='__main__':
    main()
