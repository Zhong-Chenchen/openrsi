"""Assess finite-box calibration and regional MSD from unwrapped mobile trajectories."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from mc import DIAM, periodic
from topology import defect_labels, psi6, torus_bonds


def measure(run,index,skip):
    spec = json.loads((run/'spec.json').read_text())
    folder = run / f'T{index}'
    record = json.loads((folder/'complete.json').read_text())
    pos = np.load(folder/'positions.npy',mmap_mode='r')
    start = np.load(folder/'equilibrated.npy')
    pins = spec['pins']
    n = pos.shape[1]
    box = np.sqrt(n)
    assert np.all(pos[:,:pins]==start[:pins])
    meta = dict(start=spec['start'],seed=spec['seed'],stage=index,gamma=record['gamma'])
    stats = []
    for sample in pos[::skip]:
        u,v,degree = torus_bonds(sample,box)
        labels,_ = defect_labels(u,v,degree)
        order = psi6(sample,box,u,v,degree)
        distances = cKDTree(sample[:pins]%box,boxsize=box).query(sample%box)[0]
        mean_local = abs(order)
        stats.append([abs(order.mean()),mean_local.mean(),mean_local[distances<8*DIAM].mean(),
                      mean_local[distances>24*DIAM].mean(),np.mean(degree!=6),
                      np.mean(labels==1),np.mean(labels==2),np.mean(labels==4),
                      np.mean(labels==3)])
    stats = np.array(stats)
    structural = dict(meta, acceptance=record['acceptance'], snapshots=len(stats))
    names = ['global_psi6','mean_abs_psi6','psi6_I','psi6_II','non6','single','isolated','bound','other']
    structural.update(zip(names,stats.mean(axis=0)))
    structural['global_psi6_first_half'] = stats[:len(stats)//2,0].mean()
    structural['global_psi6_second_half'] = stats[len(stats)//2:,0].mean()
    tree = cKDTree(start[:pins]%box,boxsize=box)
    base_dist = tree.query(start[pins:]%box)[0]
    # Pool origins sampled one Brownian time apart, preserving the denominator.
    if 36%spec['stride']:
        raise ValueError('Choose frame stride dividing 36')
    one = 36//spec['stride']
    origins = pos[one-1::one,pins:]
    dist = tree.query(origins%box)[0]
    records = []
    for bins,near,far in [('PRL',8*DIAM,24*DIAM),('EPJ',2.,14.)]:
        for lag in (1,8,10,16,24,32,64,96,128):
            if lag>=len(origins):
                continue
            delta = origins[lag:]-origins[:-lag]
            dr2 = np.einsum('tij,tij->ti',delta,delta)/(DIAM/2)**2
            for label, r in [('origin',dist[:-lag]),('end',dist[lag:]),
                             ('fixed',np.broadcast_to(base_dist,dr2.shape))]:
                select_near,select_far = r<near,r>far
                if not select_far.any() or not select_near.any():
                    continue
                a = dr2[select_near].mean()
                b = dr2[select_far].mean()
                records.append(dict(meta,bins=bins,label=label,tau=lag,nnear=select_near.sum(),
                                    nfar=select_far.sum(),near=a,far=b,ratio=a/b,excess=a-b))
    return structural,records


def write_csv(path,rows):
    with path.open('w',newline='') as handle:
        writer = csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f'{v:.10g}' if isinstance(v,float) else v for k,v in row.items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('--skip',type=int,default=36)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    structural=[]
    records=[]
    for index in range(len(json.loads((args.run/'spec.json').read_text())['gamma'])):
        summary,msd = measure(args.run,index,args.skip)
        structural.append(summary)
        records.extend(msd)
        print('gamma',summary['gamma'],'structure',
              {k:round(summary[k],5) for k in ('global_psi6','psi6_I','psi6_II','non6','isolated','bound')})
        print('PRL ratios',[(r['tau'],round(r['ratio'],4)) for r in msd
                            if r['label']=='origin' and r['bins']=='PRL'])
    write_csv(args.out/'structure.csv',structural)
    write_csv(args.out/'mobility.csv',records)
