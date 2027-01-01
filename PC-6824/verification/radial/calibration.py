"""Grouped cross-calibration, empirical resampling and bounds for offset failure."""
from pathlib import Path
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import logsumexp

from evaluate import inputs, write
from controls_lock import HERE, SEEDS, N, natural, locked

OUT = HERE/'calibration'
SIZES = [1,4,16,64,256,1024]
DRAWS = 1999


def risks(residuals,shifts):
    """Evaluate a convex polygon by prefix sums of sorted errors."""
    x = np.sort(residuals)
    total = np.r_[0.,x.cumsum()]
    j = np.searchsorted(x,shifts)
    return (total[-1]-2*total[j]+(2*j-len(x))*shifts)/len(x)


def boundary(residuals,limit):
    median = np.median(residuals)
    def value(z):
        return np.mean(abs(residuals-z))-limit
    if value(median)>=0:
        return None
    low = brentq(value,residuals.min()-limit-1,median,xtol=1e-14)
    high = brentq(value,median,residuals.max()+limit+1,xtol=1e-14)
    # Shrink the open interval to allow for numerical root error.
    low,high = low+1.e-9,high-1.e-9
    assert value(low)<0 and value(high)<0
    return low,high


def tilt(delta,cut,sign):
    x = sign*(delta-cut)
    def empirical(t):
        return float(logsumexp(t*x)-np.log(len(x)))
    if x.mean()>=0:
        return 0.,0.
    t = minimize_scalar(empirical,bounds=(0.,256.),method='bounded').x
    return float(t),min(0.,empirical(t)+1e-10)


def generate(systems):
    rng = np.random.default_rng(682471)
    keys = np.unique(systems)
    assert len(keys)==5804
    membership = np.empty(N,dtype=np.uint8)
    samples = np.empty((5,DRAWS,SIZES[-1]),dtype=np.uint16)
    for k,selection in enumerate(np.array_split(rng.permutation(keys),5)):
        test = np.isin(systems,selection)
        membership[test] = k
        samples[k] = rng.choice(np.flatnonzero(~test),size=(DRAWS,SIZES[-1]))
    dest = OUT/'samples.npz'
    if dest.exists():
        with np.load(dest) as f:
            np.testing.assert_array_equal(f['draws'],samples)
            np.testing.assert_array_equal(f['fold'],membership)
    else:
        np.savez_compressed(dest,draws=samples,fold=membership)
    return membership,samples


def study(seed,size,y,fold,samples):
    a = natural(seed,8036)[:N]
    b = natural(seed,size)[:N]
    delta = b-a
    totals = np.zeros((len(SIZES),DRAWS))
    bound = np.zeros((2,len(SIZES)))
    every = np.ones((2,len(SIZES),DRAWS),dtype=bool)
    exact = 0.
    rows = []
    meta = dict(seed=seed,n_train=size)
    for j,sample in enumerate(samples):
        test = fold==j
        assert (fold[sample]!=j).all()
        cal = delta[~test]
        raw = (b-y)[test]
        limits = [np.mean(abs(raw)),np.mean(abs((a-y)[test]))]
        oracle = np.mean(abs(raw-cal.mean()))
        exact += test.sum()*oracle/N
        shifts = delta[sample].cumsum(axis=1)[:,np.array(SIZES)-1].T/np.array(SIZES)[:,None]
        losses = risks(raw,shifts)
        totals += losses*test.sum()/N
        for k,name in enumerate(['large','small']):
            every[k] &= losses<limits[k]
            rec = dict(**meta,fold=j,rows=test.sum(),comparator=name,mae=limits[k],
                       complement_shift=cal.mean(),centered_mae=oracle)
            window = boundary(raw,limits[k])
            if window is None:
                bound[k] += 1.
            else:
                low,high = window
                tl,gl = tilt(cal,low,-1)
                th,gh = tilt(cal,high,1)
                rec.update(low=low,high=high,left=tl,right=th,log_left=gl,log_right=gh)
                bound[k] += np.exp(gl*np.array(SIZES))+np.exp(gh*np.array(SIZES))
            rows.append(rec)
    base = [np.mean(abs(b-y)),np.mean(abs(a-y))]
    summary = []
    for i,count in enumerate(SIZES):
        q = np.quantile(totals[i],[.025,.5,.975])
        rec = dict(**meta,probes=count,replicates=DRAWS,raw=base[0],small=base[1],
                   complement=exact,mean=totals[i].mean(),q025=q[0],median=q[1],q975=q[2])
        for k,name in enumerate(['large','small']):
            rec['beats_'+name] = int((totals[i]<base[k]).sum())
            rec['every_fold_'+name] = int(every[k,i].sum())
            rec['failure_bound_'+name] = min(1.,bound[k,i])
        summary.append(rec)
        if count==256:
            print(rec,flush=True)
    return rows,summary,totals


if __name__=='__main__':
    locked('duration')
    OUT.mkdir(exist_ok=True)
    _,_,system,labels = inputs([])
    fold,samples = generate(system)
    records,summary,losses = [],[],{}
    for seed in SEEDS:
        for size in [24110,80366]:
            r,s,v = study(seed,size,labels[:N],fold,samples)
            records.extend(r)
            summary.extend(s)
            losses[f'draw_{seed}_{size}'] = v
    write(OUT/'folds.csv',records)
    write(OUT/'summary.csv',summary)
    np.savez_compressed(OUT/'loss.npz',**losses)
    print('PASS',len(records),len(summary))
