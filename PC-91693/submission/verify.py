#!/usr/bin/env python3
"""Independently check the arc construction and finite counterexamples."""
from itertools import product
from math import comb, sqrt

from exact import crossing, walk


def alternate(u, v):
    m = len(u) - 1
    graph = {i: set() for i in range(0, m, 2)}
    for w in (u, v):
        stack = []
        for i in range(m):
            if w[i + 1] > w[i]:
                stack.append(i)
            elif stack:
                j = stack.pop()
                if j % 2 == 0 and (i + 1) % 2 == 0:
                    graph[j].add(i + 1)
                    graph[i + 1].add(j)
    left = [i for i in graph if all(u[i] < x for x in u[:i])]
    right = {i for i in graph if all(v[i] < x for x in v[i + 1:])}
    visited = set(left)
    pending = list(left)
    while pending:
        for j in graph[pending.pop()]:
            if j not in visited:
                visited.add(j)
                pending.append(j)
    return bool(visited & right)


def main():
    for n in range(1, 6):
        m = 2 * n - 1
        paths = [walk(bits) for bits in product((-1, 1), repeat=m)]
        total = len(paths) ** 2
        count = numerator = mismatches = decreasing = 0
        table = []
        for u in paths:
            row = []
            for v in paths:
                a = alternate(u, v)
                row.append(a)
                mismatches += a != crossing(u, v)
                count += a
                numerator += a * (v[-1] - u[-1])
            table.append(row)
        for row in table:
            for j in range(len(paths)):
                for b in range(m):
                    if not j & (1 << b):
                        decreasing += row[j] and not row[j | (1 << b)]
        bound = sqrt(m) * comb(2 * m, m) / 4**m
        if m >= 3:
            bound -= 2 * (m - 1) / (4**m * sqrt(m))
        assert mismatches == 0 and 2 * count == total
        assert numerator / total / sqrt(m) <= bound + 1e-14
        print(f'n={n} counts={count}/{total} numerator={numerator} '
              f'a={numerator / total / sqrt(m):.12f} upper={bound:.12f} '
              f'decreasing={decreasing} disagreements={mismatches}')

    u = [0, -1, 0, 1, 0, -1, -2, -3]
    v = [0, -1, -2, -1, 0, 1, 0, -1]
    altered = [0, -1, -2, -1, 0, 1, 2, 1]
    for n in range(4, 101):
        extra = 2 * n - 8
        paths = [p + [p[-1] + k for k in range(1, extra + 1)]
                 for p in (u, v, altered)]
        assert alternate(paths[0], paths[1])
        assert not alternate(paths[0], paths[2])
    print('Explicit witness checked for n=4..100; proof covers every n>=4.')


if __name__ == '__main__':
    main()
