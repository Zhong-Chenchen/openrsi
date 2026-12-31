"""Independent algebraic tests for the padded white-noise diagnostic."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
import math

import numpy as np

from budgets import Budgets, OBS, TERMS


def k2(k):
    return sum(i*i for i in k)


def add(k, p):
    return k[0]+p[0], k[1]+p[1]


def convolve(a, b):
    out = defaultdict(complex)
    for k, x in a.items():
        for p, y in b.items():
            out[add(k, p)] += x*y
    return out


def nonlinear(w):
    out = defaultdict(complex)
    for (i, j), x in w.items():
        for (a, b), y in w.items():
            out[i+a, j+b] += (j*a-i*b)*x*y/(i*i+j*j)
    return {k: v for k, v in out.items() if k2(k) and abs(v) > 1e-16}


def functionals(w, cutoffs):
    """Fourier sums of the functionals themselves. No derivative formulas."""
    square = convolve(w, w)
    cube = convolve(w, square)
    rows = []
    for smooth in [False, True]:
        for K in cutoffs:
            def h(k):
                return math.exp(-k2(k)/(2*K*K)) if smooth else float(k2(k) <= K*K)
            z = {k: value*h(k) for k, value in w.items()}
            rows.append([
                sum(abs(v)**2/k2(k) for k, v in z.items())/2,
                sum(abs(v)**2 for v in z.values())/2,
                sum(abs(v)**2 for v in convolve(z, z).values()),
                sum(abs(v*h(k))**2 for k, v in square.items()),
                sum((v.conjugate()*cube[k]).real for k, v in z.items()),
                sum((v.conjugate()*cube[k]).real*h(k) for k, v in z.items()),
            ])
    return np.array(rows)


def padded(w, radius):
    coeff = np.zeros((2*radius+1,)*2, complex)
    for (i,j), value in w.items():
        coeff[radius+i, radius+j] = value
    return coeff


def sparse_check():
    radius, q, nu, alpha = 4, 1.7, .05, .12
    cutoffs = [1, 2.5, 4, 6, 8]
    params = dict(M=radius, nu=nu, alpha=alpha, q=q, kmin=1.8, kmax=2.3, cutoffs=cutoffs)
    w = {(1, 0): .25-.1j, (-2, 1): -.18+.17j, (0, 3): -.32j,
         (2, 2): -.22+.14j, (-3, 2): .1-.13j, (4, 0): -.1+.12j}
    w.update({(-i,-j): v.conjugate() for (i,j), v in w.items()})
    values = functionals(w, cutoffs)

    def derivatives(direction):
        # Exact five-point polynomial formulas (functionals of degree <=4).
        def along(t):
            return functionals({k: w.get(k, 0)+t*direction.get(k, 0)
                                for k in w.keys() | direction.keys()}, cutoffs)
        plus, minus = along(1), along(-1)
        plus2, minus2 = along(2), along(-2)
        derivative = (8*(plus-minus)-(plus2-minus2))/12
        quadratic = (16*(plus+minus)-plus2-minus2-30*values)/24
        return derivative, quadratic

    primary = [(i,j) for i,j in product(range(-radius, radius+1), repeat=2)
               if 1.8**2 <= i*i+j*j <= 2.3**2 and (j>0 or j==0 and i>0)]
    amp = math.sqrt(q/(4*len(primary)))
    pump = np.zeros_like(values)
    for i,j in primary:
        for factor in [1, 1j]:
            direction = {(i,j): amp*factor, (-i,-j): amp*factor.conjugate()}
            pump += derivatives(direction)[1]
    damping = {k: -(alpha+nu*k2(k))*v for k, v in w.items()}
    N = nonlinear(w)
    projected = {k:v for k,v in N.items() if k2(k) <= radius**2}
    reference = np.stack([values, pump, derivatives(damping)[0],
                          -derivatives(N)[0], -derivatives(projected)[0]], axis=-1)
    errors = {}
    for size in [21, 32, 45]:
        table, pair, extra = Budgets(**params, size=size).evaluate(padded(w, radius))
        error = abs(table-reference)
        errors[size] = {key: float(e) for key,e in zip(TERMS, error.max(axis=(0,1)))}
        assert np.max(error) < 2e-12
        assert np.max(abs(table[:len(cutoffs), 4]-table[:len(cutoffs), 5])) < 2e-13
        assert abs(extra[3]) < 2e-13
        assert abs(extra[4]) > 1e-3, 'Missing projection control'
        # On the full disk the S first term alone sees the projected drift.
        assert abs(table[2, 4, 3]+extra[4]/4) < 2e-13
        assert abs(table[4, 3, 4]+extra[4]) < 2e-13
    return dict(signed_force_modes=2*len(primary), radii=cutoffs, max_abs=errors,
                solver_full_drift=float(extra[4]), full_N_drift=float(extra[3]))


def stationary_ou():
    # Two axis pairs at |k|=1. Four real independent Gaussians. A three-node
    # quadrature per real variable integrates polynomials through degree five.
    q, alpha, nu = 1.6, .13, .07
    grid = Budgets(M=2, nu=nu, alpha=alpha, q=q, kmin=1., kmax=1.,
                   cutoffs=[.5, 1, 1.5, 2, 3])
    std = math.sqrt(q/(16*(alpha+nu)))
    points = [(-math.sqrt(3)*std, 1/6), (0., 2/3), (math.sqrt(3)*std, 1/6)]
    average = np.zeros((2*grid.ncut, len(OBS), len(TERMS)))
    global_mean = np.zeros(7)
    for nodes in product(points, repeat=4):
        (a,b,c,d), weights = zip(*nodes)
        w = {(1,0): a+1j*b, (-1,0): a-1j*b, (0,1): c+1j*d, (0,-1): c-1j*d}
        table, _, extra = grid.evaluate(padded(w, 2))
        average += math.prod(weights)*table
        global_mean += math.prod(weights)*extra
    target = q/(2*(alpha+nu))
    residual = abs(average[:,:,1]+average[:,:,2]).max(axis=0)
    flux = abs(average[:,:,3:]).max()
    assert max(residual.max(), flux) < 2e-12
    assert abs(global_mean[0]-target) < 1e-13
    assert abs(global_mean[1]-3*target**2) < 1e-12
    return dict(nodes=3**4, M=global_mean[0], Z4=global_mean[1], exact_M=target,
                exact_Z4=3*target**2, max_export=flux, max_abs_pump_plus_damping=dict(zip(OBS,residual)))


def signed_kernel():
    # One-dimensional rational sums, with the two derivative i factors combined.
    out = {}
    for carrier in [10, 92, 93, 100, 101, 1000]:
        w = defaultdict(F)
        for j in [1,2,3,4,-1,-2,-3,-4]:
            w[j] += F(1,2)
            for sign in [1, -1]:
                w[j+sign*carrier] += F((-1)**(j%2), 16)
        square, grad_square = defaultdict(F), defaultdict(F)
        for i, x in w.items():
            for j, y in w.items():
                if abs(i+j) <= 1:
                    square[i+j] += x*y
                    grad_square[i+j] -= i*j*x*y
        norm = sum(k*k*v*v for k,v in square.items())
        loss = 2*norm+4*sum(v*grad_square[-k] for k,v in square.items())
        assert 3*norm == F(25947,2048)
        assert loss == F(509298-60*carrier**2,2048)
        out[carrier] = str(loss)
    return out


if __name__ == '__main__':
    print(json.dumps(dict(sparse=sparse_check(), stationary=stationary_ou(),
                          sharp_loss=signed_kernel()), indent=2, allow_nan=False))
