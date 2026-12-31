"""Numerical search for the dual coefficients in the analytic angle proof."""
from itertools import combinations_with_replacement

import numpy as np
from scipy.optimize import minimize
import sympy as sp


def score(sizes, u5, u7, multiplier):
    curvature = [(n-6)/n for n in sizes]
    potentials = [{5: u5, 6: 0, 7: u7}.get(n, r/3) for n, r in zip(sizes, curvature)]
    mass = sum(2/n for n in sizes if n != 6)
    variance = sum((x-sum(potentials)/3)**2 for x in potentials)/3
    cross = 2*sum(x*r for x, r in zip(potentials, curvature))/9
    return (cross-variance + multiplier*sum(curvature))/mass


triples = [ns for ns in combinations_with_replacement(range(3, 14), 3) if ns != (6, 6, 6)]


def slack(values):
    u5, u7, multiplier, target = values
    return np.array([score(ns, u5, u7, multiplier)-target for ns in triples])


result = minimize(lambda x: -x[3], [-.066, .048, .0008, .00325], method="SLSQP",
                  constraints={"type": "ineq", "fun": slack},
                  options={"ftol": 1e-14, "maxiter": 500})
print(result)
print(sorted((v+result.x[-1], ns) for v, ns in zip(slack(result.x), triples))[:15])
print("p=1", result.x[-1], 1/result.x[-1])
for x in result.x:
    print(*(sp.Rational(x).limit_denominator(limit) for limit in [1000, 10000, 100000]))
