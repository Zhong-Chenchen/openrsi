"""Find separating directions by projection on a small, expanding active hull.

Only the final dot products against *all* training points count as certificates.
A stalled search never counts as a negative certificate.
"""
import argparse
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

from hidden import DEST, CACHE, SIZES, network_files


def affine_step(train, query, indices, convex):
    # Closest point of the affine hull of the active set. If negative weights
    # occur, move to the first feasible boundary and continue on that face.
    while len(indices)>1:
        rows = train[indices]
        a = (rows[1:]-rows[0]).T
        beta = np.linalg.lstsq(a, query-rows[0], rcond=1e-12)[0]
        attempt = np.r_[1.-beta.sum(),beta]
        bad = attempt < -1e-12
        if not bad.any():
            convex = np.maximum(attempt,0)
            return indices,convex/convex.sum()
        fraction = np.min(convex[bad]/(convex[bad]-attempt[bad]))
        convex = convex + fraction*(attempt-convex)
        keep = convex>1.e-12
        indices,convex = indices[keep],convex[keep]
        convex /= convex.sum()
    return indices,convex


def separate(train,queries,iterations):
    norm = (train**2).sum(axis=1)
    start = np.argmin(norm[:,None]-2*(train @ queries.T),axis=0)
    direction = np.zeros_like(queries)
    best = np.full(len(queries),-np.inf)
    supports = [np.array([i]) for i in start]
    weights = [np.ones(1) for _ in start]
    active = np.arange(len(queries))
    for _ in range(iterations):
        if not len(active):
            break
        x = np.vstack([weights[j] @ train[supports[j]] for j in active])
        normal = queries[active]-x
        size = np.linalg.norm(normal,axis=1)
        normal /= np.maximum(1e-14,size[:,None])
        score = train @ normal.T
        add = np.argmax(score,axis=0)
        gap = (normal*queries[active]).sum(axis=1)-score[add,np.arange(len(add))]
        improved = gap>best[active]
        best[active[improved]] = gap[improved]
        direction[active[improved]] = normal[improved]
        pending = []
        for j,k,v,d in zip(active,add,gap,size):
            if v>.001 or d<1e-9 or k in supports[j]:
                continue
            ids, coeff = affine_step(train,queries[j],np.r_[supports[j],k],np.r_[weights[j],0.])
            if k in ids:
                pending.append(j)
            supports[j],weights[j] = ids,coeff
        active = np.asarray(pending,dtype=int)
    count = max(map(len,supports))
    mix = np.zeros((len(queries),count))
    rows = np.zeros((len(queries),count),dtype=int)
    for i,(indices,coef) in enumerate(zip(supports,weights)):
        mix[i,:len(coef)] = coef
        rows[i,:len(coef)] = indices
    point = np.einsum('ik,ikj->ij',mix,train[rows])
    upper = np.linalg.norm(queries-point,axis=1)
    magnitude = np.linalg.norm(direction,axis=1)
    direction /= np.maximum(1.,magnitude[:,None])
    gap = (queries*direction).sum(axis=1)-(train @ direction.T).max(axis=0)
    assert np.all(gap <= upper+1.e-9)
    return dict(direction=direction,margin=gap,indices=rows,coeff=mix,residual=upper)


def composition(name,n):
    path = DEST / f'{name}-{n}-panel.npz'
    with np.load(path) as f:
        counts = f['counts']
    fraction = counts/counts.sum(axis=1,keepdims=True)
    tr,te = fraction[:n],fraction[n:]
    width = np.max(np.count_nonzero(te,axis=1))+1
    chosen = np.zeros((len(te),width),dtype=int)
    weights = np.zeros((len(te),width))
    for i,t in enumerate(te):
        mask = t>0
        sub = np.where(tr[:,mask].sum(axis=1)>1-1e-12)[0]
        if not len(sub):
            continue
        x,unique = np.unique(tr[sub][:,mask],return_index=True,axis=0)
        result = linprog(np.zeros(len(x)),A_eq=x.T,b_eq=t[mask],method='highs',
                         options=dict(primal_feasibility_tolerance=1e-9))
        if result.success:
            nz = np.flatnonzero(result.x>0.)
            chosen[i,:len(nz)] = sub[unique[nz]]
            weights[i,:len(nz)] = result.x[nz]
        else:
            assert result.status==2
    error = abs(np.einsum('ij,ijk->ik',weights,tr[chosen])-te).max(axis=1)
    print(name,n,'composition witnesses', (error<1.e-9).sum(), 'of',len(te),flush=True)
    np.savez_compressed(DEST/f'{name}-{n}-fractions.npz',indices=chosen,coeff=weights,residual=error)


def run(name,n):
    composition(name,n)
    all_vectors, records = [],[]
    for f in network_files(name,n):
        seed = int(f.stem.split('-')[-1])
        tag = f'{name}-{n}-{seed}'
        raw = np.load(CACHE/f'hidden-{tag}.npy',mmap_mode='r')
        query = raw[n:]
        result = separate(raw[:n],query,70)
        with np.load(DEST/(tag+'.npz')) as pack:
            delta = abs(pack['train']*pack['scale']-raw[:n]).max(axis=0)
            assert np.all(delta <= pack['limit'])
            np.testing.assert_array_equal(query,pack['query'])
        print(tag,'separated',sum(result['margin']>1.e-7),'inside',sum(result['residual']<1.e-8),
              'of',len(query),flush=True)
        np.savez_compressed(DEST/(tag+'-proof.npz'),**result)
        all_vectors.append(raw)
        records.append(result)
    margins = np.stack([r['margin'] for r in records])
    winner = margins.argmax(axis=0)
    best = margins.max(axis=0)
    direction = np.zeros((len(best),len(records),32))
    for j,idx in enumerate(winner):
        direction[j,idx] = records[idx]['direction'][j]
    unresolved = np.where(best<=.001)[0]
    if len(unresolved):
        x = np.hstack(all_vectors)
        z = separate(x[:n],x[n:][unresolved],100)
        use = z['margin']>best[unresolved]
        direction[unresolved[use]] = z['direction'][use].reshape(-1,len(records),32)
        best[unresolved[use]] = z['margin'][use]
    np.savez_compressed(DEST/f'{name}-{n}-joint.npz', direction=direction, margin=best)
    print(name,n,'joint',sum(best>1.e-7), 'of', len(best), flush=True)


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('names', nargs='+', choices=['OQ','MP','U5'])
    for ds in cli.parse_args().names:
        for size in SIZES:
            run(ds,size)
