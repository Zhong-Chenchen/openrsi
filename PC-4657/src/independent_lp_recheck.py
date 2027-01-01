#!/usr/bin/env python3
"""Rebuild every final LP without importing the preparation/audit implementation.

The 9-image inequality matrix is independently assembled from the unrounded
coordinates and obstacles in terminal_records.npz.  Both the original
(unmodified right hand side) and per-constraint clipped problems are solved
with HiGHS dual simplex.  The executable also computes state-key-frequency
sensitivity tables; rounded keys are a measurement bin, not exact basins.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import linprog


def assemble(position, radius, obstacles, length, paired):
    """Independently build the two-tracer tangent inequalities for 9 images."""
    image_offsets = np.array([(u, v) for u in (-length, 0., length)
                              for v in (-length, 0., length)])
    mats, gaps = [], []
    for a in range(2):
        v = position[a] - obstacles[:, None, :] - image_offsets[None, :, :]
        distance = np.linalg.norm(v, axis=-1)
        if np.any(distance < 1e-12):
            raise ValueError('obstacle coincides with a tracer; normal undefined')
        normal = v / distance[:, :, None]
        bb = (distance - radius).reshape(-1)
        aa = np.zeros((len(bb), 5))
        aa[:, 2*a:2*a+2] = -normal.reshape(-1, 2)
        aa[:, 4] = 1.0
        mats.append(aa)
        gaps.append(bb)
    if paired:
        v = position[1] - position[0] - image_offsets
        distance = np.linalg.norm(v, axis=-1)
        if np.any(distance < 1e-12):
            raise ValueError('tracers coincide; pair normal undefined')
        normal = v / distance[:, None]
        aa = np.zeros((len(distance), 5))
        aa[:, 2:4] = -normal
        aa[:, :2] = normal
        aa[:, 4] = 2.0
        mats.append(aa)
        gaps.append(distance - 2*radius)
    return np.concatenate(mats), np.concatenate(gaps)


def solve(a, b, trust):
    result = linprog([0., 0., 0., 0., -1.], A_ub=a, b_ub=b,
                     bounds=[(-trust, trust)]*4 + [(0., None)],
                     method='highs-ds',
                     options={'primal_feasibility_tolerance': 1e-9,
                              'dual_feasibility_tolerance': 1e-9})
    if result.success:
        return int(result.status), float(result.x[4]), float(np.max(a @ result.x - b))
    return int(result.status), None, None


def key_frequency_metrics(rows):
    """Empirical four-decimal terminal-key frequencies, not basin volumes."""
    if not rows:
        return {'starts': 0, 'unique_keys': 0, 'singletons': 0,
                'key_var_state': None, 'key_var_frequency_weighted': None}
    counts = np.asarray(list(Counter(r['state'] for r in rows).values()), dtype=float)
    probability = counts / counts.sum()
    logs = np.log(probability)
    mean = np.average(logs, weights=probability)
    return {'starts': len(rows), 'unique_keys': len(counts),
            'singletons': int(np.sum(counts == 1)),
            'key_var_state': float(np.var(logs)),
            'key_var_frequency_weighted': float(np.average((logs-mean)**2, weights=probability))}


def main(args):
    started = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = np.load(args.terminals, allow_pickle=True)
    rows = list(csv.DictReader(open(args.runs, newline='')))
    if len(data['radius']) != len(rows):
        raise ValueError('terminal NPZ and runs CSV differ in length')
    length = float(data['L'][0])
    tol = float(args.increment_tol)
    group_counts = defaultdict(Counter)
    group_extrema = defaultdict(lambda: {'max_raw_increment': None,
                                         'max_clipped_increment': None,
                                         'max_raw_residual': None,
                                         'max_clipped_residual': None,
                                         'min_gap': float('inf')})
    observations = []
    for i, row in enumerate(rows):
        n = int(data['n'][i])
        if n != 2:
            raise ValueError('this independent implementation handles n=2 only')
        sample, start, mode = int(data['sample'][i]), int(data['start'][i]), str(data['mode'][i])
        if (int(row['sample']), int(row['start']), row['mode']) != (sample, start, mode):
            raise ValueError('row mismatch at index %d' % i)
        if float(row['radius']) != float(data['radius'][i]):
            raise ValueError('radius mismatch at index %d' % i)
        a, b = assemble(data['positions'][i, :n], float(data['radius'][i]),
                        data['obstacles'][sample], length, mode == 'coupled')
        raw_status, raw_inc, raw_resid = solve(a, b, args.trust)
        clip_status, clip_inc, clip_resid = solve(a, np.maximum(b, 0.), args.trust)
        gap = float(np.min(b))
        key = (sample, mode)
        counter, ext = group_counts[key], group_extrema[key]
        counter['starts'] += 1
        counter['raw_status_%d' % raw_status] += 1
        counter['clipped_status_%d' % clip_status] += 1
        counter['raw_pass'] += int(raw_status == 0 and raw_inc <= tol)
        counter['clipped_pass'] += int(clip_status == 0 and clip_inc <= tol)
        counter['negative_min_gap'] += int(gap < 0)
        for exponent in (12, 10, 9, 8):
            counter['gap_below_minus_1e-%d' % exponent] += int(gap < -10.**(-exponent))
        counter['nullity_%s' % row['nullity']] += 1
        counter['retries'] += int(row['retry_count'])
        counter['runs_with_retries'] += int(int(row['retry_count']) > 0)
        ext['min_gap'] = min(ext['min_gap'], gap)
        for name, value in [('max_raw_increment', raw_inc),
                            ('max_clipped_increment', clip_inc),
                            ('max_raw_residual', raw_resid),
                            ('max_clipped_residual', clip_resid)]:
            if value is not None:
                ext[name] = value if ext[name] is None else max(value, ext[name])
        observations.append({'index': i, 'sample': sample, 'mode': mode, 'start': start,
                             'radius': float(data['radius'][i]), 'min_gap': gap,
                             'raw_status': raw_status, 'raw_increment': raw_inc,
                             'raw_primal_residual': raw_resid,
                             'clipped_status': clip_status, 'clipped_increment': clip_inc,
                             'clipped_primal_residual': clip_resid,
                             'raw_pass': int(raw_status == 0 and raw_inc <= tol),
                             'clipped_pass': int(clip_status == 0 and clip_inc <= tol),
                             'retry_count': int(row['retry_count']),
                             'rank': int(row['rank']), 'nullity': int(row['nullity']),
                             'state': row['state']})
        if (i+1) % 3000 == 0:
            print('independently rechecked %d/%d in %.1f s' %
                  (i+1, len(rows), time.monotonic()-clock), flush=True)
    with (out/'records.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(observations[0]))
        writer.writeheader()
        writer.writerows(observations)
    pair = defaultdict(dict)
    for row in observations:
        pair[(row['sample'], row['start'])][row['mode']] = row
    sensitivity = []
    r_mode = math.sqrt(1./math.pi)
    for sample in sorted({r['sample'] for r in observations}):
        for mode in ('coupled', 'no_pair'):
            whole = [r for r in observations if r['sample'] == sample and r['mode'] == mode]
            for epsilon in (.04, .08, .12):
                band = [r for r in whole if abs(r['radius']-r_mode) <= epsilon]
                selected = {
                    'all': band,
                    'raw_lp_pass': [r for r in band if r['raw_pass']],
                    'paired_raw_lp_pass': [r for r in band if all(
                        p['raw_pass'] for p in pair[(sample, r['start'])].values())
                        and len(pair[(sample, r['start'])]) == 2],
                    'paired_no_retries': [r for r in band if all(
                        p['retry_count'] == 0 for p in pair[(sample, r['start'])].values())
                        and len(pair[(sample, r['start'])]) == 2],
                    'observed_full_rank': [r for r in band if r['nullity'] == 0],
                }
                for label, subset in selected.items():
                    sensitivity.append({'sample': sample, 'mode': mode, 'epsilon': epsilon,
                                        'selection': label, **key_frequency_metrics(subset)})
    with (out/'key_frequency_sensitivity.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(sensitivity[0]))
        writer.writeheader()
        writer.writerows(sensitivity)
    groups = []
    for sample, mode in sorted(group_counts):
        groups.append({'sample': sample, 'mode': mode, **dict(group_counts[(sample, mode)]),
                       **group_extrema[(sample, mode)]})
    result = {'started_utc': started, 'completed_utc': datetime.now(timezone.utc).isoformat(),
              'elapsed_seconds': time.monotonic()-clock, 'records': len(observations),
              'terminals': args.terminals, 'runs': args.runs, 'trust': args.trust,
              'increment_tol': tol, 'solver': 'SciPy linprog highs-ds',
              'primal_dual_tolerance': 1e-9, 'numpy': np.__version__, 'scipy': scipy.__version__,
              'scope': ('Independent matrix assembly; floating-point HiGHS solver shared with preparation. '
                        'Raw and clipped tangent LPs are trust-bounded; neither proves physical jamming.'),
              'group_results': groups}
    with (out/'summary.json').open('w') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    print(json.dumps(result, indent=2, allow_nan=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--terminals', required=True)
    parser.add_argument('--runs', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--trust', type=float, default=.35)
    parser.add_argument('--increment-tol', type=float, default=5e-8)
    main(parser.parse_args())
