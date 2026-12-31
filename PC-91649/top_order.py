"""Finite exact checks for the input-dependent highest-order trace reduction."""
from itertools import combinations

import sympy as sp


def test_pairs(columns):
    indices = sp.Matrix.hstack(*columns).rref()[1]
    chosen = set(indices)
    pairs = [(i, j) for i, j in combinations(range(len(columns)), 2)
             if i in chosen or j in chosen]
    return len(indices), pairs


def check_columns():
    trials = 0
    for n in range(3, 13):
        for r, t, q in [(1, 1, 1), (1, 2, 1), (2, 1, 1), (2, 1, 2)]:
            frame = sp.eye(r)[:, :q]
            for phase in (1, sp.I):
                columns = [frame[:, i] for i in range(q)]
                for i in range(q, n*t):
                    columns.append(sum(((i+j+1)*frame[:, j] for j in range(q)), sp.zeros(r, 1)))
                columns[-1] *= phase
                rank, pairs = test_pairs(columns)
                assert rank == q and len(pairs) == q*(n*t-q) + q*(q-1)//2 <= 2*n-1
                def real_pair(i, j):
                    return sp.im((columns[i].H * columns[j])[0]) == 0
                passed = all(real_pair(i, j) for i, j in pairs)
                assert passed == all(real_pair(i, j) for i, j in combinations(range(len(columns)), 2))
                assert passed == (phase == 1)
                trials += 1
    print("PASS projected-column tests with and without a complex phase", trials)


def check_moments(d):
    eigenvalues = list(range(-1, d-1))
    derivatives = [sp.prod(x-y for y in eigenvalues if x != y) for x in eigenvalues]
    # Synthetic word products for the interpolation identity alone.
    f = [sp.Rational(7, derivative) for derivative in derivatives]
    t = sp.diag(*eigenvalues)
    product = sp.diag(*(sp.I * value for value in f))
    moments = [sp.im(sp.trace(t**k * product)) for k in range(d)]
    assert moments == [0]*(d-1)+[7]
    assert all(derivative*value == moments[-1] for derivative, value in zip(derivatives, f))


def check_filtration(d, r, t, q):
    s = d-3
    widths = [1, 2] + [1]*(s-3) + [t, q]
    widths[2] += 3-r-t
    if r > q:
        widths.append(r-q)
    assert sum(widths) == d
    pencil = sp.diag(*range(1, d+1))
    x, y = sp.zeros(d), sp.zeros(d)
    start = 0
    for current, following in zip(widths[:-1], widths[1:]):
        following_start = start+current
        x[start, following_start] = x[following_start, start] = 1
        if following == 2:
            y[start, following_start+1] = y[following_start+1, start] = 1
        start = following_start
    # Simple diagonal pencil and a connected union of off-diagonal supports.
    generators = [pencil, x, y]
    v = sp.eye(d)[:, 0]
    basis = [sp.eye(d)]
    previous = basis
    for width in widths[1:s]:
        candidates = [h*w for w in previous for h in generators]
        columns = [w*v for w in basis+candidates]
        pivots = sp.Matrix.hstack(*columns).rref()[1]
        previous = [candidates[i-len(basis)] for i in pivots if i >= len(basis)]
        assert len(previous) == width
        basis = basis+previous
    core = sp.Matrix.hstack(*(w*v for w in basis))
    assert core.cols == d-r and len(previous) == t
    words = [h*b for b in previous for h in generators]
    projection = sp.eye(d) - core*(core.H*core).inv()*core.H
    columns = [projection*w*v for w in words]
    rank, pairs = test_pairs(columns)
    assert rank == q and len(pairs) <= 2*len(generators)-1
    for i, j in pairs:
        assert sp.im(sp.trace(pencil**(d-1)*words[i].H*words[j])) == 0
    return len(pairs)


if __name__ == "__main__":
    check_columns()
    for d in (9, 11, 13):
        check_moments(d)
        cases = [(1, 1, 1), (1, 2, 1), (2, 1, 1), (2, 1, 2)]
        counts = [check_filtration(d, *case) for case in cases]
        assert counts == [2, 5, 2, 3]
        print("PASS exact moment and four real branching filtrations", d, "test counts", counts)
    print("PASS finite tests. See submission/top-order.md for the general argument.")
