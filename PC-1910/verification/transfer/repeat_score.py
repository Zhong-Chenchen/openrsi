"""Compare three seeds for each source draw. Retain the exact reference-energy proofs."""
from fractions import Fraction
from datetime import datetime, timezone
import json
import numpy as np
from scipy.optimize import linprog

from freeze import HERE, read, digest, SIZES, fit
from panels import index_rows, overlap, labels
from score import write
from mixture import minimize

OUT = HERE/'replications'
SEEDS = range(1910,1913)
DRAWS = (93254,93255,93256)


def freeze():
    files = [HERE/'replication-plan.md',HERE/'replicate.py']
    for draw in DRAWS[1:]:
        pack = OUT/f'input-{draw}.npz'
        files.append(pack)
        for n in SIZES:
            for seed in SEEDS:
                path = OUT/f'graph-{draw}-{n}-{seed}.npz'
                with np.load(path) as a:
                    assert str(a['source'])==digest(pack)
                    assert len(a['pred'])==12374 and np.isfinite(a['pred']).all()
                files.append(path)
    record = {str(p.relative_to(HERE)):digest(p) for p in files}
    target = OUT/'lock.json'
    if not target.exists():
        with target.open('x') as f:
            json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),files=record),f,indent=2)
            f.write('\n')
    assert json.loads(target.read_text())['files']==record
    print('lock',digest(target),len(record),flush=True)


def oracle(counts,energies,n,query):
    active = np.flatnonzero(query)
    tr = counts[:n]
    ix = np.flatnonzero(tr[:,active].sum(axis=1)==tr.sum(axis=1))
    candidates = tr[ix][:,active].astype(int)
    composition = query[active].astype(int)
    if not len(ix):
        return dict(empty=True)
    x = candidates / candidates.sum(axis=1,keepdims=True)
    t = composition/composition.sum()
    flag = linprog(np.zeros(len(ix)),A_eq=x.T,b_eq=t,method='highs')
    if not flag.success:
        assert flag.status==2
        sep = linprog(np.zeros(len(t)),A_ub=x-t,b_ub=-np.ones(len(ix)),
                      bounds=(None,None),method='highs')
        assert sep.success
        direction = [int(round(v*1.e9)) for v in sep.x]
        return dict(separator=direction)
    endpoints = [minimize(candidates,composition,ix,sign*energies[ix]) for sign in (1,-1)]
    return dict(eligible=len(ix),ends=endpoints)


def evaluate(draw):
    table,rows,ids,formula,p = index_rows('OQ')
    if draw==93254:
        base = [json.loads((HERE/f'mixture/OQ-{n}.json').read_text()) for n in SIZES]
    else:
        with np.load(OUT/f'input-{draw}.npz') as f:
            np.testing.assert_array_equal(f['ids'][57500:],ids)
            np.testing.assert_array_equal(f['rows'][57500:],rows)
            counts,train = f['counts'],f['train_y']
            p = f['poor']/counts[57500:].sum(axis=1)
    values = []
    for n in SIZES:
        forecasts = []
        for seed in SEEDS:
            path = fit('graph',n,seed) if draw==93254 else OUT/f'graph-{draw}-{n}-{seed}.npz'
            with np.load(path) as f:
                forecasts.append(f['pred'])
        values.append(forecasts)
    pred = np.array(values)
    target = labels('OQ',rows)
    errors = abs(pred.mean(axis=1)-target)
    largest = abs(pred-target).max(axis=1)
    binary = [overlap(formula,x<.5,x>=.5) for x in p]
    fixed = overlap(formula,p[0]<.5,p[1]>=.5)
    basic = []
    for i,n in enumerate(SIZES):
        for name,support in [('matched',binary[i]),('fixed',fixed)]:
            for side,ix in zip(('low','high'),support):
                basic.append(dict(draw=draw,n=n,group=name,side=side,formulas=len(set(formula[ix])),
                                  count=len(ix),mae=errors[i,ix].mean(),hits=int((errors[i,ix]<.1).sum())))
    old = [r for r in read(HERE/'mixture/cases.csv') if r['dataset']=='OQ' and r['side']=='high']
    prior = {int(r['id']) for r in old}
    selected = {int(r['id']) for r in old if r['candidates_20000'] and
                all(float(r[f'loss_{n}'])<.1 and float(r[f'reference_error_{n}'])>=.1 for n in SIZES)}
    assert len(selected)==20 and 1505989 in selected
    cases,proofs = [],{}
    for ix in sorted(set(np.r_[fixed[0],fixed[1],np.where(np.isin(ids,list(prior)))[0]])):
        id_ = str(ids[ix])
        side = 'high' if ix in fixed[1] else 'low' if ix in fixed[0] else 'outside'
        row = dict(draw=draw,id=id_,formula=formula[ix],side=side,y=target[ix],
                   old_high=int(int(id_) in prior),old_twenty=int(int(id_) in selected),
                   max_loss=errors[:,ix].max(),max_seed_loss=largest[:,ix].max())
        for i,n in enumerate(SIZES):
            row[f'p_{n}'] = p[i,ix]
            row[f'pred_{n}'] = pred[i,:,ix].mean()
            if draw==93254:
                witness = base[i].get(id_)
                ends = witness['results']['reference'] if witness else None
            else:
                key = f'{formula[ix]}-{n}'
                if key not in proofs:
                    proofs[key] = oracle(counts,train,n,counts[57500+ix])
                ends = proofs[key].get('ends')
            if ends:
                lo,hi = Fraction(ends[0]['bound']),-Fraction(ends[1]['bound'])
                y = Fraction(float(target[ix]))
                row[f'floor_{n}'] = float(max(0,lo-y,y-hi))
        cases.append(row)
    if proofs:
        (OUT/f'proof-{draw}.json').write_text(json.dumps(proofs,sort_keys=True,indent=1)+'\n')
    return basic,cases


def summarize(rows):
    output = []
    for name in ['low','high','old_high','old_twenty','1505989']:
        if name in ('low','high'):
            group = [r for r in rows if r['side']==name]
        elif name=='1505989':
            group = [r for r in rows if r['id']==name]
        else:
            group = [r for r in rows if r[name]]
        defined = [r for r in group if 'floor_20000' in r and 'floor_55000' in r]
        accurate = [r for r in defined if r['max_loss']<.1]
        exclude = [r for r in accurate if min(r['floor_20000'],r['floor_55000'])>=.1]
        record = dict(draw=rows[0]['draw'],cohort=name,total=len(group),
                      same_high=sum(r['side']=='high' for r in group),
                      high_by_p=sum(r['p_55000']>=.5 for r in group),
                      successes=sum(r['max_loss']<.1 for r in group),feasible=len(defined),
                      feasible_hits=len(accurate),both=len(exclude),formulas=len({r['formula'] for r in exclude}),
                      all_seed=sum(r['max_seed_loss']<.1 for r in exclude),
                      fixed_high_excluded=sum(r['side']=='high' for r in exclude))
        output.append(record)
        print(*record.values(),flush=True)
    return output


if __name__=='__main__':
    freeze()
    bins,cases,totals=[],[],[]
    for draw in DRAWS:
        summary,data=evaluate(draw)
        bins.extend(summary)
        cases.extend(data)
        totals.extend(summarize(data))
    for name,table in [('bins',bins),('cases',cases),('summary',totals)]:
        write('replications/'+name+'.csv',table)
    print('PASS',len(bins),len(cases),len(totals))
