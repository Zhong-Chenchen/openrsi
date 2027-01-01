"""Bind paired source-only fits, site readouts and label-free projection coefficients."""
import argparse
from datetime import datetime, timezone
import json
import numpy as np
from seal import HERE, N, BASE, digest, verify

SEEDS = [42,123]
CELLS = dict(A=(8036,12550), B=(8036,37650), C=(24110,12550),
             D=(24110,37650), E=(80366,12550), F=(80366,125550))


def geometry():
    with np.load(BASE/'inference.npz') as f:
        ids,z,ptr = (f[k] for k in ['entry_id','z','ptr'])
    fraction = np.add.reduceat((z==1).astype(int),ptr[:-1])/np.diff(ptr)
    assert np.all(fraction[:N]>0) and not fraction[N:].any()
    return ids,fraction


def natural(seed, n):
    with np.load(HERE/'forecasts'/f'cuda-{seed}-{n}.npz') as pack:
        return pack['values'][:,0].astype(float)


def cell(seed, key, ids):
    n, steps = CELLS[key]
    if key in 'ADF':
        return natural(seed,n)
    path = HERE/'control'/f'pred-{seed}-{n}.npz'
    fit = HERE/'control'/f'fit-{seed}-{n}.npz'
    meta = json.loads(fit.with_suffix('.json').read_text())
    assert meta['updates'] == steps and meta['config']['seed'] == seed and meta['config']['n'] == n
    with np.load(path) as p:
        np.testing.assert_array_equal(ids,p['ids'])
        assert p['weights'].item() == digest(fit) == meta['fit_sha256']
        values = p['values'].astype(float)
        assert np.isfinite(values).all() and values.shape == ids.shape
    return values


def prepare(stage):
    ids, fraction = geometry()
    suffix = 6 if stage=='swaps3' else 8
    verify(HERE/f'lock{suffix}.json')
    track = ['controls_lock.py','paths.py','path-plan.md',f'lock{suffix}.json']
    coeff = {}
    for seed in SEEDS:
        if stage.startswith('swaps'):
            for n in ([24110] if suffix==6 else [24110,80366]):
                rel = f'paths/swap-{seed}-{n}.npz'
                track.append(rel)
                with np.load(HERE/rel) as f:
                    np.testing.assert_array_equal(f['ids'],ids)
                    expected = [digest(HERE/'fits'/f'cuda-{seed}-{k}.npz') for k in (8036,n)]
                    assert f['weights'].tolist() == expected
                    x = f['values']
                    assert x.shape == (len(ids),4,2) and np.isfinite(x).all()
                    assert np.all(x[N:,:,0]==0)
                    np.testing.assert_allclose(x[N:,:2], x[N:,2:], atol=3.e-5, rtol=0)
                    for j,size in [(0,8036),(3,n)]:
                        np.testing.assert_allclose(x[:,j].sum(1),natural(seed,size),atol=3.e-5,rtol=0)
        else:
            track.extend(['short.py','duration_export.py','updates-plan.md'])
            a = cell(seed,'A',ids)
            design = np.column_stack([np.ones(256), fraction[:256]])
            for key in CELLS:
                if key in 'BCE':
                    n = CELLS[key][0]
                    track.extend(f'control/{kind}-{seed}-{n}.{suffix}' for kind,suffix in
                                 [('pred','npz'),('fit','npz'),('fit','json')])
                drift = cell(seed,key,ids)[:256]-a[:256]
                affine = np.linalg.lstsq(design, drift, rcond=None)[0]
                coeff[f'{seed}-{key}'] = [float(drift.mean()), *affine.tolist()]
    return dict(files={k:digest(HERE/k) for k in sorted(set(track))},coeff=coeff)


def locked(stage, create=False):
    record = prepare(stage)
    path = HERE/(stage+'-lock.json')
    if create and not path.exists():
        with path.open('x') as f:
            json.dump(dict(utc=datetime.now(timezone.utc).isoformat(), **record),f,indent=2)
            f.write('\n')
    old = json.loads(path.read_text())
    assert old['files'] == record['files'] and old['coeff'].keys() == record['coeff'].keys()
    for k,c in old['coeff'].items():
        np.testing.assert_allclose(c, record['coeff'][k], rtol=1.e-10,atol=1.e-12)
    print(path.name, old['utc'], digest(path), flush=True)
    return old['coeff']


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('stage', choices=['swaps3','swaps10','duration'])
    locked(cli.parse_args().stage, create=True)
