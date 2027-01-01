"""Score the locked predictions, produce tabular estimates and paired system intervals."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from seal import HERE, BASE, N, digest, verify

CONTRASTS = [('cpu-803','cpu-8036')] + [
    (f'cuda-{seed}-8036', f'cuda-{seed}-{n}') for seed in [42,123] for n in [24110,80366]]
VARIANTS = ['raw','H01','H05','H10','other05']


def reference(ids):
    with open('results/h-labels.csv', newline='') as f:
        data = {int(r['entry_id']): float(r['e_form']) for r in csv.DictReader(f)}
    assert len(data) == N
    with open('results/frozen/id.csv', newline='') as f:
        for r in csv.DictReader(f):
            data[int(r['entry_id'])] = float(r['source_energy'])
    assert len(data) == len(ids) == len(set(ids))
    assert digest(Path('results/h-labels.csv')) == json.loads(Path('results/scores.json').read_text())['label_sha256']
    return np.array([data[k] for k in ids])


def inputs(tags):
    with np.load(BASE/'inference.npz', allow_pickle=False) as archive:
        ids, ptr, z = (archive[key] for key in ['entry_id','ptr','z'])
    count = np.diff(ptr)
    ratio = np.add.reduceat((z == 1).astype(int), ptr[:-1]) / count
    assert (ratio[:N] > 0).all() and not ratio[N:].any()
    systems = ['-'.join(map(str, np.unique(z[a:b]))) for a,b in zip(ptr[:N], ptr[1:])]
    system = np.asarray(systems)
    with np.load(HERE/'exposure.npz', allow_pickle=False) as f:
        np.testing.assert_array_equal(f['entry_id'], ids[:N])
        counts = f['counts']
    h, other = counts[:, 2] > 0, counts[:, 3] > 0
    f = ratio[:N]
    panels = dict(all=np.ones(N, dtype=bool), other_rows=np.arange(N)>=256,
                  disjoint=~np.isin(system,system[:256]), probe=np.arange(N)<256,
                  exposed=h, unexposed=~h, h_only=h & ~other, nonh_only=~h & other,
                  both=h & other, neither=~h & ~other,
                  h_quarter_or_less=f<=.25, h_middle=(f>.25)&(f<=.5), h_above_half=f>.5)
    assert panels['disjoint'].sum() == 11879 and len(set(system[panels['disjoint']])) == 5564
    forecasts = {}
    for tag in tags:
        with np.load(HERE/'forecasts'/(tag+'.npz'), allow_pickle=False) as pack:
            np.testing.assert_array_equal(pack['entry_id'], ids)
            forecasts[tag] = pack['values'].astype(float).T
    return forecasts, panels, system, reference(ids)


def bootstrap(values, group, counts):
    """Whole-element-set resampling for a ratio of totals and a mean of means."""
    raw = np.column_stack(list(values.values()))
    sums = np.zeros((len(counts), raw.shape[1]))
    np.add.at(sums, group, raw)
    equal = sums / counts[:,None]
    rng = np.random.default_rng(682457)
    replicates = []
    for offset in range(0, 1999, 40):
        nr = min(1999-offset, 40)
        draws = rng.integers(0, len(counts), size=(nr, len(counts)))
        ix = draws + len(counts) * np.arange(nr)[:, None]
        weights = np.bincount(ix.ravel(), minlength=nr*len(counts)).reshape(nr, -1)
        replicates.append(np.stack([weights @ sums / (weights @ counts)[:,None],
                                    (weights @ equal)/len(counts)]))
    lo, hi = np.quantile(np.concatenate(replicates, axis=1), [.025,.975], axis=1)
    result = []
    for j, key in enumerate(values):
        result.append(dict(effect=key, crystal=raw[:, j].mean(), crystal_lo=lo[0,j], crystal_hi=hi[0,j],
                           system=equal[:,j].mean(), system_lo=lo[1,j], system_hi=hi[1,j]))
    return result


def changes(a, b, y):
    signals = dict(zip(VARIANTS, b))
    signals['small'] = a[0]
    signals['small_H05'] = a[2]
    # For no change of either radial channel return b exactly, except for roundoff
    # in the independently evaluated CUDA reductions.
    signals['restore'] = a[0] + (b[2]-a[2])
    offsets = {}
    for key in ['raw', 'restore']:
        offsets[key] = (signals[key][:256]-a[0, :256]).mean()
        signals[key+'_center'] = signals[key] - offsets[key]
    error = {k: v-y for k,v in signals.items()}
    effects = {}
    for j, key in enumerate(VARIANTS):
        drift = b[j]-a[j]
        loss = abs(b[j]-y)-abs(a[j]-y)
        effects[key+'_bias_change'] = drift
        effects[key+'_mae_change'] = loss
        if j > 0:
            effects[key+'_bias_removed'] = effects['raw_bias_change'] - drift
            effects[key+'_mae_removed'] = effects['raw_mae_change'] - loss
    np.testing.assert_allclose(signals['raw']-signals['restore'], effects['H05_bias_removed'], atol=1.e-13)
    for key in ['H05', 'restore', 'raw_center', 'restore_center']:
        effects[key+'_gain'] = abs(error['raw'])-abs(error[key])
        effects[key+'_vs_small'] = abs(error[key])-abs(error['small'])
    return offsets, error, effects


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--through', type=int, choices=(5,6,7,8), default=8)
    args = cli.parse_args()
    tags = verify(HERE/f'lock{args.through}.json')
    forecasts, panels, system, y = inputs(tags)
    folder = HERE/f'evaluation{args.through}'
    folder.mkdir(exist_ok=True)
    table, effects, id_table, calibration = [], [], [], []
    for tag, p in forecasts.items():
        no_h = p[:, N:]
        delta = abs(no_h - no_h[:1]).max()
        assert delta < 3e-5
        loss = no_h[0] - y[N:]
        id_table.append(dict(model=tag, n=len(loss), mae=abs(loss).mean(), bias=loss.mean(), noop_max=delta))
    for early, late in CONTRASTS:
        if late not in forecasts:
            continue
        common = dict(early=early, late=late)
        offsets, errors, changeset = changes(forecasts[early][:,:N], forecasts[late][:,:N], y[:N])
        calibration.append(dict(**common, **offsets))
        for group, subset in panels.items():
            keys, inverse, counts = np.unique(system[subset], return_inverse=True, return_counts=True)
            assert len(counts)
            meta = dict(**common, panel=group, n=int(subset.sum()), systems=len(keys))
            for name, e in errors.items():
                values = e[subset]
                stats = np.bincount(inverse, weights=values)/counts
                mae = np.bincount(inverse, weights=abs(values))/counts
                table.append(dict(**meta, method=name, bias=values.mean(), mae=abs(values).mean(),
                                  sd=values.std(), positive=(values>0).mean(), system_bias=stats.mean(),
                                  system_mae=mae.mean()))
            if group in ('all','other_rows','disjoint'):
                changes_here = {name: v[subset] for name,v in changeset.items()}
                intervals = bootstrap(changes_here, inverse, counts)
                effects.extend([dict(**meta, **rec) for rec in intervals])
                print(early, late, group, 'offsets', offsets, flush=True)
                for item in intervals:
                    if item['effect'] in ['raw_mae_change','raw_bias_change','H05_mae_removed',
                                          'H05_bias_removed','restore_gain','raw_center_gain','restore_center_gain']:
                        print(item['effect'], *(round(float(item[k]), 6) for k in
                            ('crystal','crystal_lo','crystal_hi','system')), flush=True)
    for name, rows in [('estimates', table), ('contrasts', effects), ('id', id_table), ('offsets', calibration)]:
        write(folder/(name+'.csv'), rows)
    print('PASS', len(table), len(effects), len(id_table), len(calibration))


if __name__ == '__main__':
    main()
