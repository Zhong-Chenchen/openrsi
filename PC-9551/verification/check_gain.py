"""Independent weak-form Ritz solutions on half a no-slip channel."""
import csv
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss


ROOT = Path(__file__).resolve().parents[1]


def basis_matrices(order):
    # Natural centre conditions, clamped outer wall. Half-interval measures
    # are doubled for the even transverse velocity and odd streamfunction.
    x, weights = leggauss(order + 6)
    y = Legendre([0.5, 0.5])
    bases = {}
    for part, factor in [('parallel', y*(1-y)**2), ('perpendicular', 1-y)]:
        polynomials = [factor * Legendre.basis(i) for i in range(order)]
        derivatives = [np.array([p.deriv(j)(x) * 2**j for p in polynomials])
                       for j in range(3)]
        rhs = np.array([2*p.deriv()(-1) if part == 'parallel' else p(-1)
                        for p in polynomials])
        bases[part] = (rhs, [(d * weights) @ d.T for d in derivatives])
    return bases


def ritz(bases, k, ell):
    q2 = k*k + ell*ell
    b, (mass, first, second) = bases['parallel']
    par = b @ np.linalg.solve(second + 2*q2*first + q2*q2*mass, b)
    b, (mass, first, _) = bases['perpendicular']
    perp = b @ np.linalg.solve(first + q2*mass, b)
    return (k*k*par + ell*ell*perp) / (2*q2)


def check_coefficients(data):
    errors = {}
    for order in [8, 14, 22]:
        bases = basis_matrices(order)
        discrepancies = []
        for row in data['modes'][:15]:
            n = row['n']
            k = n*np.pi/5
            candidates = [ritz(bases, k, m*np.pi/5) for m in range(4*n+1)]
            relative = abs(max(candidates) / row['gain'] - 1)
            discrepancies.append(relative)
            if order == 22:
                assert np.argmax(candidates) == row['m']
                assert 1/(4*np.hypot(k, (4*n+1)*np.pi/5)) < row['gain']
        errors[order] = max(discrepancies)
    assert errors[22] < 1e-9
    for row in data['modes']:
        assert row['k_gain'] <= data['asymptote']
    return errors


def check_ratios(data):
    with (ROOT / 'results/fig3_vector_lines.csv').open() as f:
        rows = list(csv.DictReader(f))
    checked = 0
    for window, table in data['diagnostics'].items():
        start, stop = map(int, window.split('-'))
        n = np.arange(start, stop+1)
        for wi, row in table.items():
            fits = []
            for panel in ['velocity', 'stress']:
                values = [float(r['value']) for r in rows if r['panel'] == panel
                          and r['wi'] == wi and start <= int(r['point']) + 1 <= stop]
                fits.append(np.log(values))
            log_ratio = fits[0] - fits[1] + 2*np.log(n)
            slope = np.polyfit(np.log(n), log_ratio, 1)[0]
            np.testing.assert_allclose(np.exp(log_ratio - log_ratio[0]), row['ratio_to_first'])
            assert abs(slope - row['slope']) < 2e-11
            assert abs(np.ptp(log_ratio)/2 - np.log(row['best_constant_factor'])) < 2e-11
            checked += 1
    return checked


if __name__ == '__main__':
    data = json.loads((ROOT / 'results/channel_gain.json').read_text())
    print('max relative gain errors by Ritz order:', check_coefficients(data))
    print('matched-window checks:', check_ratios(data))
    for row in data['modes'][3:12]:
        print('n=%d m=%d k*gain=%.9f' % (row['n'], row['m'], row['k_gain']))
    for wi, row in data['diagnostics']['4-12'].items():
        print(f"Wi={wi} slope={row['slope']:.7f} range_factor={row['spread']:.7f} "
              f"minimax_factor={row['best_constant_factor']:.7f}")
