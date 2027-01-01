#!/usr/bin/env python3
"""Sensitivity bounds for relative detection weights in the HEL1OS P1 sample.

The code downloads/extracts the version-pinned paper via baseline/analyze.py; no
machine-specific paths, issue body, or raw third-party files are required.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import random
import statistics
import sys

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('baseline_analysis', ROOT / 'baseline' / 'analyze.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)


def extreme_mean(values, gamma, high):
    """Sharp extremum of sum(w*y)/sum(w), with every 1 <= w <= gamma."""
    if not values or gamma < 1:
        raise ValueError('need non-empty values and gamma >= 1')
    values = sorted(values, reverse=high)
    total = sum(values)
    running = 0.0
    candidates = []
    for n in range(len(values) + 1):
        if n:
            running += values[n - 1]
        candidates.append((total + (gamma - 1) * running) / (len(values) + (gamma - 1) * n))
    return (max if high else min)(candidates)


def interval(low, high, gamma):
    # Contrast is high-GOES-class minus low-GOES-class mean log depth.
    return (extreme_mean(high, gamma, False) - extreme_mean(low, gamma, True),
            extreme_mean(high, gamma, True) - extreme_mean(low, gamma, False))


def quantile(values, fraction):
    a = sorted(values)
    index = fraction * (len(a) - 1)
    lower = int(index)
    upper = min(lower + 1, len(a) - 1)
    return a[lower] * (upper - index) + a[upper] * (index - lower) if upper != lower else a[lower]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--pdf', type=Path)
    source.add_argument('--download', action='store_true')
    parser.add_argument('--replicates', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=14242)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.replicates < 100:
        parser.error('--replicates must be at least 100')
    events, rows = baseline.read_table(baseline.pdf_bytes(args))
    rows = [r for r in rows if r['band_kev'] == '8-11' and r['component'] == 'P1']
    low = [math.log(r['modulation_depth_percent']) for r in rows if r['goes_m_subclass'] < 5]
    high = [math.log(r['modulation_depth_percent']) for r in rows if r['goes_m_subclass'] >= 5]
    if len(rows) != 16 or len(low) + len(high) != 16:
        raise ValueError('unexpected P1 sample')
    gammas = (1., 1.25, 1.5, 2., 3., 5.)
    rng = random.Random(args.seed)
    samples = {g: [[], []] for g in gammas}
    # Resample flares independently within the chosen groups, not P1/P2 components.
    for _ in range(args.replicates):
        l = [rng.choice(low) for _ in low]
        h = [rng.choice(high) for _ in high]
        for gamma in gammas:
            lo, hi = interval(l, h, gamma)
            samples[gamma][0].append(lo)
            samples[gamma][1].append(hi)
    bounds = {}
    for gamma in gammas:
        lo, hi = interval(low, high, gamma)
        lboot, hboot = samples[gamma]
        bounds[str(gamma)] = {
            'log_contrast_interval': [lo, hi],
            'geometric_depth_ratio_interval': [math.exp(lo), math.exp(hi)],
            'percentile_95_for_lower_log_endpoint': [quantile(lboot, .025), quantile(lboot, .975)],
            'percentile_95_for_upper_log_endpoint': [quantile(hboot, .025), quantile(hboot, .975)]}
    left, right = 1.0, 1000.0
    if interval(low, high, right)[1] < 0:
        threshold = None
    else:
        for _ in range(80):
            mid = (left + right) / 2
            if interval(low, high, mid)[1] >= 0:
                right = mid
            else:
                left = mid
        threshold = right
    out = {'source': baseline.URL, 'source_sha256': baseline.PDF_SHA256,
           'selection': '8-11 keV, P1, one published measurement per flare; detected sample only',
           'goes_m_class_groups': {'low_M_less_than_5': len(low), 'high_M_at_least_5': len(high)},
           'low_geometric_mean_percent': math.exp(statistics.mean(low)),
           'high_geometric_mean_percent': math.exp(statistics.mean(high)),
           'sensitivity_bound_definition': 'within each observed class group, inverse detection weights range from 1 to Gamma',
           'smallest_gamma_allowing_nonnegative_contrast': threshold,
           'bootstrap_seed': args.seed, 'bootstrap_replicates': args.replicates,
           'bounds': bounds,
           'limitations': 'Exploratory post-hoc split, finite selected sample, unknown phase, unknown HEL1OS detection probabilities. Bootstrap endpoints are descriptive; no full-population identification without positivity and a justified selection-ratio bound.'}
    text = json.dumps(out, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
