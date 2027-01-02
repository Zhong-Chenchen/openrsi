#!/usr/bin/env python3
"""Exact binary-Pauli checks of the Clifford circuit and its support bound."""
from itertools import product
from math import floor, pi, sin

# A label is a dictionary site -> (X-bit, Z-bit). Overall Pauli sign is omitted.
def clean(v):
    return {j: p for j, p in v.items() if p != (0, 0)}


def canonical(v):
    v = clean(v)
    shift = 2 * (min(v) // 2)
    return tuple(sorted((j - shift, *p) for j, p in v.items()))


def unpack(key):
    return {j: (x, z) for j, x, z in key}


def width(v):
    return max(v) - min(v) + 1


def cz(v, parity=None):
    x = {j for j, (a, b) in v.items() if a}
    z = {j for j, (a, b) in v.items() if b}
    for j in x:
        for k in (j - 1, j + 1):
            if parity is None or min(j, k) % 2 == parity:
                z.symmetric_difference_update({k})
    return {j: (int(j in x), int(j in z)) for j in x | z}


def rotate(v):
    return clean({j: (x ^ z, x) for j, (x, z) in v.items()})


def f(v):
    return rotate(cz(v))


def even_cz(v):
    return cz(v, 0)


def conjugated_f2(v):
    return even_cz(f(f(even_cz(v))))


def gate_layer(v, parity):
    return cz(rotate(cz(v, parity)), parity)


def brickwork(v):
    # Each layer's rotations are global since the bonds form a perfect matching.
    return gate_layer(gate_layer(v, 1), 0)


def labels(length):
    for left in (0, 1):
        if length == 1:
            for p in ((1, 0), (0, 1), (1, 1)):
                yield {left: p}
            continue
        for row in product(((0, 0), (1, 0), (0, 1), (1, 1)), repeat=length):
            if row[0] != (0, 0) and row[-1] != (0, 0):
                yield {left + j: p for j, p in enumerate(row) if p != (0, 0)}


def main():
    total = 0
    print('Binary Clifford checks use exact F_2 arithmetic; Pauli signs do not affect support.')
    for limit in range(1, 7):
        all_labels = [v for length in range(1, limit + 1) for v in labels(length)]
        max_separation = floor((limit + 2) / 2)
        longest_run = 0
        returns = 0
        for v in all_labels:
            assert brickwork(v) == conjugated_f2(v)
            w = v
            run = 1
            first_exit = False
            for n in range(1, max_separation + 2):
                w = brickwork(w)
                if width(w) <= limit:
                    assert n <= max_separation
                    returns += 1
                    if not first_exit:
                        run += 1
                else:
                    first_exit = True
            longest_run = max(longest_run, run)
            total += 1
        bound = 2 * sin(pi / (2 * (max_separation + 2)))
        print(f'L={limit} labels={len(all_labels)} admissible_returns={returns} '
              f'longest_consecutive_run={longest_run} residual_bound={bound:.12f}')
    print(f'PASS: {total} labels checked across L=1..6')
    print('No finite computation here establishes the theorem for arbitrary L or arbitrary gates.')


if __name__ == '__main__':
    main()
