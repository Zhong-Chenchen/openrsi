"""Finite like-species assignments for the matched endpoint rows (analysis B)."""
import argparse
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from contrasts import bins, by_formula
from coverage_sites import descriptors
from graphs import Graphs
from score import COVERAGE, read_csv, write_csv
from structures import CACHE


PAIR_DIR = Path('.cache/pairs')
NAMES = ['direct', 'rL20', 'rH20', 'tail20', 'w20', 'rL55', 'rH55', 'tail55', 'w55']


def assignment(cost):
    """Check optimality with a separately constructed dual feasible vertex potential."""
    m = len(cost)
    if m == 1:
        return float(cost[0, 0]), 0.
    row, col = linear_sum_assignment(cost)
    chosen = cost[row, col]
    # u_i - u_k <= c(i, pi(k)) - c(k, pi(k)). Relax from a zero-cost super-source.
    step = cost[:, col] - chosen[None, :]
    u = np.zeros(m)
    for _ in range(m - 1):
        new = np.min(step + u[None, :], axis=1)
        if np.array_equal(u, new):
            break
        u = new
    v = np.empty(m)
    v[col] = u - chosen
    defect = max(0., float((u[:, None] - v[None, :] - cost).max()))
    # Subtracting defect from all left potentials gives a feasible dual and loses m*defect.
    if defect > 2e-11 or abs(u.sum() - v.sum() - chosen.sum()) > 1e-9:
        raise ValueError('Assignment dual certificate failed')
    return float(chosen.sum()), defect


def compare(left, right):
    """Each block is a center species, with descriptor rows and both distance arrays."""
    nl = sum(len(x) for x, _ in left.values())
    nh = sum(len(x) for x, _ in right.values())
    m = math.lcm(nl, nh)
    if left.keys() != right.keys():
        raise ValueError('Species do not agree')
    metrics = np.zeros(9)
    worst = 0.
    for species, (x, dx) in left.items():
        y, dy = right[species]
        a = np.repeat(x, m // nl, axis=0)
        b = np.repeat(y, m // nh, axis=0)
        if len(a) != len(b):
            raise ValueError('Stoichiometry mismatch')
        direct = cdist(a, b)
        value, defect = assignment(direct)
        worst = max(worst, defect)
        metrics[0] += value
        for t in (0, 1):
            da = np.repeat(dx[t], m // nl)
            db = np.repeat(dy[t], m // nh)
            c = np.minimum(direct, da[:, None] + db[None, :])
            value, defect = assignment(c)
            worst = max(worst, defect)
            tail = np.abs(np.sort(da) - np.sort(db)).sum()
            metrics[1+4*t:5+4*t] += [da.sum(), db.sum(), tail, value]
    metrics /= m
    ordinary, l0, h0, t0, w0, l1, h1, t1, w1 = metrics
    for l, h, lower, w in [(l0, h0, t0, w0), (l1, h1, t1, w1)]:
        if not (w > 0 and abs(l-h) <= lower + 1e-11 and lower <= w + 1e-11
                and w <= min(l+h, ordinary) + 1e-11):
            raise ValueError(f'Tail/transport bounds failed: {metrics}')
    if not (-1e-11 <= w0 - w1 <= (l0+h0) - (l1+h1) + 1e-11):
        raise ValueError('Nested sensitivity identity failed')
    return metrics, worst


def compute(task):
    rows = read_csv(COVERAGE / f'{task}.csv')
    groups = by_formula([r['formula'] for r in rows])
    with np.load(CACHE / f'{task}_sites.npz') as data:
        n = data['n']
        te = data['te']
        d = np.stack([data['d20000'], data['d55000']])
        poor = data['poor']
    if not np.array_equal(te, [int(r['row']) for r in rows]) or not np.isfinite(d).all():
        raise ValueError('Invalid row or training-center support')
    fixed = next(pair for t, kind, pair in bins(groups, poor, n) if kind == 'fixed' and t == 0)
    graphs = Graphs.load(task[0])
    sites = graphs.sites(te)
    centers = graphs.central[sites]
    desc = descriptors(graphs)[sites]
    if not np.array_equal(np.diff(graphs.offsets)[te], n):
        raise ValueError('Atom counts disagree')
    del graphs
    offsets = np.r_[0, n.cumsum()]
    blocks = {}
    for idx in np.concatenate(fixed.rows()):
        sl = slice(offsets[idx], offsets[idx+1])
        z = centers[sl]
        blocks[idx] = {s: (desc[sl][z == s], d[:, sl][:, z == s]) for s in np.unique(z)}
    pairs, values = [], []
    per_formula = []
    maxdefect = 0.
    for name, low, high in zip(fixed.names, fixed.low, fixed.high):
        start = len(values)
        for i in low:
            for j in high:
                metrics, defect = compare(blocks[i], blocks[j])
                pairs.append((i, j))
                values.append(metrics)
                maxdefect = max(maxdefect, defect)
        rec = dict(formula=name, low=len(low), high=len(high), pairs=len(values) - start)
        rec.update(zip(NAMES, np.mean(values[start:], axis=0)))
        per_formula.append(rec)
        if len(per_formula) % 50 == 0:
            print('verified', len(per_formula), 'formulas', len(pairs), 'pairs', flush=True)
    PAIR_DIR.mkdir(parents=True, exist_ok=True)
    out = Path('evidence/geometry')
    out.mkdir(parents=True, exist_ok=True)
    dest = PAIR_DIR / f'{task}.npz'
    tmp = dest.with_suffix('.part.npz')
    np.savez(tmp, index=np.array(pairs), metrics=np.array(values), te=te)
    tmp.replace(dest)
    print('assignment pairs', len(pairs), 'max dual defect per atom', maxdefect)
    print('local pair cache sha256', hashlib.sha256(dest.read_bytes()).hexdigest())
    write_csv(out / f'{task}-formulas.csv', per_formula)
    m = np.stack(values)
    for offset in (1, 5):
        l, h, tail, w = m[:, offset:offset+4].T
        print(NAMES[offset][-2:], 'W min mean max', w.min(), w.mean(), w.max(),
              'gains over direct', int((m[:,0]-w > 1e-10).sum()),
              'mean gain', (m[:,0]-w).mean(), 'gains over sum', int((l+h-w > 1e-10).sum()),
              'mean gain', (l+h-w).mean(), 'mean elementwise tail bound', tail.mean())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', nargs='+', choices=['J5', 'M5', 'J4', 'M4'])
    args = parser.parse_args()
    for task in args.tasks:
        print(task, flush=True)
        compute(task)
