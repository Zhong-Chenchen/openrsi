#!/usr/bin/env python3
"""Exhaust rooted CCW simple lattice polygons and audit local contour costs."""
from collections import Counter, defaultdict
from fractions import Fraction
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

source = Path(__file__).resolve().parents[1] / 'submission' / 'contour.py'
spec = spec_from_file_location('contour', source)
contour = module_from_spec(spec)
spec.loader.exec_module(contour)
A = Fraction(707107, 1000000)
D = Fraction(1, 40)
R = Fraction(1, 2) + D / 4


def plus(a, b):
    return a[0] + b[0], a[1] + b[1]


def polygons(n):
    start = (0, 0)
    path = [start, (1, 0)]
    seen = set(path)

    def extend(direction):
        left = n - (len(path) - 1)
        x, y = path[-1]
        if abs(x) + abs(y) > left:
            return
        if left == 0:
            if path[-1] != start:
                return
            area2 = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(path, path[1:]))
            if area2 > 0:
                yield tuple(path[:-1])
            return
        dx, dy = direction
        for d in ((dx, dy), (-dy, dx), (dy, -dx)):
            q = plus(path[-1], d)
            if q == start:
                if left != 1:
                    continue
            elif q in seen:
                continue
            path.append(q)
            if q != start:
                seen.add(q)
            yield from extend(d)
            if q != start:
                seen.remove(q)
            path.pop()
    yield from extend((1, 0))


def audit(p):
    n = len(p)
    edges = [(p[i], p[(i + 1) % n]) for i in range(n)]
    dirs = [(b[0]-a[0], b[1]-a[1]) for a, b in edges]
    turn = []
    groups = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        dx, dy = dirs[i]
        nxt = dirs[(i + 1) % n]
        cross = dx * nxt[1] - dy * nxt[0]
        turn.append(cross)
        # Twice the center of the primal cell to the left of this dual edge.
        center = (a[0] + b[0] - dy, a[1] + b[1] + dx)
        groups[center].append(i)
    assert sum(turn) == 4
    assert all(not (turn[i] == turn[(i+1)%n] == turn[(i+2)%n] == 1) for i in range(n))
    by_edge = {i: members for members in groups.values() for i in members}
    counts = Counter()
    for members in groups.values():
        k = len(members)
        assert 1 <= k <= 3
        if k == 2:
            i, j = members
            shape = 'opposite' if dirs[i] == tuple(-x for x in dirs[j]) else 'adjacent'
        else:
            shape = str(k)
        counts[shape] += 1
    c = turn.count(1)
    m = sum(turn[i] == turn[(i+1)%n] == 1 for i in range(n))
    assert c == counts['adjacent'] + 2 * counts['3']
    assert m == counts['3']
    singles = 0
    for i, (a, b) in enumerate(edges):
        # Test 13 consecutive edges (12 turns) around the central edge.
        if turn[(i-1)%n] == 1 or turn[i] == 1:
            continue
        dx, dy = dirs[i]
        tail = (b[0]-dy, b[1]+dx)
        head = (a[0]-dy, a[1]+dx)
        path = [p[(i - 6 + j) % n] for j in range(14)]
        assert len(set(path)) == 14
        occupied_out = {u: v for u, v in zip(path, path[1:])}
        occupied_in = {v: u for u, v in zip(path, path[1:])}
        certain = (tail in occupied_out and occupied_out[tail] != head) or (head in occupied_in and occupied_in[head] != tail)
        sites = [complex(x, y) for x, y in path]
        assert certain == contour.singleton(sites, 6)
        if certain:
            assert len(by_edge[i]) == 1, (p, i, by_edge[i])
            singles += 1
    probability = R**counts['1'] * Fraction(1, 2)**counts['opposite'] * (D/2)**counts['adjacent'] * (D/4)**counts['3']
    bound = R**singles * A**(n-singles+m) * D**(c-m)
    assert probability <= bound
    return singles, counts


def main():
    print('delta=1/40 alpha=707107/1000000 window_turns=12')
    for n in (14, 16, 18):
        total = singled = zero = 0
        shape_counts = Counter()
        for p in polygons(n):
            singles, counts = audit(p)
            total += 1
            singled += singles
            zero += singles == 0
            shape_counts.update(counts)
        print(f'length={n} polygons={total} singleton_marks={singled} polygons_without_marks={zero} shapes={dict(sorted(shape_counts.items()))} PASS', flush=True)

if __name__ == '__main__':
    main()
