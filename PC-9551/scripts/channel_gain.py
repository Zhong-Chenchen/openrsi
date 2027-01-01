"""Sharp no-slip stress gain and scale-dependent trace comparison, PC-9551."""
import csv
import json
import math
from pathlib import Path
from statistics import linear_regression


ROOT = Path(__file__).resolve().parents[1]
STEP = math.tau / 10
ASYMPTOTIC = 1 / (3 * math.sqrt(6))


def gain(k, ell):
    """Squared operator norm divided by the squared material prefactor."""
    q = math.hypot(k, ell)
    r = math.exp(-2 * q)
    longitudinal = ((1 - r)**2 - 4 * q*q*r) / (4*q*(1 - r*r - 4*q*r))
    transverse = math.tanh(q) / (2*q)
    return 0.5 * ((k/q)**2 * longitudinal + (ell/q)**2 * transverse)


def optimum(n):
    k = STEP * n
    best = gain(k, 0)
    maximizer = 0
    m = 1
    while 1 / (4 * math.hypot(k, m * STEP)) >= best:
        value = gain(k, m * STEP)
        if value > best:
            best = value
            maximizer = m
        m += 1
    return dict(n=n, k=k, m=maximizer, gain=best, k_gain=k*best,
                fraction_of_asymptote=k*best/ASYMPTOTIC, first_excluded_m=m)


def read_curves():
    curves = {}
    with (ROOT / 'results/fig3_vector_lines.csv').open() as handle:
        for row in csv.DictReader(handle):
            k = float(row['k'])
            n = round(k / STEP)
            if not 3 <= n <= 15:
                continue
            assert abs(k / STEP - n) < 0.01
            curve = curves.setdefault(int(row['wi']), {}).setdefault(row['panel'], {})
            assert n not in curve
            curve[n] = float(row['value'])
    assert len(curves) == 7
    return curves


def summarize(curve, first, last):
    # Normalization-independent diagnostics for vertically shifted curves.
    modes = list(range(first, last + 1))
    ratio = [(STEP*n)**2 * curve['velocity'][n] / curve['stress'][n] for n in modes]
    relative = [v / ratio[0] for v in ratio]
    spread = max(ratio)/min(ratio)
    return dict(modes=modes, ratio_to_first=relative, spread=spread,
                best_constant_factor=math.sqrt(spread),
                slope=linear_regression([math.log(n) for n in modes],
                                        [math.log(v) for v in ratio]).slope)


if __name__ == '__main__':
    curves = read_curves()
    windows = [(4, 12), (3, 12), (5, 12), (4, 10), (4, 15)]
    data = dict(asymptote=ASYMPTOTIC,
                modes=[optimum(n) for n in range(1, 128)],
                diagnostics={f'{a}-{b}': {wi: summarize(c, a, b) for wi, c in curves.items()}
                             for a, b in windows})
    print(json.dumps(data, indent=2, allow_nan=False))
