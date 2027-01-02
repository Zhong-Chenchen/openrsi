"""Bound stick contours by a finite-state weighted sum of simple windows."""
import argparse
from fractions import Fraction
from functools import lru_cache
from itertools import product

# A rational upper bound on 1/sqrt(2).  The checker never needs a square root.
ALPHA = Fraction(707107, 1000000)
assert 2 * ALPHA**2 > 1


def walk(word):
    sites = [0j, 1+0j]
    direction = 1
    for turn in word:
        direction *= (1j)**turn
        sites.append(sites[-1] + direction)
    return sites


def singleton(sites, i):
    """Test if an opposite requirement is ruled out by already used vertices."""
    start, end = sites[i:i+2]
    inward = 1j * (end - start)
    # The putative other side of the cell must be traversed in reverse.
    tail, head = end + inward, start + inward
    return any((point == tail and j+1 < len(sites) and sites[j+1] != head)
               or (point == head and j > 0 and sites[j-1] != tail)
               for j, point in enumerate(sites))


def graph(size):
    # Words in the turns -1 (R), 0 (S), 1 (L) index simple paths.
    assert 4 <= size <= 14
    states = {}
    for word in product((-1, 0, 1), repeat=size-1):
        if len(set(walk(word))) == size+1:
            states[word] = len(states)
    rows = [[] for _ in states]
    i = size // 2
    for state, index in states.items():
        for last in (-1, 0, 1):
            word = state + (last,)
            sites = walk(word)
            if len(set(sites)) != size + 2:
                continue
            prev, turn = word[i-1:i+1]
            certain = prev != 1 and turn != 1 and singleton(sites, i)
            rows[index].append((states[word[1:]], turn, prev == turn == 1, certain))
    return rows


def weights(rows, delta, z):
    @lru_cache(None)
    def weight(turn, double, certain):
        edge = Fraction(1, 2) + delta/4 if certain else ALPHA
        cost = edge * z**turn
        if turn == 1:
            cost *= ALPHA if double else delta
        return cost
    return [[(target, weight(turn, double, certain))
             for target, turn, double, certain in row] for row in rows]


def certify(rows, iterations):
    from math import lcm
    denom = lcm(*(w.denominator for row in rows for _, w in row))
    matrix = [[(target, int(denom * w)) for target, w in row] for row in rows]
    v = [1] * len(rows)
    for step in range(1, iterations+1):
        out = [sum(v[target]*w for target, w in row) for row in matrix]
        if all(a < denom*b or a == 0 for a, b in zip(out, v)):
            print(f'iteration={step} nondecreasing_positive=0 PASS')
            return True
        v = out
    print(f'iteration={iterations} INCONCLUSIVE')
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('size', type=int)
    parser.add_argument('z', type=Fraction)
    parser.add_argument('delta', nargs='+', type=Fraction)
    parser.add_argument('--iterations', type=int, default=40)
    parser.add_argument('--estimate', action='store_true')
    args = parser.parse_args()
    assert args.z > 0 and args.iterations > 0
    rows = graph(args.size)
    print(f'contours size={args.size} states={len(rows)} edges={sum(map(len,rows))} z={args.z}')
    if args.estimate:
        import numpy as np
        from scipy.sparse import csr_matrix
        from scipy.sparse.linalg import eigs
    success = True
    for delta in args.delta:
        assert 0 < delta <= 1 and Fraction(1, 2) + delta/4 <= ALPHA
        mat = weights(rows, delta, args.z)
        print(f'delta={delta} eps={1-delta}', end=' ', flush=True)
        if args.estimate:
            entries = [(i, j, float(w)) for i,row in enumerate(mat) for j,w in row]
            a, b, c = zip(*entries)
            M = csr_matrix((c, (a,b)), shape=(len(mat),)*2)
            rho = eigs(M, k=1, which='LR', return_eigenvectors=False,
                       v0=np.ones(len(mat)), tol=1e-10)[0].real
            print(f'estimated_radius={rho:.10f} (exploratory only)')
        elif not certify(mat, args.iterations):
            success = False
    if not success:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
