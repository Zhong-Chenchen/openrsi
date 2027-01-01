"""Check all support inequalities with rounding bounds and score the fixed matched cohorts."""
import numpy as np

from freeze import SIZES, digest, read
from panels import overlap
from score import write
from lookup_score import targets, archive, bounds
from lookup import panel, network_files
from hidden import DEST


def projections(train, query, direction, error):
    # Per-column deviations in every train row are bounded by error.
    direction = np.asarray(direction)
    assert np.all(np.linalg.norm(direction,axis=1) <= 1.+1.e-10)
    maximum = (train @ direction.T).max(axis=0)
    center = np.einsum('ij,ij->i',query,direction) - maximum
    radius = abs(direction) @ error + 1e-10
    return center-radius,center+radius


def verify(name,n,fixed,ids):
    path = DEST/f'{name}-{n}-panel.npz'
    with np.load(path) as info:
        np.testing.assert_array_equal(info['index'],fixed)
        np.testing.assert_array_equal(info['id'],ids[fixed])
        x = info['counts'].astype(float)
        x /= x.sum(axis=1,keepdims=True)
        assert len(x)==n+len(fixed)
    with np.load(DEST/f'{name}-{n}-fractions.npz') as fraction:
        rows,w = fraction['indices'],fraction['coeff']
        assert np.all((rows>=0)&(rows<n)) and np.all(w>=-1.e-12)
        point = (x[rows]*w[:,:,None]).sum(axis=1)
        fraction_error = np.max(abs(point-x[n:]),axis=1)
        np.testing.assert_allclose(fraction_error,fraction['residual'],atol=1e-12)
        feasible = (fraction_error<1e-9)&(abs(w.sum(axis=1)-1)<1e-9)
    preds, blocks, queries, errors, margins = [],[],[],[],[]
    for f in network_files(name,n):
        seed = int(f.stem.split('-')[-1])
        prefix = f'{name}-{n}-{seed}'
        with np.load(DEST/(prefix+'.npz')) as arc:
            assert digest(f)==str(arc['network'])
            query = arc['query']
            train = arc['train']*arc['scale']
            uncertainty = arc['limit']
            pred = query @ arc['readout'] + arc['bias']
        with np.load(f) as fit:
            err = abs(pred-fit['pred'][fixed]).max()
            assert err<1.e-5, err
        with np.load(DEST/(prefix+'-proof.npz')) as proof:
            lower,upper = projections(train,query,proof['direction'],uncertainty)
            assert (lower<=proof['margin']).all() and (upper>=proof['margin']).all()
            assert (proof['margin']<=proof['residual']+1e-9).all()
            idx, w = proof['indices'],proof['coeff']
            assert np.all((idx>=0)&(idx<n)) and np.all(w>=0)
            np.testing.assert_allclose(w.sum(axis=1),1.,atol=1e-12,rtol=0.)
            residual = np.linalg.norm(np.einsum('ij,ijk->ik',w,train[idx])-query,axis=1)
            assert np.all(abs(proof['residual']-residual) <= np.linalg.norm(uncertainty)+1.e-10)
        preds.append(pred)
        blocks.append(train)
        queries.append(query)
        errors.append(uncertainty)
        margins.append(lower)
    with np.load(DEST/f'{name}-{n}-joint.npz') as proof:
        flat = proof['direction'].reshape(len(fixed),-1)
        joint,upper = projections(np.hstack(blocks),np.hstack(queries),flat,np.concatenate(errors))
        assert np.all(joint<=proof['margin']) and np.all(upper>=proof['margin'])
    print(name,n,'composition',feasible.sum(),'joint',sum(joint>1e-7),'minimum',joint.min(),
          'all individual',sum(np.min(margins,axis=0)>1e-7),flush=True)
    return feasible,joint,np.array(margins),np.array(preds)


def score(name):
    _,rows,ids,keys,p = panel(name)
    lo,hi = overlap(keys,p[0]<.5,p[1]>=.5)
    fixed = np.r_[lo,hi]
    data = [verify(name,n,fixed,ids) for n in SIZES]
    composition,joint,margin,forecasts = [np.stack(v) for v in zip(*data)]
    y = targets(name,rows)[fixed]
    raw = forecasts.mean(axis=1)
    loss = abs(raw-y)
    base,stats = archive(name,rows)
    np.testing.assert_allclose(raw,base.sum(axis=2)[:,fixed],atol=1.e-10)
    intervals = {}
    for mode in ['five','twenty','refine5']:
        b = bounds(base,stats,mode,'poor')[:,fixed]
        intervals[mode] = np.maximum(b[:,:,0]-y,y-b[:,:,2])
    robust,affected = [],[]
    for n in SIZES:
        folder = DEST.parent/('lookup' if name=='U5' else 'interaction')
        with np.load(folder/f'{name}-{n}.npz') as ref:
            m = ref['outputs'].mean(axis=0)[fixed]
            robust.append(abs(m[:,1]-y)+m[:,4])
            affected.append(ref['exposure'][fixed]>0)
    robust = np.array(robust)
    active = np.all(affected,axis=0)
    detail = []
    for j,ix in enumerate(fixed):
        row = dict(dataset=name,side='low' if j<len(lo) else 'high',id=ids[ix],formula=keys[ix],y=y[j],
                   exposure=int(active[j]))
        for i,n in enumerate(SIZES):
            row.update({f'p_{n}':p[i,ix],f'composition_{n}':int(composition[i,j]),
                        f'joint_margin_{n}':joint[i,j],f'least_margin_{n}':margin[i,:,j].min(),
                        f'mean_pred_{n}':raw[i,j],f'max_seed_loss_{n}':abs(forecasts[i,:,j]-y[j]).max(),
                        f'order4_radius_loss_{n}':robust[i,j]})
            row.update({f'best_{mode}_{n}':max(0.,values[i,j]) for mode,values in intervals.items()})
            for k,f in enumerate(network_files(name,n)):
                seed=f.stem.split('-')[-1]
                row[f'margin_{n}_{seed}'] = margin[i,k,j]
                row[f'prediction_{n}_{seed}'] = forecasts[i,k,j]
        detail.append(row)
    results = []
    for side,sl in [('low',slice(0,len(lo))),('high',slice(len(lo),None))]:
        for size,sel in [('20k',[0]),('55k',[1]),('both',[0,1])]:
            for tol in [.10,.05]:
                def every(x):
                    return np.all(x[sel],axis=0)
                def total(x):
                    return int(x[sl].sum())
                comp = every(composition)
                hull = every(joint>1.e-7)
                each = every(margin.min(axis=1)>1.e-7)
                strict = every(margin.min(axis=1)>1.e-4)
                hit = every(loss<tol)
                all_fits = every(abs(forecasts-y).max(axis=1)<tol)
                cert = every(robust<tol)
                excluded = {mode:~every(b<tol) for mode,b in intervals.items()}
                support = comp & each & hit
                outcome = dict(dataset=name,side=side,size=size,tolerance=tol,count=len(fixed[sl]),
                    formulas=len(set(keys[fixed[sl]])),hits=total(hit),comp=total(comp),joint=total(hull),
                    every_network=total(each),every_network_strict=total(strict),
                    joint_hits=total(hull&hit),every_hits=total(each&hit),comp_every=total(comp&each),
                    comp_every_hits=total(support),comp_strict_hits=total(comp&strict&hit),
                    comp_every_all_seed_hits=total(comp&each&all_fits),
                    comp_every_cert=total(support&cert),comp_every_exposed_cert=total(support&cert&active),
                    comp_every_five_excluded=total(support&excluded['five']),
                    comp_every_twenty_excluded=total(support&excluded['twenty']),
                    comp_every_cert_five=total(support&cert&excluded['five']),
                    comp_every_cert_five_exposed=total(support&cert&excluded['five']&active),
                    comp_every_all_seed_five=total(comp&each&all_fits&excluded['five']))
                results.append(outcome)
                if size=='both' and tol==.10:
                    print(*outcome.values(),flush=True)
    return detail,results


if __name__=='__main__':
    cases, results = [],[]
    for name in ['OQ','MP','U5']:
        d, r = score(name)
        cases.extend(d)
        results.extend(r)
    write('hull/cases.csv',cases)
    write('hull/summary.csv',results)
    print('PASS',len(cases),len(results))
