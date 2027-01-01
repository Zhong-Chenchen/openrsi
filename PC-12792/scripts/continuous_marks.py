"""Continuous late starts and all energy ranks under an upper marked Poisson rate.

See submission/continuous_marks.md for the point-process comparison and
upcrossing derivation. Each detector may choose its own start.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import gammainc, gammaincinv

import fallback as fb


def safe_counts(mu, threshold):
    """P(no energy rank crosses at this exposure, exactly i arrivals), by i."""
    alive = np.ones(1)
    previous = 0.
    rank = 1
    while previous < mu:
        edge = min(mu, float(gammaincinv(rank, threshold)))
        delta = edge - previous
        assert delta > 0
        masses = np.cumprod(np.r_[math.exp(-delta), delta / np.arange(1, rank)])
        alive = np.convolve(alive, masses)[:rank]
        previous = edge
        rank += 1
    return alive


def crossing_bound(low, high, threshold):
    initial = 1 - safe_counts(low, threshold).sum()
    def intensity(mu):
        safe = safe_counts(mu, threshold)
        return float(safe @ (1 - np.arange(len(safe)) / mu))
    changes = []
    n = 1
    while gammainc(n, high) > threshold:
        x = float(gammaincinv(n, threshold))
        if low < x < high:
            changes.append(x)
        n += 1
    extra, error = quad(intensity, low, high, points=changes, epsabs=1e-12, epsrel=1e-12)
    cap = -math.expm1(-high)
    return dict(min_mean=low, max_mean=high, initial=float(initial),
                expected_entries=extra, quadrature_error_estimate=error, cap=cap,
                upper=min(cap, float(initial) + extra))


def observed(case, model, detector, first, last):
    # The tabulated envelope for the longest window gives a per-second
    # upper integrated rate at each observed mark, and a total rate cap.
    info = case['groups']['any'][model]['detectors'][detector]
    duration = case['duration']
    rate = info['total_mean'] / duration
    event = fb.jl.RAW_EVENTS[fb.NAMES[detector]]
    pairs = [(13. - time, energy + .05) for time, energy in zip(event['times'], event['energies'])
             if first <= time <= 13.]
    mapping = dict(zip(case['marks'][detector], info['soft_counts'], strict=True))
    widths = {13. - last, *(w for w, _ in pairs if w >= 13. - last)}
    scores = []
    for width in sorted(widths):
        rates = sorted(mapping[y] / duration for w, y in pairs if w <= width)
        for rank, soft in enumerate(rates, 1):
            scores.append((float(gammainc(rank, width * soft)), width, rank))
    score, width, rank = min(scores)
    result = crossing_bound((13. - last) * rate, (13. - first) * rate, score)
    return dict(result, best_start=13. - width, rank=rank, score=score, rate=rate)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    scenarios = {}
    templates = fb.models()
    for first, last in [(6., 10.), (6., 9.), (5., 12.)]:
        case = fb.analyze(templates, 'envelope', start=first)
        for model in ('no_signal', 'joint', 'outer_baksan', 'unknown_background'):
            rows = [observed(case, model, d, first, last) for d in range(2)]
            upper = fb.capped_product([r['upper'] for r in rows], [r['cap'] for r in rows])
            key = f'{first:g}-{last:g} {model}'
            scenarios[key] = dict(starts=[first, last], detectors=rows, upper=upper)
            print(key, 'single-detector bounds', [round(r['upper'], 8) for r in rows],
                  'combined', upper)
    args.output.write_text(json.dumps(scenarios, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
