"""Geographic-tree hurdle model for Brazil AIDS counts.

Run from PC-6727 with BLAS limited to one thread. All outputs go to this folder.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy import optimize, sparse, special, stats
from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from audit_americas import brazil
from classical import compatibility, fit as classical_fit
from counts import margins, rectangle, residual_stats
from spatial import sphere


class Tree:
    """Spanning tree of a symmetrized, location-only nearest-neighbor graph."""
    def __init__(self, xyz):
        n = len(xyz)
        self.n = n
        if n < 2:
            self.parent = np.full(n, -1, int)
            self.children = np.array([], int)
            self.ancestors = np.array([], int)
            self.k = 0
            return
        tree = cKDTree(xyz)
        k = min(8, n - 1)
        while True:
            distance, index = tree.query(xyz, k=k + 1, workers=1)
            source = np.repeat(np.arange(n), k)
            target = index[:, 1:].reshape(-1)
            weights = distance[:, 1:].reshape(-1)
            if np.any(weights <= 0):
                raise ValueError('Coordinates must be distinct')
            graph = sparse.coo_matrix((weights, (source, target)), shape=(n, n)).tocsr()
            graph = graph.maximum(graph.T)
            if connected_components(graph, directed=False, return_labels=False) == 1:
                break
            if k == n - 1:
                raise ValueError('Location graph is disconnected')
            k = min(2 * k, n - 1)
        edges = minimum_spanning_tree(graph).tocoo()
        adjacent = [[] for _ in range(n)]
        for i, j in zip(edges.row, edges.col):
            adjacent[i].append(j)
            adjacent[j].append(i)
        parent = np.full(n, -1, int)
        order = [0]
        for node in order:
            for child in sorted(adjacent[node]):
                if child != parent[node]:
                    parent[child] = node
                    order.append(child)
        assert len(order) == n and len(edges.row) == n - 1
        self.parent = parent
        self.children = np.asarray(order[1:], int)
        self.ancestors = parent[self.children]
        self.k = k


def factor(theta, lo, mass, tree):
    c, p = tree.children, tree.ancestors
    return rectangle(theta, lo[c], mass[c], lo[p], mass[p])


def conditional_intervals(theta, lo, mass, tree):
    left = lo.copy()
    width = mass.copy()
    if not len(width):
        return left, width
    c, p = tree.children, tree.ancestors
    left[c] = lo[c] * rectangle(theta, np.zeros(len(c)), lo[c], lo[p], mass[p])
    width[c] *= rectangle(theta, lo[c], mass[c], lo[p], mass[p])
    if np.min(left) < -1e-9 or np.max(left + width) > 1 + 1e-8:
        raise ArithmeticError('Conditional interval outside [0,1]')
    return left, width


class Model:
    def __init__(self, key, x, y, coords):
        order = np.argsort(key, kind='stable')
        self.key = np.asarray(key)[order]
        self.x = np.asarray(x, float)[order]
        self.y = np.asarray(y, float)[order]
        self.xyz = sphere(np.asarray(coords, float)[order])
        self.t = np.log(self.x) - np.log(self.x).mean()
        self.n = len(x)
        self.positive = self.y > 0
        self.status_tree = Tree(self.xyz)
        self.mark_tree = Tree(self.xyz[self.positive])
        self.bounds = [(-10., 10.), (.1, 2.2), (-4., 7.), (-1.5, 1.5), (0., 24.), (0., 24.)]

    def likelihood(self, p, intervals=False):
        log0, logmark, marklo, markmass = margins(self.t, self.y, p)
        prob0 = np.exp(log0)
        statuslo = np.where(self.positive, prob0, 0.)
        statusmass = np.where(self.positive, -np.expm1(log0), prob0)
        rs = factor(p[4], statuslo, statusmass, self.status_tree)
        rm = factor(p[5], marklo, markmass, self.mark_tree)
        if np.any(rs <= 0) or np.any(rm <= 0):
            return (-np.inf, -np.inf) if not intervals else None
        ls = np.log(statusmass).sum() + np.log(rs).sum()
        lm = logmark.sum() + np.log(rm).sum()
        if not intervals:
            return float(ls), float(lm)
        statusleft, statuswidth = conditional_intervals(p[4], statuslo, statusmass, self.status_tree)
        markleft, markwidth = conditional_intervals(p[5], marklo, markmass, self.mark_tree)
        left = statusleft.copy()
        width = statuswidth.copy()
        left[self.positive] += statuswidth[self.positive] * markleft
        width[self.positive] *= markwidth
        if not np.isclose(np.log(width).sum(), ls + lm, atol=1e-7):
            raise ArithmeticError('PIT interval masses do not equal the joint mass')
        return left, width, float(ls), float(lm)

    def fit(self, starts, fixed_beta=None, iid=False):
        bounds = list(self.bounds)
        if fixed_beta is not None:
            bounds[1] = (fixed_beta, fixed_beta)
        if iid:
            bounds[4:] = [(0., 0.), (0., 0.)]
        results = []
        for start in starts:
            start = np.array(start, float)
            if fixed_beta is not None:
                start[1] = fixed_beta
            if iid:
                start[4:] = 0.
            begin = time.perf_counter()
            fit = optimize.minimize(lambda z: -sum(self.likelihood(z)) / self.n,
                                    start, method='L-BFGS-B', bounds=bounds,
                                    options={'ftol': 1e-13, 'gtol': 5e-8,
                                             'eps': 1e-5, 'maxiter': 350, 'maxls': 40})
            results.append({'params': fit.x.tolist(), 'loglik': float(-fit.fun * self.n),
                            'success': bool(fit.success), 'message': str(fit.message),
                            'evaluations': int(fit.nfev), 'seconds': time.perf_counter() - begin})
        valid = [r for r in results if r['success'] and np.isfinite(r['loglik'])]
        if not valid:
            raise RuntimeError(results)
        return max(valid, key=lambda r: r['loglik']), results


def write_json(filename, value):
    (OUT / filename).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def high_precision_check(m, p):
    import mpmath as mp
    mp.mp.dps = 60
    log0, _, marklo, markmass = margins(m.t, m.y, p)
    prob0 = np.exp(log0)
    sl = np.where(m.positive, prob0, 0.)
    sm = np.where(m.positive, -np.expm1(log0), prob0)
    checks = []
    for name, tree, theta, lo, mass in [('status', m.status_tree, p[4], sl, sm),
                                        ('mark', m.mark_tree, p[5], marklo, markmass)]:
        inds = np.linspace(0, len(tree.children) - 1, min(100, len(tree.children)), dtype=int)
        c, a = tree.children[inds], tree.ancestors[inds]
        got = rectangle(theta, lo[c], mass[c], lo[a], mass[a])
        errors = []
        for i, j, value in zip(c, a, got):
            t = mp.mpf(float(theta))
            u, du = mp.mpf(float(lo[i])), mp.mpf(float(mass[i]))
            v, dv = mp.mpf(float(lo[j])), mp.mpf(float(mass[j]))
            def cdf(x, y):
                return -mp.log1p(mp.expm1(-t*x) * mp.expm1(-t*y) / mp.expm1(-t)) / t
            exact = (cdf(u+du,v+dv)-cdf(u+du,v)-cdf(u,v+dv)+cdf(u,v))/(du*dv)
            errors.append(abs(float(exact) - float(value)))
        checks.append({'layer': name, 'edges': len(inds), 'max_abs_difference': max(errors)})
    return checks


def categorical_enumeration():
    """Independently enumerate 3^4 outcomes, rebuilding each active-node tree."""
    import itertools
    xyz = sphere(np.array([[-20.,-44.],[-21.,-45.],[-22.,-43.],[-23.,-46.]]))
    probs = np.array([[.5,.3,.2],[.4,.4,.2],[.7,.1,.2],[.3,.2,.5]])
    status_tree = Tree(xyz)
    total = 0.
    summed = np.zeros_like(probs)
    for state in itertools.product(range(3), repeat=4):
        state = np.array(state)
        pos = state > 0
        sl = np.where(pos, probs[:,0], 0.)
        sm = np.where(pos, 1-probs[:,0], probs[:,0])
        value = float(sm.prod() * factor(2., sl, sm, status_tree).prod())
        if np.any(pos):
            cp = probs[pos,1:] / (1-probs[pos,0,None])
            indices = state[pos] - 1
            mm = cp[np.arange(len(cp)),indices]
            ml = np.where(indices == 0, 0., cp[:,0])
            value *= float(mm.prod() * factor(3., ml, mm, Tree(xyz[pos])).prod())
        total += value
        summed[np.arange(4),state] += value
    return {'states': 81, 'joint_sum': float(total), 'max_marginal_error': float(np.max(np.abs(summed-probs)))}


def main():
    data, overview = brazil()
    model = Model(data['key'], data['pop'], data['aids'], data['coordinates'])
    saved = json.loads((ROOT/'audit_counts'/'best_parameters.json').read_text())['aids_full_join_zero']
    iid_start = np.array(saved['iid_params'][:6])
    iid_start[4:] = 0.
    iid, iid_runs = model.fit([iid_start], iid=True)
    starts = [list(iid_start[:4])+[1., 2.], list(iid_start[:4])+[6., 8.],
              list(saved['params'][:4])+[3., 5.]]
    best, runs = model.fit(starts)
    p = np.array(best['params'])
    beta_one, null_runs = model.fit([p, starts[0]], fixed_beta=1.)
    ls, lm = model.likelihood(p)
    npos = int(model.positive.sum())
    rng = np.random.default_rng(6727701)
    permutation = rng.permutation(model.n)
    permuted = Model(data['key'][permutation], data['pop'][permutation], data['aids'][permutation],
                     data['coordinates'][permutation])
    diff = np.array(permuted.likelihood(p)) - np.array([ls,lm])
    left, width, _, _ = model.likelihood(p, intervals=True)
    diagnostics = []
    for seed in range(6727702, 6727722):
        rng = np.random.default_rng(seed)
        u = left + rng.random(model.n) * width
        z = stats.norm.ppf(np.clip(u, np.finfo(float).tiny, 1-np.finfo(float).eps))
        row = residual_stats(model.x, model.xyz, z)
        row['seed'] = seed
        row['pit_mean'] = float(u.mean())
        row['residual_sd'] = float(z.std())
        diagnostics.append({k: float(v) if k != 'seed' else v for k,v in row.items()})
    refs = []
    pos = data['aids'] > 0
    for family in ('L2','L','G1','G','P'):
        f = classical_fit(data['pop'][pos], data['aids'][pos], family)
        refs.append({'model': family, 'loglik': float(f.loglik), 'bic': float(f.bic(npos)),
                     'beta': float(f.beta)})
    result = {
        'n': model.n, 'positive': npos, 'zero': int((~model.positive).sum()),
        'explicit_zero': overview['aids']['zero_observed'], 'absent': overview['aids']['n_absent'],
        'municipal_sum': overview['aids']['municipal_sum'],
        'log_population_center': float(np.log(model.x).mean()),
        'tree_nearest_neighbors': {'status': model.status_tree.k, 'mark': model.mark_tree.k},
        'iid': iid, 'iid_runs': iid_runs, 'spatial': best, 'spatial_runs': runs,
        'beta_one': beta_one, 'beta_one_runs': null_runs,
        'loglik_status': ls, 'loglik_mark_given_status': lm,
        'iid_bic': float(-2*iid['loglik']+4*np.log(model.n)),
        'spatial_bic': float(-2*best['loglik']+6*np.log(model.n)),
        'beta_one_bic': float(-2*beta_one['loglik']+5*np.log(model.n)),
        'conditional_mark_bic_5_parameters': float(-2*lm+5*np.log(npos)),
        'conditional_reference': refs,
        'permuted_loglik_component_difference': diff.tolist(),
        'same_tree_edges_after_permutation': bool(np.array_equal(model.status_tree.parent, permuted.status_tree.parent)
                                                   and np.array_equal(model.mark_tree.parent, permuted.mark_tree.parent)),
        'pit_interval_min': float(left.min()), 'pit_interval_max': float((left+width).max()),
        'independent_high_precision_rectangles': high_precision_check(model,p),
        'finite_state_enumeration': categorical_enumeration(),
        'diagnostics': diagnostics,
    }
    write_json('results.json', result)
    with (OUT/'pit_diagnostics.csv').open('w', newline='') as h:
        writer = csv.DictWriter(h, fieldnames=list(diagnostics[0]))
        writer.writeheader()
        writer.writerows(diagnostics)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
