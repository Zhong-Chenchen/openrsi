"""Independent simulation replay by direct absolute errors and extended-precision sums."""
from pathlib import Path
import numpy as np
from numerical_audit import read_reference, table, N

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'calibration'


def vector(seed,size):
    with np.load(ROOT/f'forecasts/cuda-{seed}-{size}.npz') as f:
        np.testing.assert_array_equal(ids,f['entry_id'])
        return f['values'][:N,0].astype(float)


def check_limits(diffs,raw,record):
    limit = float(record['mae'])
    if not record['low']:
        assert abs(raw-np.median(raw)).mean()>=limit
        return None
    result = []
    for key,side,sign in [('left','low',-1),('right','high',1)]:
        edge = np.longdouble(record[side])
        t = np.longdouble(record[key])
        assert t>=0 and np.mean(abs(raw.astype(np.longdouble)-edge))<limit
        u = t*sign*(diffs.astype(np.longdouble)-edge)
        val = np.log(np.mean(np.exp(u)))
        assert val<=float(record['log_'+key])+1e-13
        result.append(val)
    return result


ids,y,_,systems,_ = read_reference()
y = y[:N]
with np.load(OUT/'samples.npz') as inp:
    folds,draw = inp['fold'],inp['draws']
assert sum(len(set(systems[:N][folds==k])) for k in range(5))==5804
assert draw.shape==(5,1999,1024)
for k in range(5):
    assert not np.any(folds[draw[k]]==k)
summary = table(OUT/'summary.csv')
audit = table(OUT/'folds.csv')
for seed in (42,123):
    base = vector(seed,8036)
    for size in (24110,80366):
        large = vector(seed,size)
        with np.load(OUT/'loss.npz') as f:
            results = f[f'draw_{seed}_{size}']
        def relevant(r):
            return int(r['seed'])==seed and int(r['n_train'])==size
        budgets = list(filter(relevant,summary))
        tests = list(filter(relevant,audit))
        assert len(tests)==10 and len(budgets)==6
        losses = np.zeros_like(results)
        flags = np.ones((2,*results.shape),dtype=bool)
        bounds = np.zeros((2,len(budgets)))
        for k in range(5):
            ix = folds==k
            residual = (large-y)[ix]
            z = (large-base)[~ix]
            limit = [abs(residual).mean(),abs((base-y)[ix]).mean()]
            for j,comp in enumerate(['large','small']):
                row, = [r for r in tests if int(r['fold'])==k and r['comparator']==comp]
                np.testing.assert_allclose(float(row['mae']),limit[j],atol=1.e-13,rtol=0)
                logs = check_limits(z,residual,row)
                for h,rec in enumerate(budgets):
                    bounds[j,h] += 1 if logs is None else sum(np.exp(int(rec['probes'])*x) for x in logs)
            for h,rec in enumerate(budgets):
                points = draw[k,:,:int(rec['probes'])]
                shift = large[points].mean(axis=1)-base[points].mean(axis=1)
                observed = np.mean(abs(residual[None,:]-shift[:,None]),axis=1)
                losses[h] += observed*ix.sum()/N
                for j in range(2):
                    flags[j,h] &= observed<limit[j]
        np.testing.assert_allclose(results,losses,atol=1e-12,rtol=0)
        for h,row in enumerate(budgets):
            for j,comp in enumerate(['large','small']):
                raw = large if j==0 else base
                assert int(row['beats_'+comp])==sum(losses[h]<np.mean(abs(raw-y)))
                assert int(row['every_fold_'+comp])==sum(flags[j,h])
                assert min(bounds[j,h],1.)<=float(row['failure_bound_'+comp])*(1+1.e-10)+1.e-300
        print(seed,size,'all pooled MAEs',results.size,'max discrepancy',abs(results-losses).max(),flush=True)
print('PASS disjoint folds, common draws, direct losses, crossing counts and exponential bounds')
