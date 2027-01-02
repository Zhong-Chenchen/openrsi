#!/usr/bin/env python3
"""Exact gate comparison and finite-length orbit diagnostics."""
import argparse
import importlib.util
from math import pi, sin
from pathlib import Path

spec = importlib.util.spec_from_file_location('clifford_check', Path(__file__).with_name('check.py'))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
brickwork, canonical, labels, width = check.brickwork, check.canonical, check.labels, check.width


def multiply(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def adjoint(a):
    return [[a[j][i].conjugate() for j in range(len(a))] for i in range(len(a[0]))]


def tensor(a, b):
    return [[a[i][j] * b[k][l] for j in range(len(a[0])) for l in range(len(b[0]))]
            for i in range(len(a)) for k in range(len(b))]


def gate_comparison():
    # H0=sqrt(2) H. All entries below are Gaussian integers.
    h = [[1, 1], [1, -1]]
    s = [[1, 0], [0, 1j]]
    c = [[int(i == j) * (-1 if i == 3 else 1) for j in range(4)] for i in range(4)]
    swap = [[int(j == (0, 2, 1, 3)[i]) for j in range(4)] for i in range(4)]
    v = h
    for factor in (s, s, h, s, h):
        v = multiply(v, factor)
    r = multiply(h, s)
    g = multiply(multiply(c, tensor(r, r)), c)
    reference = multiply(multiply(swap, c), tensor(h, h))
    v2 = tensor(v, v)
    conjugated = multiply(multiply(v2, g), adjoint(v2))
    assert conjugated == [[-64j * entry for entry in row] for row in reference]
    print('PASS exact Gaussian-integer identity: (V tensor V) G (V tensor V)^dagger = -i G_*')
    print('V = H S S H S H, S = diag(1,i)')


def finite_diagnostic(limit):
    vertices = {canonical(v): v for length in range(1, limit + 1) for v in labels(length)}
    successor = {}
    predecessors = set()
    last_return = 0
    bound = (limit + 1) // 2
    for key, vector in vertices.items():
        evolved = vector
        for step in range(1, bound + 2):
            evolved = brickwork(evolved)
            if width(evolved) <= limit:
                assert step <= bound
                last_return = max(last_return, step)
                if step == 1:
                    target = canonical(evolved)
                    assert target in vertices and target not in predecessors
                    successor[key] = target
                    predecessors.add(target)
    lengths = []
    for start in vertices.keys() - predecessors:
        node = start
        count = 1
        while node in successor:
            node = successor[node]
            count += 1
        lengths.append(count)
    assert sum(lengths) == len(vertices)
    longest = max(lengths)
    residual = 2 * sin(pi / (2 * (longest + 1)))
    print(f'L={limit} classes={len(vertices)} last_return={last_return} '
          f'longest_run={longest} exact_residual={residual:.12f}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-length', type=int, default=6)
    args = parser.parse_args()
    if args.max_length < 1:
        parser.error('--max-length must be positive')
    gate_comparison()
    for limit in range(1, args.max_length + 1):
        finite_diagnostic(limit)
    print('Finite enumeration only. The all-L statements use the accompanying proof.')


if __name__ == '__main__':
    main()
