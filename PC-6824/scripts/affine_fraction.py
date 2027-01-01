"""Verify rational loss floors for all H-fraction slopes with or without intercept.

A linear program chooses dual coefficients for a relaxation. The certificate
is then re-evaluated with fractions, bounding every residual dual imbalance.
"""
from fractions import Fraction as Q
import json
from math import floor
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning

from drift_bounds import ZERO, EPS
from fraction_bounds import align, historical_inputs, cases


def majorant(lo, hi):
    # M(x) = slope*x + offset bounds |x| above on each rank interval, even
    # for a mixture of individuals with different signs on the same interval.
    if lo is None:
        assert hi is not None
        return -1, 2 * max(ZERO, hi)
    if hi is None:
        return 1, 2 * max(ZERO, -lo)
    if lo >= 0:
        return 1, ZERO
    if hi <= 0:
        return -1, ZERO
    return (hi + lo)/(hi-lo), -2*lo*hi/(hi-lo)


def rows(order, fractions, a_max):
    for lo, hi, z, p in align(*order, fractions):
        m, offset = majorant(lo, hi)
        # The average residual on a rank interval has |average| <= A+/p.
        left = -a_max/p if lo is None else lo
        right = a_max/p if hi is None else hi
        assert left <= right
        yield left, right, z, p, m, offset


def choose_dual(data, mae, intercept):
    # Variables are c, k, then vectors of rank means X, absolute errors T
    # after correction and absolute values U of the raw means.
    n = len(data)
    values = np.array(data, dtype=float).T
    lo, hi, z, p, m, offset = values
    ones = np.ones((n, 1))
    none = sparse.csr_matrix((n, n))
    empty = sparse.csr_matrix((n, 2))
    eye = sparse.eye(n, format='csr')
    blocks = [sparse.hstack([-ones, -z[:, None], eye, -eye, none]),
              sparse.hstack([ ones,  z[:, None], -eye, -eye, none]),
              sparse.hstack([empty, eye, none, -eye]),
              sparse.hstack([empty, -eye, none, -eye])]
    upper = np.r_[np.zeros(2 + 2*n), p]
    lower = np.r_[0., 0., -m*p, np.zeros(2*n)]
    constraints = sparse.vstack([*blocks, sparse.csr_matrix(upper), sparse.csr_matrix(lower)], format='csr')
    rhs = np.r_[np.zeros(4*n), float(mae+EPS), -float(mae-EPS) + p @ offset]
    cost = np.r_[np.zeros(2+n), p, np.zeros(n)]
    bounds = [(None, None) if intercept else (0, 0), (0, None)]
    bounds += list(zip(lo, hi)) + [(None, None)] * (2*n)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', message='Unrecognized options detected.*threads', category=OptimizeWarning)
        result = linprog(cost, A_ub=constraints, b_ub=rhs, bounds=bounds,
                         method='highs', options={'threads': 1})
    if not result.success:
        raise RuntimeError(result.message)
    multipliers = -result.ineqlin.marginals
    s = np.clip((multipliers[:n] - multipliers[n:2*n])/p, -1, 1)
    scale = 10**11
    coefficient = [round(scale*float(value)) for value in s]
    alpha, beta = [round(scale*max(0., float(x))) for x in multipliers[-2:]]
    return dict(scale=scale, s=coefficient, alpha=alpha, beta=beta), result


def verify(data, mae, intercept, dual):
    scale = dual['scale']
    alpha, beta = Q(dual['alpha'], scale), Q(dual['beta'], scale)
    assert scale > 0 and min(alpha, beta) >= 0
    avg = sum(p*z for _, _, z, p, _, _ in data)
    dev = sum(p*abs(z-avg) for _, _, z, p, _, _ in data)
    # It suffices to consider losses <= the uncorrected MAE. Then
    # E|c+kZ| <= 2A+, k E|Z-EZ| <= 4A+, |c| <= 2A+ + k EZ.
    limit = mae + EPS
    kmax = 4*limit/dev if intercept else 2*limit/abs(avg)
    cmax = 2*limit + kmax*abs(avg) if intercept else ZERO
    base = -alpha*limit + beta*(mae-EPS)
    slope, constant = ZERO, ZERO
    for row, numerator in zip(data, dual['s'], strict=True):
        lo, hi, z, p, m, offset = row
        s = Q(numerator, scale)
        assert abs(s) <= 1
        points = (lo, hi, min(hi, max(lo, ZERO)))
        base += p*min(s*x + alpha*abs(x) - beta*(m*x+offset) for x in points)
        slope += p*s*z
        constant += p*s
    penalty = kmax*max(slope, ZERO) + cmax*abs(constant)
    return min(mae-EPS, base-penalty), penalty


def fit_direction(order, fractions, mae, intercept):
    data = list(rows(order, fractions, mae+EPS))
    proof, lp = choose_dual(data, mae, intercept)
    bound, penalty = verify(data, mae, intercept, proof)
    assert -1e-8 < lp.fun - float(bound) < 1e-6
    return dict(floor=floor(bound*10**6)/1e6, exact=str(bound),
                dual_roundoff_penalty=float(penalty), lp=float(lp.fun),
                relaxed_c=float(lp.x[0]), relaxed_abs_k=float(lp.x[1]),
                alpha=proof['alpha']/proof['scale'], beta=proof['beta']/proof['scale'])


def main():
    z, paper, splits = historical_inputs()
    result = {}
    for mode, laws, boxes in cases(paper, splits):
        result[mode] = {}
        for key, law in laws.items():
            entries = {}
            for intercept in (False, True):
                name = 'affine' if intercept else 'slope'
                entries[name] = {}
                # For negative slopes, sort the fractions in descending order
                # and use -Z as the covariate with nonnegative slope magnitude.
                for label, order in [('positive', z), ('negative', [(-v, p) for v, p in reversed(z)])]:
                    entries[name][label] = fit_direction(boxes[key], order, law.mae, intercept)
            result[mode][key] = entries
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
