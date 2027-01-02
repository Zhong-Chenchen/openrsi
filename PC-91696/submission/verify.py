#!/usr/bin/env python3
"""Exact finite-field checks and numerical sanity checks for the analytic bounds."""
import cmath
import math
import random

P = 11
MOD = 23
ROOT = 2


def rank_mod(rows):
    rows = [[v % MOD for v in row] for row in rows]
    rank = 0
    for col in range(len(rows[0])):
        pivot = next((r for r in range(rank, len(rows)) if rows[r][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        inv = pow(rows[rank][col], -1, MOD)
        rows[rank] = [(v * inv) % MOD for v in rows[rank]]
        for row in rows[rank + 1:]:
            factor = row[col]
            if factor:
                for c in range(col, len(row)):
                    row[c] = (row[c] - factor * rows[rank][c]) % MOD
        rank += 1
        if rank == len(rows):
            break
    return rank


def baseline():
    # Difference of chirps is a nonconstant linear or quadratic polynomial.
    for a in range(P):
        for b in range(P):
            counts = [0] * P
            for x in range(P):
                for y in range(P):
                    counts[(a * (x*x - y*y) + b * (x-y)) % P] += 1
            if a == b == 0:
                assert counts == [P * P] + [0] * (P-1)
            elif a == 0:
                assert counts == [P] * P
            else:
                assert counts == [2 * P - 1] + [P - 1] * (P-1)
    print('Baseline exact cyclotomic counts: 121 coefficient pairs PASS')


def jacobians():
    assert pow(ROOT, P, MOD) == 1 and ROOT != 1
    matrix = []
    for x in range(P):
        for y in range(P):
            if x == y:
                continue
            matrix.append([((int(r == x) - int(r == y)) * pow(ROOT, ((x-y)*c) % P)) % MOD
                           for r in range(1, P) for c in range(1, P)])
    r = rank_mod(matrix)
    assert r == 100
    print('Dephased Fourier Jacobian rank over F_23: 100/100')
    ranks = []
    for a in range(1, P):
        mat = []
        for k in range(1, P):
            row = []
            for j in range(1, P):
                value = 0
                for x in range(P):
                    value += pow(ROOT, (2*a*k*x) % P) * (int((x+k) % P == j) - int(x == j))
                row.append(value)
            mat.append(row)
        ranks.append(rank_mod(mat))
    assert ranks == [10] * 10
    print('Chirp autocorrelation Jacobian ranks over F_23:', ranks)


def numerical_checks():
    rng = random.Random(91696)
    z = cmath.exp(2j * math.pi / P)
    s = math.sin(math.pi / P)
    min_h = float('inf')
    min_c = float('inf')
    max_h_remainder = 0.0
    max_c_remainder = 0.0
    for trial in range(200):
        r = [[0.0 if x == 0 or j == 0 else rng.uniform(-0.02, 0.02)
              for j in range(P)] for x in range(P)]
        norm = math.sqrt(sum(v*v for row in r for v in row))
        linear = []
        remainder = []
        for x in range(P):
            for y in range(P):
                if x == y:
                    continue
                diffs = [r[x][j] - r[y][j] for j in range(P)]
                linear.append(sum(z**((x-y)*j) * (1j*diffs[j]) for j in range(P)))
                remainder.append(sum(z**((x-y)*j) * (cmath.exp(1j*diffs[j])-1-1j*diffs[j]) for j in range(P)))
        min_h = min(min_h, math.sqrt(sum(abs(v)**2 for v in linear)) / norm)
        max_h_remainder = max(max_h_remainder, math.sqrt(sum(abs(v)**2 for v in remainder)) / norm**2)
        t = [rng.uniform(-0.02, 0.02) for _ in range(P)]
        mean = sum(t) / P
        t = [v-mean for v in t]
        norm = math.sqrt(sum(v*v for v in t))
        a = 1 + trial % 10
        linear = []
        remainder = []
        for k in range(1, P):
            diffs = [t[(x+k)%P]-t[x] for x in range(P)]
            linear.append(sum(z**(2*a*k*x) * (1j*diffs[x]) for x in range(P)))
            remainder.append(sum(z**(2*a*k*x) * (cmath.exp(1j*diffs[x])-1-1j*diffs[x]) for x in range(P)))
        min_c = min(min_c, math.sqrt(sum(abs(v)**2 for v in linear)) / norm)
        max_c_remainder = max(max_c_remainder, math.sqrt(sum(abs(v)**2 for v in remainder)) / norm**2)
    assert min_h >= 2*s/math.sqrt(P) and min_c >= 2*math.sqrt(P)*s
    assert max_h_remainder <= P and max_c_remainder <= P
    print('Deterministic numerical sanity checks: 200 seed=91696 PASS')
    print(f'Fourier min linear/norm={min_h:.6f} (bound {2*s/math.sqrt(P):.6f}); max remainder/norm^2={max_h_remainder:.6f} (bound 11)')
    print(f'Chirp min linear/norm={min_c:.6f} (bound {2*math.sqrt(P)*s:.6f}); max remainder/norm^2={max_c_remainder:.6f} (bound 11)')
    assert 1/122 < 2*s/(P*math.sqrt(P)) and 1/11 < 2*s/math.sqrt(P)
    print('Claimed radii: 1/122 and 1/11 PASS')
    # Controls detect a wrong primitive root and an added zero Jacobian column.
    is_primitive = lambda candidate: candidate != 1 and pow(candidate, P, MOD) == 1
    assert is_primitive(ROOT) and not is_primitive(1)
    assert rank_mod([[1, 0], [0, 0]]) < 2
    print('Negative controls: trivial root and singular Jacobian rejected PASS')


if __name__ == '__main__':
    baseline()
    jacobians()
    numerical_checks()
    print('PASS: local checks only; this is not an official checker or global classification')
