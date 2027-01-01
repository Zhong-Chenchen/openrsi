"""An element-conserving oracle over the entire training set and dual witnesses."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

from check_hull import exact_mix, load
from score import write

ROOT = Path(__file__).resolve().parent
HULL = ROOT/'hull'
OUT = ROOT/'mixture'
SCALE = 10**10
SIZES = (20000,55000)


def export(dataset,n,rows):
    cache = Path('.cache/features')
    if dataset == 'OQ':
        store = Path('../PC-6824/local/oqmd')
        has_h = np.load(store/'has_h.npy',mmap_mode='r')
        ptr = np.load(store/'ptr.npy')
        z = np.load(store/'z.npy')
        bit = np.uint64(1) << (z%64).astype(np.uint64)
        count = sum(np.bitwise_count(np.bitwise_or.reduceat(np.where(group,bit,0),ptr[:-1]))
                    for group in (z<64,z>=64))
        pool = np.flatnonzero(~has_h & (count<=4))
        assert len(pool)==983656
        index = np.random.default_rng(93254).permutation(pool)[:n]
        np.testing.assert_array_equal(np.arange(n),rows)
        target = np.load(store/'source_y.npy',mmap_mode='r')[index]
    else:
        code = 'M5' if dataset=='MP' else 'U5'
        with np.load(cache/f'{code}_train.npz') as f:
            np.testing.assert_array_equal(f['rows'][:n],rows)
            index, target = rows, f['target'][:n]
    predictions = []
    for file in sorted(HULL.glob(f'{dataset}-{n}-????.npz')):
        if not file.stem[-4:].isdigit():
            continue
        with np.load(file) as pack:
            raw = np.load(cache/('hidden-'+file.stem+'.npy'),mmap_mode='r')[:n]
            assert (abs(raw-pack['train']*pack['scale']).max(axis=0) <= pack['limit']).all()
            predictions.append(raw @ pack['readout'] + pack['bias'])
    assert len(predictions)==(3 if dataset=='U5' else 6)
    np.savez_compressed(OUT/f'{dataset}-{n}.npz',row=index,reference=target,
                        network=np.mean(predictions,axis=0))


def floor_units(v):
    a,b = float(v).as_integer_ratio()
    return a*SCALE//b


def minimize(source,query,indices,energy):
    """Lower bound by fixed-point feasible dual, upper by exact primal witness."""
    x = source/source.sum(axis=1,keepdims=True)
    z = query/query.sum()
    result = linprog(energy,A_eq=x.T,b_eq=z,method='highs',
                     options={'primal_feasibility_tolerance':1e-9,
                              'dual_feasibility_tolerance':1e-9})
    assert result.success
    active = np.flatnonzero(result.x>1.e-10)
    weights = exact_mix(source[active],query,np.arange(len(query)))
    assert sum(weights)==1 and min(weights)>0
    upper = sum(w*Fraction(float(energy[j])) for j,w in zip(active,weights))
    dual = [floor_units(t) for t in result.eqlin.marginals]
    # The indicator of the element simplex is one on every candidate.
    # Subtract the same integer from all coefficients to cover any violation.
    slack = 0
    for row,y in zip(source.tolist(),energy):
        atoms = sum(row)
        value = sum(v*c for v,c in zip(dual,row))
        slack = max(slack,(value+atoms-1)//atoms-floor_units(y))
    dual = [v-slack for v in dual]
    lower = Fraction(sum(v*int(c) for v,c in zip(dual,query)),SCALE*int(sum(query)))
    assert 0 <= upper-lower < Fraction(1,10**7),(float(upper),float(lower))
    proof = dict(rows=indices[active].tolist(),weights=list(map(str,weights)),
                 dual=dual,bound=str(lower),feasible=str(upper))
    return proof


def build(dataset,n,extract):
    with np.load(HULL/f'{dataset}-{n}-panel.npz') as f:
        counts, ids, rows = f['counts'].astype(int),f['id'],f['rows'][:n]
    if extract:
        export(dataset,n,rows)
    with np.load(OUT/f'{dataset}-{n}.npz') as pack:
        values = {k:pack[k] for k in ('reference','network')}
    with np.load(HULL/f'{dataset}-{n}-fractions.npz') as mix:
        exists = mix['coeff'].sum(axis=1)>.5
    atoms = counts[:n].sum(axis=1)
    record, solved = {},{}
    for i in np.flatnonzero(exists):
        formula = counts[n+i]
        elem = np.flatnonzero(formula)
        key = tuple(Fraction(int(a),int(sum(formula))) for a in formula)
        if key not in solved:
            ix = np.flatnonzero(counts[:n,elem].sum(axis=1)==atoms)
            candidate = counts[ix][:,elem]
            results = {}
            for mode, energies in values.items():
                y = energies[ix]
                results[mode] = [minimize(candidate,formula[elem],ix,sign*y) for sign in (1,-1)]
            solved[key] = dict(eligible=len(ix),elements=elem.tolist(),results=results)
        record[str(ids[i])] = solved[key]
    path = OUT/f'{dataset}-{n}.json'
    path.write_text(json.dumps(record,sort_keys=True,indent=1)+'\n')
    print(dataset,n,'feasible queries',len(record),'unique',len(solved),flush=True)
    return record


def score(dataset,proofs):
    cases = [r for r in load(HULL/'cases.csv') if r['dataset']==dataset]
    output = []
    for row in cases:
        obs = Fraction(float(row['y']))
        result = {k:row[k] for k in ('dataset','side','id','formula','y')}
        for n in SIZES:
            key = row['id']
            forecast = Fraction(float(row[f'mean_pred_{n}']))
            result[f'loss_{n}'] = float(abs(forecast-obs))
            result[f'margin_{n}'] = row[f'least_margin_{n}']
            result[f'worst_seed_{n}'] = row[f'max_seed_loss_{n}']
            assert (key in proofs[n]) == bool(int(row[f'composition_{n}']))
            if key not in proofs[n]:
                continue
            current = proofs[n][key]
            result[f'candidates_{n}'] = current['eligible']
            for kind,ends in current['results'].items():
                lo,hi = Fraction(ends[0]['bound']),-Fraction(ends[1]['bound'])
                result[f'{kind}_lo_{n}'] = float(lo)
                result[f'{kind}_hi_{n}'] = float(hi)
                for label,t in [('error',obs),('reach',forecast)]:
                    result[f'{kind}_{label}_{n}'] = float(max(0,lo-t,t-hi))
        output.append(result)
    return output


def summarize(rows):
    summary = []
    for dataset in ['OQ','MP','U5']:
        for side in ['high','low']:
            group = [r for r in rows if r['dataset']==dataset and r['side']==side]
            for size,ns in [('both',SIZES),('20k',[20000]),('55k',[55000])]:
                feasible = [r for r in group if all(f'candidates_{n}' in r for n in ns)]
                for tol in [.1,.05]:
                    def flags(key,op):
                        return np.array([[op(float(r[f'{key}_{n}'])) for n in ns] for r in feasible])
                    hits = flags('loss',lambda a:a<tol).all(axis=1)
                    seed = flags('worst_seed',lambda a:a<tol).all(axis=1)
                    hull = flags('margin',lambda a:a>1e-4).all(axis=1)
                    item = dict(dataset=dataset,side=side,size=size,tolerance=tol,total=len(group),
                                feasible=len(feasible),hits=int(hits.sum()))
                    for kind in ['reference','network']:
                        excluded = flags(kind+'_error',lambda a:a>=tol)
                        outside = flags(kind+'_reach',lambda a:a>1e-7)
                        for k,cond in [('outside',outside.any(axis=1)),('either',excluded.any(axis=1)),
                                       ('every',excluded.all(axis=1)),('allseed',excluded.any(axis=1)&seed),
                                       ('hidden',excluded.any(axis=1)&hull)]:
                            item[kind+'_'+k] = int((hits&cond).sum())
                    summary.append(item)
                    if size=='both' and tol==.1:
                        print(item,flush=True)
    write('mixture/summary.csv',summary)


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--export',action='store_true')
    extract = cli.parse_args().export
    OUT.mkdir(exist_ok=True)
    details = []
    for name in ['OQ','MP','U5']:
        proofs = {n:build(name,n,extract) for n in SIZES}
        details.extend(score(name,proofs))
    write('mixture/cases.csv',details)
    summarize(details)
