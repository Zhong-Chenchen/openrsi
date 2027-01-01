"""Paired intervention outcomes. Use the recorded coefficients, including adverse controls."""
import argparse
import numpy as np

from evaluate import write, inputs, bootstrap
from controls_lock import HERE, SEEDS, CELLS, N, geometry, cell, locked


def summarize(ident, errors, effects, masks, systems, estimates, deltas):
    for panel in ['all','other_rows','disjoint','h_quarter_or_less','h_middle','h_above_half','id']:
        off = panel == 'id'
        sel = np.arange(N,N+256) if off else np.where(masks[panel])[0]
        meta = dict(**ident, panel=panel, n=len(sel))
        if not off:
            keys, group, hits = np.unique(systems[sel], return_inverse=True, return_counts=True)
            meta['systems'] = len(keys)
        else:
            meta['systems'] = ''
        for method, e in errors.items():
            x = e[sel]
            estimates.append(dict(**meta, method=method, bias=x.mean(), mae=abs(x).mean(),
                                  sd=x.std(), positive=(x>0).mean(),
                                  system_bias='' if off else (np.bincount(group, weights=x)/hits).mean(),
                                  system_mae='' if off else (np.bincount(group, weights=abs(x))/hits).mean()))
        if panel not in ('all','other_rows','disjoint'):
            continue
        ci = bootstrap({k:v[sel] for k,v in effects.items()},group,hits)
        deltas.extend(dict(**meta, **r) for r in ci)
        if panel=='disjoint':
            print(ident)
            for r in ci:
                if r['effect'].startswith(('bias_', 'mae_', 'F_', 'D_', 'gain_')):
                    print(r['effect'], *[round(r[k],6) for k in ('crystal','crystal_lo','crystal_hi')])


def path_effects(seed,n,y):
    with np.load(HERE/'paths'/f'swap-{seed}-{n}.npz') as f:
        contributions = f['values'].transpose(1,2,0)
    aa,ab,ba,bb = contributions.sum(axis=1)
    h, host = contributions[3]-contributions[0]
    np.testing.assert_allclose(h+host, bb-aa, atol=1e-12)
    predictions = dict(small=aa,large=bb,old_h_embed=ab,new_h_embed=ba,
                       old_h_site=bb-h,old_host_site=np.where(np.arange(len(y))<N,bb-host,bb))
    errors = {k:v-y for k,v in predictions.items()}
    effects = dict(bias_h_site=h,bias_host_site=host)
    for name, matrix in [('bias',contributions.sum(axis=1)),('mae',abs(contributions.sum(axis=1)-y)),
                         ('hsite',contributions[:,0]),('host',contributions[:,1])]:
        a,b,c,d = matrix
        effects[name+'_total'] = d-a
        effects[name+'_embed'] = ((c-a)+(d-b))/2
        effects[name+'_rest'] = ((b-a)+(d-c))/2
        effects[name+'_interaction'] = d-b-c+a
        np.testing.assert_allclose(effects[name+'_embed']+effects[name+'_rest'],d-a,atol=1.e-12)
    for name in ['old_h_embed','old_h_site','old_host_site']:
        effects['gain_'+name] = abs(errors['large'])-abs(errors[name])
        np.testing.assert_allclose(errors[name][N:],errors['large'][N:],atol=3e-5,rtol=0)
    return errors,effects


def matched(seed,ids,ratio,y,coeff):
    errors = {}
    effects = {}
    for key in CELLS:
        p = cell(seed, key, ids)
        mean, alpha, slope = coeff[f'{seed}-{key}']
        errors[key] = p-y
        if key!='A':
            errors[key+'_center'] = p - np.where(ratio>0,mean,0.)-y
            errors[key+'_affine'] = p - np.where(ratio>0,alpha+ratio*slope,0.)-y
            for label in ['center','affine']:
                r = errors[key+'_'+label]
                np.testing.assert_array_equal(r[N:],errors[key][N:])
                effects[key+'_'+label+'_gain'] = abs(errors[key])-abs(r)
                effects[key+'_'+label+'_vs_A'] = abs(r)-abs(errors['A'])
    for name,fn in [('bias',lambda x:x),('mae',np.abs)]:
        a,b,c,d,e,f = (fn(errors[k]) for k in CELLS)
        change = dict(sample_short=c-a, sample_long=d-b, duration_small=b-a, duration_mid=d-c,
                      diagonal=d-a, sample=((c-a)+(d-b))/2, duration=((b-a)+(d-c))/2,
                      interaction=d-c-b+a, to10_short=e-a, to10_duration=f-e, to10_diagonal=f-a)
        np.testing.assert_allclose(change['sample']+change['duration'], d-a, atol=1.e-12)
        effects.update({name+'_'+k:v for k,v in change.items()})
    return errors,effects


def main(stage):
    coefficients = locked(stage)
    ids, ratio = geometry()
    _, masks, systems, y = inputs([])
    estimates,deltas = [],[]
    for seed in SEEDS:
        if stage=='duration':
            err, eff = matched(seed,ids,ratio,y,coefficients)
            summarize(dict(seed=seed),err,eff,masks,systems,estimates,deltas)
        else:
            for n in ([24110] if stage=='swaps3' else [24110,80366]):
                err, eff = path_effects(seed,n,y)
                summarize(dict(seed=seed, n_train=n),err,eff,masks,systems,estimates,deltas)
    write(HERE/(stage+'-estimates.csv'),estimates)
    write(HERE/(stage+'-effects.csv'),deltas)
    print('PASS',stage,len(estimates),len(deltas))


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('stage', choices=['swaps3','swaps10','duration'])
    main(cli.parse_args().stage)
