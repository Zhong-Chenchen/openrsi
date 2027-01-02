#!/usr/bin/env python3
"""Exact enumeration of the even-vertex crossing and endpoint covariance."""
from itertools import product
from math import sqrt


def walk(bits):
    path = [0]
    for b in bits:
        path.append(path[-1] + b)
    return path


def crossing(u, v):
    m = len(u) - 1
    parent = list(range(m // 2 + 1))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for w in (u, v):
        for i in range(0, m, 2):
            for j in range(i + 2, m, 2):
                if w[i] == w[j] and min(w[i + 1:j]) > w[i]:
                    parent[root(i // 2)] = root(j // 2)
    left = {root(i // 2) for i in range(0, m, 2)
            if all(u[i] < x for x in u[:i])}
    right = {root(i // 2) for i in range(0, m, 2)
             if all(v[i] < x for x in v[i + 1:])}
    return bool(left & right)


def main():
    for n in range(1, 6):
        m = 2 * n - 1
        paths = [walk(bits) for bits in product((-1, 1), repeat=m)]
        rows = [bytearray(crossing(u, v) for v in paths) for u in paths]
        count = sum(map(sum, rows))
        endpoint = sum(rows[i][j] * (v[-1] - u[-1])
                       for i, u in enumerate(paths) for j, v in enumerate(paths))
        decreases = increases = 0
        for i in range(len(paths)):
            for j in range(len(paths)):
                for bit in range(m):
                    mask = 1 << bit
                    if not j & mask:
                        delta = rows[i][j | mask] - rows[i][j]
                        decreases += delta < 0
                        increases += delta > 0
        print(f'n={n} m={m} count={count}/{len(paths)**2} '
              f'endpoint_sum={endpoint} a={endpoint / len(paths)**2 / sqrt(m):.12f} '
              f'V_increases={increases} V_decreases={decreases}')


if __name__ == '__main__':
    main()
