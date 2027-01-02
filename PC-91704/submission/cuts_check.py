#!/usr/bin/env python3
"""Finite quantile-cut and crossing checks. No stochastic limit is simulated."""
from itertools import product


def left_cut(masses, threshold):
    total = 0
    for i, mass in enumerate(masses):
        total += mass
        if total >= threshold:
            return i
    raise AssertionError("Threshold exceeds the available mass")


def quantile_checks():
    # Work in integer mass units with q=100. Reflect for the rightmost cut.
    q = 100
    delta = 4
    blocks = set()
    for offset in range(2, 6):
        for p in range(q + 1):
            masses = [0] * 10
            masses[offset:offset + 3] = [p, q, q - p]
            blocks.add(tuple(masses))
    transitions = changes = endpoints = 0
    for threshold in range(2 * q - 2 * delta, 2 * q - delta + 1):
        cuts = {x: left_cut(x, threshold) for x in blocks}
        for x, i in cuts.items():
            assert x[i] >= delta and x[i - 1] >= q - 2 * delta
            assert x[i + 1] <= 2 * delta
            endpoints += 1
            for y, j in cuts.items():
                if max(abs(xk - yk) for xk, yk in zip(x, y)) > 1:
                    continue
                assert abs(i - j) <= 1
                transitions += 1
                if j == i + 1:
                    assert x[i] == q and x[j] >= delta - 1
                    assert y[j] >= delta
                    changes += 1
    assert changes > 0
    print("q=100 delta=4, thresholds 192 through 196")
    print(f"Stationary cut tests: {endpoints}, close transitions: {transitions}")
    print(f"Inward changes with macroscopic sending and receiving sites: {changes}")


def return_checks():
    # Reproduce the finite central return test in positive-log.md.
    paths = checks = 0
    for length in range(11):
        for continuation in product((-1, 1), repeat=length):
            site = 0
            center = 2
            outward = {-1: 0, 1: 0}
            for step in (1, -1, -1, 1, *continuation):
                target = site + step
                if site == 0:
                    outward[target] += 1
                if target == 0:
                    own = outward[site]
                    if 2 * outward[-site] >= own:
                        assert center >= own + own // 2
                        checks += 1
                    center += 1
                site = target
            paths += 1
    assert (paths, checks) == (2047, 4563)
    print(f"Continuation paths: {paths}, qualified returns: {checks}")


if __name__ == "__main__":
    quantile_checks()
    return_checks()
    print("PASS: finite cut and central return checks")
