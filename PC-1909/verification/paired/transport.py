"""Lower bounds on translation- and permutation-invariant discrepancy to a recorded path."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np

from recheck import decode
from summarize import HERE, rows, write, classify


def arcs(x, y):
    """Within-species means and variances of every cyclic pairing along an axis."""
    x = np.sort(x % 1, axis=1)
    y = np.sort(y % 1)
    m = len(y)
    offsets = np.arange(m)[:,None]+np.arange(m)
    rotated = y[offsets%m] + offsets//m
    diff = x[:,None,:] - rotated[None,:,:]
    mean = diff.mean(axis=2)
    energy = np.mean((diff-mean[:,:,None])**2,axis=2)
    return mean, energy


def axis_lower(x,y,li):
    p = li.mean()
    a,u = arcs(x[:,li],y[li])
    b,v = arcs(x[:,~li],y[~li])
    gap = a[:,:,None]-b[:,None,:]
    gap -= np.rint(gap)
    cost = p*u[:,:,None]+(1-p)*v[:,None,:]+p*(1-p)*gap**2
    return cost.min(axis=(1,2))


def bounds(frames,query,cell,li):
    inv = np.linalg.inv(cell)
    heights = 1/np.linalg.norm(inv,axis=0)
    unit = inv*heights
    radius = np.linalg.norm(unit,ord=2)
    smallest = np.linalg.svd(cell,compute_uv=False).min()
    pieces = []
    for first in range(0,len(frames),128):
        x = frames[first:first+128]
        squared = np.column_stack([axis_lower(x[:,:,j],query[:,j],li) for j in range(3)])
        projected = np.sqrt(squared)*heights
        pieces.append(np.maximum.reduce([projected.max(axis=1),np.linalg.norm(projected,axis=1)/radius,
                                         smallest*np.sqrt(squared.sum(axis=1))]))
    lower = np.concatenate(pieces)
    direct = frames-query
    direct -= np.rint(direct)
    upper = np.sqrt(np.mean(np.sum((direct@cell)**2,axis=2),axis=1))
    assert (lower <= upper+1e-10).all()
    return lower,upper


def work(r):
    a,b = [decode(r,k) for k in ('default','p')]
    assert a['sha']==r['default_hash'] and b['sha']==r['p_hash']
    assert a['labels']==b['labels'] and all(len(s)==1 for s in a['labels'])
    symbol = np.array([s[0]['element'] for s in a['labels']])
    assert set(symbol)=={'Li','Si'} and (symbol=='Li').sum()*19==15*len(symbol)
    k = int(r['shared_updates'])
    rec = {key:r[key] for key in ['identifier','prior','default_n','p_n','sites','tail_twice']}
    rec['transition'] = classify(r)
    used = {}
    for view,idx in [('shared',k),('terminal',len(b['v'])-1)]:
        if idx not in used:
            used[idx] = bounds(a['x'],b['x'][idx],a['matrix'][0],symbol=='Li')
        lb,ub = used[idx]
        closest = lb.argmin()
        aligned = 2*k if view=='shared' else len(a['x'])-1
        metric = 'last_twice_atoms' if view=='shared' else 'end_atoms'
        if r[metric]:
            assert abs(ub[aligned]-float(r[metric]))<1.e-10
        rec.update({view+'_frame':idx+1,view+'_lb':lb[closest],view+'_closest_lb_frame':closest+1,
                    view+'_ub':ub.min(),view+'_aligned_lb':lb[aligned],view+'_aligned_ub':ub[aligned],
                    view+'_volume':abs(np.log(a['v']/b['v'][idx])).min(),
                    view+'_energy':abs(a['e']-b['e'][idx]).min()})
    return rec


def evaluate(data):
    groups = []
    for transition in ['recovery','both_clean','reverse','both_cap']:
        for horizon in ['all','by1000','later']:
            for sample in ['all','original','extension']:
                part = [r for r in data if r['transition']==transition
                        and (horizon=='all' or (horizon=='by1000')==(int(r['p_n'])<=1000))
                        and (sample=='all' or (sample=='original')==(int(r['prior'])==1))]
                if not part:
                    continue
                row = dict(transition=transition,sample=sample,horizon=horizon,n=len(part))
                for view in ['shared','terminal']:
                    for feature in ['lb','ub','aligned_lb','aligned_ub','energy','volume']:
                        key = view+'_'+feature
                        row[key+'_median'] = np.median([float(r[key]) for r in part])
                    for tol in [.05,.1,.2]:
                        row[f'{view}_above_{tol}'] = sum(float(r[view+'_lb'])>tol+1e-9 for r in part)
                        row[f'{view}_within_{tol}'] = sum(float(r[view+'_ub'])<tol-1e-9 for r in part)
                if sample=='all':
                    print(transition,horizon,len(part),row['shared_above_0.1'],row['terminal_above_0.1'],
                          row['shared_lb_median'],row['terminal_lb_median'],flush=True)
                groups.append(row)
    write('transport-groups.csv',groups)


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('--raw',action='store_true')
    cli.add_argument('--workers',type=int,default=2)
    args = cli.parse_args()
    paths = [r for r in rows('full.csv') if r['paired']=='1']
    if args.raw:
        output = []
        with ProcessPoolExecutor(args.workers) as workers:
            for j,r in enumerate(workers.map(work,paths),1):
                output.append(r)
                if j%100==0:
                    print(j,flush=True)
        write('transport.csv',output)
    data = rows('transport.csv')
    assert len(data)==770 and [r['identifier'] for r in paths]==[r['identifier'] for r in data]
    evaluate(data)
    print('PASS',sha256((HERE/'transport.csv').read_bytes()).hexdigest())
