#!/usr/bin/env python3
"""Independent extraction, oxygen reselection and correction-boundary audit."""
from pathlib import Path
import re
import numpy as np

source = Path(__file__).with_name('f5.eps').read_text()
# Independent scan of all filled polygons, selecting by color and marker geometry.
color = None
vertices = []
groups = {'red': [], 'blue': []}
for line in source.splitlines():
    if line.strip() == '255 0 0 C':
        color = 'red'
    elif line.strip() == '0 0 255 C':
        color = 'blue'
    match = re.search(r'\s*(\d+) (\d+) L\s*', line)
    if match:
        vertices.append(tuple(map(int, match.groups())))
    if line.strip() == 'CF M':
        v = np.array(vertices[-4:] if color == 'red' else vertices[-28:], dtype=float)
        if color in groups and len(v) == (4 if color == 'red' else 28):
            width, height = np.ptp(v, axis=0)
            if 35 <= width <= 50 and 35 <= height <= 50:
                center = (v.min(axis=0) + v.max(axis=0)) / 2
                groups[color].append(center)
        vertices = []
R, A = (np.array(groups[c]) for c in ('red', 'blue'))
assert (len(R), len(A)) == (13, 18), (len(R), len(A))
for name, arr in [('RGB', R), ('AGB', A)]:
    arr[:, 0] = -1.95 + (arr[:, 0] - 328) * 1.2 / 1933
    arr[:, 1] = -2.25 + (arr[:, 1] - 306) * 1.2 / 1955
    print(name, 'count', len(arr), 'coordinate sum', np.round(arr.sum(axis=0), 8))

def fit(a, r):
    d = np.vstack([a, r])
    g = np.r_[np.ones(len(a)), np.zeros(len(r))]
    X = np.column_stack((np.ones(len(d)), d[:, 0] + 1.2, g))
    coeff, _, rank, _ = np.linalg.lstsq(X, d[:, 1], rcond=None)
    if rank != 3:
        raise ValueError('rank-deficient regression')
    return coeff[2], coeff[1]

def selected(arr, shift):
    copy = arr.copy()
    copy[:, 0] += shift
    return copy[copy[:, 0] > -1.4]

saved = Path(__file__).resolve().parents[1].joinpath('check_output.txt').read_text()
for name, arr in [('RGB', R), ('AGB', A)]:
    section = saved.split(name + ' filled detections (O/H, Na/H)\n', 1)[1].split('\n\n', 1)[0]
    previous = np.array([[float(x) for x in row.split()[1:]] for row in section.splitlines()])
    assert np.allclose(arr, previous, atol=5.1e-6), name
print('Independent marker scan agrees with original printed coordinates to 0.000006 dex.')

print('\nGroup-constant O corrections; each group reselected on corrected O > -1.4')
print('dO_A dO_R n_A n_R coefficient slope dNa_to_zero; dNa=0.10 coefficient')
for da, dr in [(-.05, 0), (0, 0), (.05, 0), (.1, 0), (0, -.05), (0, .05), (.05, -.05), (-.05, .05)]:
    a, r = selected(A, da), selected(R, dr)
    b, slope = fit(a, r)
    print(f'{da:+.2f} {dr:+.2f} {len(a):2d} {len(r):2d} {b:+.6f} {slope:+.6f} {-b:+.6f} {b+.10:+.6f}')

# The observed temperature-scale contrast is -105 - (+1) = -106 K.
# Parameterize a hypothetical linear differential response, retaining reselection.
# The table is a sensitivity boundary, not a measurement of line formation.
print('\nExact piecewise boundaries for AGB oxygen shift d in (-0.12, 0.12), RGB shift 0')
limits = sorted(set([-.12, .12] + [float(-1.4-x) for x in A[:, 0] if -.12 < -1.4-x < .12]))
print('open interval, n_A, cancelling dNa = intercept + slope*d')
for left, right in zip(limits[:-1], limits[1:]):
    mid = (left + right) / 2
    a, r = selected(A, mid), selected(R, 0)
    b, slope = fit(a, r)
    print(f'({left:+.7f}, {right:+.7f}) {len(a):2d} {-b-slope*mid:+.7f} {slope:+.7f}')
print('At a breakpoint strict > excludes the star exactly on the cut.')

print('\nFor observed -106 K spectroscopic-minus-photometric differential:')
print('hypothetical oxygen response per +100 K; dO_A; dNa/100K needed to cancel')
for response in [-.10, -.05, 0, .05, .10]:
    da = -1.06 * response
    a, r = selected(A, da), selected(R, 0)
    b, _ = fit(a, r)
    print(f'{response:+.3f} {da:+.5f} {-b/(-1.06):+.6f} (n={len(a)},{len(r)})')

print('\nReselection under independent per-star Gaussian O perturbations')
print('sigma is a sensitivity scenario, not a measured error distribution for this figure')
rng = np.random.default_rng(4017)
for sigma in [.02, .04, .07]:
    results = []
    changes = 0
    for _ in range(10000):
        ea, er = rng.normal(0, sigma, len(A)), rng.normal(0, sigma, len(R))
        changes += np.any((A[:, 0] + ea > -1.4) != (A[:, 0] > -1.4)) or np.any((R[:, 0] + er > -1.4) != (R[:, 0] > -1.4))
        a, r = selected(A, ea), selected(R, er)
        results.append(fit(a, r)[0])
    print(f'sigma={sigma:.2f}, changed membership={changes}/10000, coefficient quantiles 2.5,50,97.5%:', ' '.join(f'{x:+.6f}' for x in np.quantile(results, [.025,.5,.975])))
