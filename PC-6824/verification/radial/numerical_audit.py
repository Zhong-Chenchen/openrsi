"""Second scoring implementation for the natural, matched-update and swap experiments."""
from argparse import ArgumentParser
import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = Path('verification/weight_edit')
N = 13863


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def check(x,y):
    np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-10)


def read_reference():
    with np.load(BASE/'inference.npz') as f:
        z,idx,ids=f['z'],f['ptr'],f['entry_id']
    systems=[]
    h_fraction=[]
    for lo,hi in zip(idx[:-1],idx[1:]):
        sites=z[lo:hi].tolist()
        systems.append('-'.join(str(i) for i in sorted(set(sites))))
        h_fraction.append(sites.count(1)/len(sites))
    source = {int(x['entry_id']):float(x['source_energy']) for x in table(Path('results/frozen/id.csv'))}
    target = {int(x['entry_id']):float(x['e_form']) for x in table(Path('results/h-labels.csv'))}
    assert len(set(ids))==len(ids)==len(source)+len(target)
    assert set(ids[:N])==set(target) and set(ids[N:])==set(source)
    energies = np.array([(source if i>=N else target)[int(k)] for i,k in enumerate(ids)])
    probe=set(systems[:256])
    outside = [j for j in range(N) if systems[j] not in probe]
    assert len(outside)==11879 and len(set(systems[j] for j in outside))==5564
    return ids,energies,np.array(h_fraction),np.array(systems),dict(
        all=np.arange(N),other_rows=np.arange(256,N),disjoint=np.array(outside),id=np.arange(N,N+256))


def resample(systems,values):
    # Index system totals directly rather than multiply by a bootstrap weight matrix.
    keys=sorted(set(systems))
    code={k:i for i,k in enumerate(keys)}
    block=np.array([code[k] for k in systems])
    counts=np.bincount(block)
    totals=np.stack([np.bincount(block,weights=v) for v in values],axis=1)
    means=totals/counts[:,None]
    generator=np.random.Generator(np.random.PCG64(682457))
    estimates=[]
    for _ in range(1999):
        selection=generator.choice(len(counts),size=len(counts),replace=True)
        estimates.append(np.r_[totals[selection].sum(axis=0)/counts[selection].sum(),
                                 means[selection].mean(axis=0)])
    return np.percentile(estimates,[2.5,97.5],axis=0).reshape(2,2,len(values))


def measures(entries,forecasts,subset):
    done=0
    for row in entries:
        name,group=row['method'],row['panel']
        if name not in forecasts or group not in subset:
            continue
        ix=subset[group]
        e=forecasts[name][ix]-truth[ix]
        assert len(e)==int(row['n'])
        check([float(row[k]) for k in ['mae','bias','sd']], [abs(e).mean(),e.mean(),np.std(e)])
        done+=1
    assert done>=len(forecasts)*3
    return done


def compare(rows,values):
    selected=[r for r in rows if r['panel']=='disjoint' and r['effect'] in values]
    assert len(selected)==len(values),(len(selected),len(values))
    i=panels['disjoint']
    sample=np.array([values[r['effect']][i] for r in selected])
    check(sample.mean(axis=1),[float(r['crystal']) for r in selected])
    q=resample(systems[i],sample)
    for j,tail in enumerate(['lo','hi']):
        for k,prefix in enumerate(['crystal_','system_']):
            check(q[j,k],[float(r[prefix+tail]) for r in selected])
    return len(selected)


def raw(seed,n):
    path=HERE/'forecasts'/f'cuda-{seed}-{n}.npz'
    with np.load(path) as f:
        np.testing.assert_array_equal(f['entry_id'],ids)
        return f['values'].astype(float).T


def natural(seed,n,through,stage):
    a,b=raw(seed,8036),raw(seed,n)
    restored=b[2]+(a[0]-a[2])
    mu=np.mean((b[0]-a[0])[:256])
    mu2=np.mean((b[2]-a[2])[:256])
    variants=dict(small=a[0],small_H05=a[2],raw=b[0],H01=b[1],H05=b[2],H10=b[3],other05=b[4],
                  restore=restored,raw_center=b[0]-mu,restore_center=restored-mu2)
    prefix=HERE/f'evaluation{through}'
    tag=f'cuda-{seed}-{n}'
    summary=[r for r in table(prefix/'estimates.csv') if r['late']==tag]
    total=measures(summary,variants,panels)
    gain=lambda v:abs(b[0]-truth)-abs(v-truth)
    nboot=compare([r for r in table(prefix/'contrasts.csv') if r['late']==tag],
        dict(raw_center_gain=gain(b[0]-mu),raw_mae_change=gain(a[0]),restore_gain=gain(restored),
             H05_bias_removed=b[0]-restored,raw_bias_change=b[0]-a[0]))
    with np.load(HERE/'paths'/f'swap-{seed}-{n}.npz') as f:
        np.testing.assert_array_equal(ids,f['ids'])
        v=f['values']
    small,old,new,large=np.moveaxis(v[:,:,0]+v[:,:,1],1,0)
    assert np.max(abs(large-b[0]))<3e-5 and np.max(abs(small-a[0]))<3e-5
    swap=dict(small=small,large=large,old_h_embed=old,new_h_embed=new,
              old_h_site=v[:,0,0]+v[:,3,1],old_host_site=np.where(fraction>0,v[:,3,0]+v[:,0,1],large))
    def filtered(kind):
        return [r for r in table(HERE/f'{stage}-{kind}.csv') if
                int(r['seed'])==seed and int(r['n_train'])==n]
    total+=measures(filtered('estimates'),swap,panels)
    sa,sb,sc,sd=map(lambda x:abs(x-truth),[small,old,new,large])
    nboot+=compare(filtered('effects'),dict(bias_total=large-small,mae_embed=(sc+sd-sa-sb)*.5,
              mae_rest=(sb+sd-sa-sc)*.5,gain_old_h_embed=sd-sb,bias_embed=(new+large-small-old)*.5))
    print('natural and swaps',seed,n,'estimates',total,'contrasts',nboot,flush=True)


def duration(seed):
    cells=dict(A=raw(seed,8036)[0],D=raw(seed,24110)[0],F=raw(seed,80366)[0])
    for name,n in [('B',8036),('C',24110),('E',80366)]:
        fit=HERE/'control'/f'fit-{seed}-{n}.npz'
        with np.load(fit) as f:
            freq=f['frequency']
            assert len(freq)==n and freq.sum()==16*(37650 if n==8036 else 12550)
        with np.load(HERE/'control'/f'pred-{seed}-{n}.npz') as f:
            np.testing.assert_array_equal(ids,f['ids'])
            assert str(f['weights'])==sha256(fit.read_bytes()).hexdigest()
            cells[name]=f['values'].astype(float)
    full=dict(cells)
    z=fraction[:256]
    for k,b in cells.items():
        if k=='A':
            continue
        v=(b-cells['A'])[:256]
        slope=np.dot(z-z.mean(),v-v.mean()) / np.dot(z-z.mean(),z-z.mean())
        full[k+'_center']=b-(fraction>0)*v.mean()
        full[k+'_affine']=b-(fraction>0)*(v.mean()+slope*(fraction-z.mean()))
    def filtered(kind):
        return [r for r in table(HERE/f'duration-{kind}.csv') if int(r['seed'])==seed]
    total=measures(filtered('estimates'),full,panels)
    contrasts={}
    for name,fn in [('bias',lambda x:x-truth),('mae',lambda x:abs(x-truth))]:
        a,b,c,d,e,f=[fn(cells[k]) for k in 'ABCDEF']
        contrasts.update({name+'_sample':(c+d-a-b)/2,name+'_duration':(b+d-a-c)/2,
            name+'_interaction':a+d-b-c,name+'_to10_short':e-a,name+'_to10_duration':f-e})
    for k in ['D','F']:
        for suffix in ['_center','_affine']:
            contrasts[k+suffix+'_gain']=abs(full[k]-truth)-abs(full[k+suffix]-truth)
    count=compare(filtered('effects'),contrasts)
    print('duration',seed,'estimates',total,'contrasts',count,flush=True)


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--early',action='store_true')
    args=cli.parse_args()
    ids,truth,fraction,systems,panels=read_reference()
    for seed in [42,123]:
        for size in ([24110] if args.early else [24110,80366]):
            natural(seed,size,6 if args.early else 8,'swaps3' if args.early else 'swaps10')
        if not args.early:
            duration(seed)
    print('PASS unrounded per-crystal estimates and independent 1999-replicate intervals')
