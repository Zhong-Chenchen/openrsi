"""Exploratory boundary and small-cluster sensitivity audit.

The independent review at research/verification/PC-12982/audit.py motivated this
separate implementation. It is descriptive and not part of the primary estimate.
"""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import match_data, select


def cr2_fit(y, n, area, states, *controls):
    columns = [np.ones(len(y)), np.log(n), np.log(area), *controls]
    X = np.column_stack(columns)
    left = np.linalg.pinv(X)
    assert np.linalg.matrix_rank(X) == X.shape[1]
    h = left[2]
    residual_maker = np.eye(len(y)) - X @ left
    residual = residual_maker @ y
    groups = np.unique(states)
    scores = np.array([h[states == group] @ residual[states == group] for group in groups])
    count, parameters = X.shape
    cr1_se = np.linalg.norm(scores) * np.sqrt(
        len(groups) / (len(groups) - 1) * (count - 1) / (count - parameters)
    )
    adjusted = []
    for group in groups:
        mask = states == group
        block = residual_maker[np.ix_(mask, mask)]
        eigenvalues, vectors = np.linalg.eigh(block)
        assert eigenvalues.min() > 0
        correction = vectors @ ((vectors.T @ h[mask]) / np.sqrt(eigenvalues))
        adjusted.append(residual_maker[:, mask] @ correction)
    q = np.stack(adjusted)
    meat = q @ q.T
    degrees = np.trace(meat) ** 2 / (meat ** 2).sum()
    cr2_se = np.linalg.norm(q @ y)
    half = t.ppf(.975, degrees) * cr2_se
    estimate = float(h @ y)
    return dict(estimate=estimate, cr1_se=cr1_se, cr2_se=cr2_se,
                cr2_df=degrees, cr2_lo=estimate-half, cr2_hi=estimate+half)


def show(label, d, population='n10', controls=(), keep=None):
    if keep is None:
        keep = np.ones(len(d['n10']), dtype=bool)
    outcome = np.log(d['degree'][keep])
    n = d[population][keep]
    area = d['area'][keep]
    state = d['state'][keep]
    result = cr2_fit(outcome, n, area, state, *[c[keep] for c in controls])
    print(label, 'n=',len(outcome), 'G=',len(np.unique(state)),
          'bA=%.9f CR1=%.9f CR2=%.9f df=%.4f CR2_95=[%.9f,%.9f]' %
          (result['estimate'], result['cr1_se'], result['cr2_se'], result['cr2_df'],
           result['cr2_lo'], result['cr2_hi']))
    return result


def main():
    data = select(match_data())
    log_admin = np.log(data['admin'])
    n = data['n10']
    area = data['area']
    density = data['density']
    coherent = (area <= data['admin']) & (np.abs(data['admin'] * density / n - 1) <= .01)
    primary = show('primary', data)
    admin99 = show('admin control, 99', data, controls=(log_admin,))
    admin97 = show('admin control, coherent 97', data, keep=coherent, controls=(log_admin,))
    pop13 = show('2013 population', data, population='n13')
    pop13_admin = show('2013 plus admin', data, population='n13', controls=(log_admin,))
    # The primary sensitivity remains negative after worst-case .01 rounding.
    rounded_lo, rounded_hi = -0.043910856, -0.038791059
    print('primary simultaneous rounding interval=[%.9f,%.9f]' % (rounded_lo, rounded_hi))
    # Sensitivity in the independent audit: a multiplicative sample-to-population
    # departure of 1.023 is an assumption stress test, not an observed correction.
    h = np.linalg.pinv(np.column_stack([np.ones(len(n)), np.log(n), np.log(area)]))[2]
    w = data['degree']
    cents = np.rint(w * 100).astype(np.int64)
    lo = ((2 * cents - 1) * data['users'] + 199) // 200
    hi = (2 * cents + 1) * data['users'] // 200
    lower = np.where(h > 0, lo / data['users'], hi / data['users'])
    multiplier = 1.023 ** np.sign(h)
    total = np.where(h > 0, np.floor(n * lower * multiplier),
                     np.ceil(n * lower * multiplier))
    stress = float(h @ np.log(total / n))
    print('assumed factor 1.023 stress slope=%.9f' % stress)
    print('sign decision table')
    for label, estimate in [('primary', primary['estimate']),
                            ('administrative 99', admin99['estimate']),
                            ('administrative coherent 97', admin97['estimate']),
                            ('population 2013', pop13['estimate']),
                            ('population 2013 plus administrative', pop13_admin['estimate']),
                            ('factor 1.023 stress', stress)]:
        print('  %-34s %+.9f %s' % (label, estimate, 'positive' if estimate > 0 else 'negative'))


if __name__ == '__main__':
    main()
