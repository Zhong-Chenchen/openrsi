"""Equal-weight disorder summaries and checks independent of the primary pooling code."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, t as student_t

from assess import write_csv
from mc import DIAM, ROOT, periodic


SEEDS = tuple(range(135320, 135335))
LAGS = {0: 16, 1: 64}
BOOT_SEED = 135350


def read_rows(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def summary(x, resamples):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError('Need one finite measurement per independent layout')
    n = len(x)
    se = x.std(ddof=1)/np.sqrt(n)
    halfwidth = student_t.ppf(.975, n-1)*se
    lo, hi = np.quantile(x[resamples].mean(axis=1), [.025, .975])
    positive, negative = int((x > 0).sum()), int((x < 0).sum())
    sign_p = binomtest(positive, positive+negative).pvalue if positive+negative else 1.
    jack = (x.sum()-x)/(n-1)
    return dict(n=n, mean=x.mean(), se=se, t_low=x.mean()-halfwidth, t_high=x.mean()+halfwidth,
                boot_low=lo, boot_high=hi, median=np.median(x), minimum=x.min(), maximum=x.max(),
                positive=positive, negative=negative, sign_p=sign_p,
                loo_low=jack.min(), loo_high=jack.max())


def grouped(rows, keys, fields, expected=SEEDS):
    """Identical seed order and bootstrap indices for each group or paired contrast."""
    indices = np.random.default_rng(BOOT_SEED).integers(len(expected), size=(20000, len(expected)))
    grouped_rows = {}
    for row in rows:
        group = tuple(row[k] for k in keys)
        series = grouped_rows.setdefault(group, {}).setdefault(row['start'], {})
        seed = int(row['seed'])
        if seed in series:
            raise ValueError(('Duplicate row', group, seed))
        series[seed] = row
    result = []
    for group, placements in grouped_rows.items():
        for name, series in placements.items():
            if tuple(sorted(series)) != expected:
                raise ValueError(('Incomplete seed set', group, name, sorted(series)))
        for key in fields:
            vectors = {name: np.array([float(series[seed][key]) for seed in expected])
                       for name, series in placements.items()}
            if 'offsite' in vectors and 'lattice' in vectors:
                vectors['paired'] = vectors['offsite'] - vectors['lattice']
            for name, vector in vectors.items():
                result.append(dict(zip(keys, group), start=name, metric=key,
                                   **summary(vector, indices)))
    return result


def check_segment(folder, lag, record, pins):
    """Use explicit minimum images and endpoint fluxes to remeasure the primary contrast."""
    raw = np.load(folder/'positions.npy', mmap_mode='r')
    if sha256(memoryview(raw).cast('B')).hexdigest() != record['frame_data_sha256']:
        raise ValueError('Trajectory digest mismatch')
    step = 36//record['stride']
    xy = raw[step-1::step, pins:]
    box = np.sqrt(raw.shape[1])
    r2 = np.full(xy.shape[:2], np.inf)
    for p in raw[0, :pins]:
        d = periodic(xy-p, box)
        np.minimum(r2, d[:, :, 0]**2 + d[:, :, 1]**2, out=r2)
    delta = xy[lag:]-xy[:-lag]
    z = (delta[:, :, 0]**2+delta[:, :, 1]**2)*4/DIAM**2
    mid = len(xy)//2
    first, second = slice(None, mid-lag), slice(mid, None)
    measures = {}
    for region, inside in [('near', r2 < (8*DIAM)**2), ('far', r2 > (24*DIAM)**2)]:
        a, b = inside[:-lag], inside[lag:]
        initial = np.sum(z*a)/a.sum()
        final = np.sum(z*b)/b.sum()
        entering, leaving = b & ~a, a & ~b
        flux = ((z[entering]-initial).sum() - (z[leaving]-initial).sum())/b.sum()
        if abs(flux-(final-initial)) > 1e-11:
            raise ArithmeticError('Endpoint flux identity')
        measures[region] = initial
        measures[region+'_entrants'] = int(entering.sum())
        measures[region+'_leavers'] = int(leaving.sum())
        measures[region+'_flux'] = flux
        measures[region+'_first'] = z[first][a[first]].mean()
        measures[region+'_second'] = z[second][a[second]].mean()
        measures[region+'_count'] = int(a.sum())
    for suffix in ('', '_first', '_second', '_flux'):
        measures['excess'+suffix] = measures['near'+suffix]-measures['far'+suffix]
    measures['time_change'] = measures['excess_second'] - measures['excess_first']
    return measures


def collect(root, results, start, seed):
    name = f'{start}-{seed}'
    run = root/name
    spec = json.loads((run/'spec.json').read_text())
    expected = (seed, start, 35, 40, 7, 12000, 9216, 4)
    if tuple(spec[k] for k in ('seed', 'start', 'nx', 'ny', 'pins', 'equil',
                                'sweeps', 'stride')) != expected:
        raise ValueError('Unexpected series spec')
    rows = read_rows(results/name/'mobility.csv')
    strata = read_rows(results/name/'structure.csv')
    offsets = np.load(run/'offsets.npy')
    primary, curve = [], []
    for stage, lag in LAGS.items():
        folder = run/f'T{stage}'
        record = json.loads((folder/'complete.json').read_text())
        matching_structure = [row for row in strata if int(row['stage']) == stage]
        if len(matching_structure) != 1:
            raise ValueError(('Expected one structure row', start, seed, stage))
        structural = matching_structure[0]
        info = dict(start=start, seed=seed, stage=stage, gamma=record['gamma'])
        regional = [r for r in rows if int(r['stage']) == stage and r['bins'] == 'PRL']
        for row in regional:
            if row['label'] == 'origin':
                curve.append(dict(info, tau=int(row['tau']), near=float(row['near']),
                                  far=float(row['far']), ratio=float(row['ratio']),
                                  excess=float(row['excess'])))
        chosen = {r['label']: r for r in regional if int(r['tau']) == lag}
        m = check_segment(folder, lag, record, spec['pins'])
        for col in ['near', 'far', 'excess']:
            np.testing.assert_allclose(m[col], float(chosen['origin'][col]), atol=1e-8, rtol=0)
        for band in ('near', 'far'):
            assert m[band+'_count'] == int(chosen['origin']['n'+band])
        np.testing.assert_allclose(m['excess']+m['excess_flux'], float(chosen['end']['excess']),
                                   atol=1e-8, rtol=0)
        fields = ('acceptance', 'global_psi6', 'psi6_I', 'psi6_II', 'single', 'isolated',
                  'bound', 'non6', 'other')
        structure = {key: float(structural[key]) for key in fields}
        structure['psi6_drift'] = (float(structural['global_psi6_second_half']) -
                                   float(structural['global_psi6_first_half']))
        structure['psi6_diff'] = structure['psi6_I']-structure['psi6_II']
        primary.append(dict(info, tau=lag, **m, ratio=m['near']/m['far'], **structure,
                            fixed=float(chosen['fixed']['excess']),
                            fixed_minus_origin=float(chosen['fixed']['excess'])-m['excess'],
                            assignment_rms=np.sqrt((offsets**2).sum(axis=1).mean()),
                            energy_residual=record['energy_residual'],
                            frame_sha256=record['frame_data_sha256']))
    return primary, curve


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=Path, default=ROOT/'.private/runs/series')
    parser.add_argument('--results', type=Path, default=ROOT/'results/series')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--start', choices=('offsite', 'lattice'), nargs='+',
                        default=['offsite', 'lattice'])
    args = parser.parse_args()
    primary, curves = [], []
    for start in args.start:
        for seed in SEEDS:
            pair, sweep = collect(args.runs, args.results, start, seed)
            primary.extend(pair)
            curves.extend(sweep)
    fields = ['near', 'far', 'excess', 'ratio', 'excess_first', 'excess_second', 'time_change',
              'excess_flux', 'fixed', 'fixed_minus_origin', 'global_psi6', 'psi6_drift',
              'psi6_I', 'psi6_II', 'psi6_diff', 'non6', 'isolated', 'bound', 'other']
    groups = ('stage', 'gamma', 'tau')
    overview = grouped(primary, groups, fields)
    args.out.mkdir(exist_ok=True, parents=True)
    write_csv(args.out/'primary.csv', primary)
    write_csv(args.out/'primary_summary.csv', overview)
    write_csv(args.out/'curve_summary.csv', grouped(curves, groups, ['near', 'far', 'excess', 'ratio']))
    for row in overview:
        if row['metric'] in ('excess', 'ratio', 'isolated', 'bound', 'psi6_diff'):
            print(row['start'], row['gamma'], row['metric'],
                  'mean %.6g, t95 [%.6g, %.6g], %d positive' %
                  (row['mean'], row['t_low'], row['t_high'], row['positive']))
