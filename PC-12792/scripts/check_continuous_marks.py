"""Independently integrate the safe volumes and sample full space-time rectangles."""
import argparse
import json
from math import exp
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial
from scipy.integrate import quad
from scipy.special import gammainc, gammaincinv
from scipy.stats import beta


def volume_check(row):
    # If n points survive, their ordered rescaled coordinates obey x_j > c_j.
    # V_n(m) = integral from c_n to m of V_{n-1}(s) ds.
    low, high, threshold = row['min_mean'], row['max_mean'], row['score']
    volume = Polynomial([1.])
    initial = 1.
    additional = 0.
    for n in range(100):
        edge = float(gammaincinv(n, threshold)) if n else 0.
        if edge >= high:
            break
        if n:
            primitive = volume.integ()
            volume = primitive - primitive(edge)
        if edge < low:
            initial -= exp(-low) * volume(low)
        additional += quad(lambda m: exp(-m) * volume(m) * (1 - n/m),
                           max(edge, low), high, epsabs=1e-13)[0]
    else:
        raise ValueError('unclosed rank sum')
    assert abs(initial - row['initial']) < 5e-12
    assert abs(additional - row['expected_entries']) < 5e-12


def simulate(row, rng, count):
    # Direct sampling in the enclosing rectangle, grouped by point count.
    # Earlier partial prefixes inside the shortest window cannot beat that
    # complete window, since an additional point only lowers its score.
    low, high = row['min_mean'], row['max_mean']
    numbers = rng.poisson(high, count)
    best = np.full(count, np.inf)
    for n in range(1, int(numbers.max()) + 1):
        indices = np.flatnonzero(numbers == n)
        arrival = np.sort(rng.uniform(0, high, size=(len(indices), n)), axis=1)
        marks = rng.random(arrival.shape)
        minima = np.ones(len(indices))
        for i in range(1, n + 1):
            ranks = np.arange(1, i + 1)
            values = np.sort(marks[:, :i], axis=1) * np.maximum(low, arrival[:, i-1:i])
            minima = np.minimum(minima, gammainc(ranks, values).min(axis=1))
        best[indices] = minima
    return best


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    cases = json.loads(args.input.read_text())
    assert len(cases) == 12
    for case in cases.values():
        for row in case['detectors']:
            volume_check(row)
    print('PASS all 24 detector bounds via independent ordered-volume recursion')
    seed, replicates = 127920316, 1000000
    generator = np.random.default_rng(seed)
    result = dict(seed=seed, replicates=replicates, scenarios={})
    for name in ('6-10 no_signal', '6-10 joint', '6-10 outer_baksan', '6-10 unknown_background'):
        rows = cases[name]['detectors']
        samples = [simulate(r, generator, replicates) for r in rows]
        estimates = [float(np.mean(s <= r['score'])) for s, r in zip(samples, rows)]
        for value, row in zip(estimates, rows):
            assert row['initial'] - .004 <= value <= row['upper'] + .004
        cutoff = rows[0]['score'] * rows[1]['score']
        hits = int(np.sum(samples[0] * samples[1] <= cutoff))
        interval = [float(beta.ppf(.025, hits, replicates-hits+1)),
                    float(beta.ppf(.975, hits+1, replicates-hits))]
        result['scenarios'][name] = dict(single_crossing=estimates, product_cutoff=cutoff,
                                          hits=hits, raw_product_mc=hits/replicates,
                                          binomial_95=interval)
        print(name, result['scenarios'][name])
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    assert __debug__
    main()
