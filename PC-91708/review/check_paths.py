#!/usr/bin/env python3
"""Independent exhaustive checks for corner geodesic bookkeeping."""
from collections import Counter, defaultdict
from fractions import Fraction

E = Fraction(5, 8)
D = ((1, 0), (0, 1), (-1, 0), (0, -1))
P = (1 + E) / 4
Q = 1 - E / 4


def plus(a, b):
    return a[0] + b[0], a[1] + b[1]


def axis(a):
    return 0 if a[0] else 1


def paths(n):
    points = [(0, 0), (1, 0)]
    used = set(points)
    def visit():
        if len(points) == n + 1:
            yield tuple(points)
            return
        for d in D:
            q = plus(points[-1], d)
            if q not in used:
                used.add(q)
                points.append(q)
                yield from visit()
                points.pop()
                used.remove(q)
    yield from visit()


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def inspect(path, widths):
    n = len(path) - 1
    steps = [sub(path[i + 1], path[i]) for i in range(n)]
    location = {p: i for i, p in enumerate(path)}
    chords = {(i, j) for i in range(n) for j in range(i + 3, n + 1)
              if sum(map(abs, sub(path[j], path[i]))) == 1
              and axis(sub(path[j], path[i])) != axis(steps[i])}
    charges = Counter()
    turns = []
    groups = defaultdict(list)
    for i in range(n - 1):
        if axis(steps[i]) != 0 or axis(steps[i + 1]) != 1:
            continue
        y = plus(path[i], steps[i + 1])
        j = location.get(y)
        if j is None:
            groups[y].append((i, steps[i + 1], path[i + 2]))
            turns.append((i, None))
            continue
        if j > i:
            chord = i, j
        else:
            chord = (j, i if axis(steps[j]) == 0 else i + 2)
        assert chord in chords, (path, i, j, chord, chords)
        charges[chord] += 1
        turns.append((i, chord))
    assert max(charges.values(), default=0) <= 2, (path, charges)
    assert all(len(g) <= 2 and len({a[2] for a in g}) == len(g) for g in groups.values())

    # Compute independently the local contributions used by paths.cpp, and
    # compare with set-based chords and their assigned cancellations.
    for width in widths:
        if n < width:
            continue
        limit = width - 2
        for k in range(n - width + 1):
            points = [sub(path[k + i], path[k]) for i in range(width + 1)]
            localsteps = steps[k:k + width]
            m_expected = sum(i == k and j - i <= limit for i, j in chords)
            c_expected = sum(a == k and b - a <= limit for _, ch in turns if ch
                             for a, b in [ch])
            t_expected = sum(i == k for i, _ in turns)
            m_cpp = sum(abs(points[j][0]) + abs(points[j][1]) == 1 and
                        axis(points[j]) != axis(localsteps[0])
                        for j in range(3, limit + 1, 2))
            exponent = int(axis(localsteps[0]) == 0 and axis(localsteps[1]) == 1)
            if exponent:
                exponent -= sum(points[j] == localsteps[1]
                                for j in range(3, limit + 1, 2))
            for i in range(1, limit + 1, 2):
                if axis(localsteps[i]) != 0 or axis(localsteps[i + 1]) != 1:
                    continue
                if plus(points[i], localsteps[i + 1]) != (0, 0):
                    continue
                endpoint = i if axis(localsteps[0]) == 0 else i + 2
                if endpoint <= limit:
                    exponent -= 1
            assert (m_cpp, exponent) == (m_expected, t_expected - c_expected), (
                path, width, k, (m_cpp, exponent), (m_expected, t_expected, c_expected))
    return chords, charges, turns, groups, steps


def probability(path, info):
    chords, _, turns, groups, steps = info
    n = len(steps)
    # Local arrow subsets and exact probabilities under the corner law.
    states = [(frozenset((d,)), (1 - E) / 4) for d in D]
    states += [(frozenset((D[i], D[(i + j) % 4])), E / 8)
               for i in range(4) for j in (1, 3)]
    at = {}
    for i in range(n):
        forbidden = {sub(path[j], path[i]) for a, j in chords if a == i}
        valid = [(arrows, prob) for arrows, prob in states
                 if steps[i] in arrows and not forbidden.intersection(arrows)]
        weight = sum(prob for _, prob in valid)
        if weight == 0:
            return
        at[i] = valid, weight
    exact = Fraction(1)
    for _, weight in at.values():
        exact *= weight
    for group in groups.values():
        factor = Fraction(0)
        for arrows, prob in states:
            f = Fraction(1)
            for i, first, target in group:
                if sub(target, plus(path[i], first)) in arrows:
                    valid, weight = at[i]
                    f *= sum(p for dirs, p in valid if first not in dirs) / weight
            factor += prob * f
        exact *= factor
    bound = Fraction(1)
    for i in range(n):
        bound *= P - E / 4 * sum(a == i for a, _ in chords)
    bound *= Q ** len([1 for _, chord in turns if chord is None])
    assert exact <= bound, (path, exact, bound)


def main():
    for n in range(3, 13):
        count = max_charge = max_group = collided = 0
        for path in paths(n):
            info = inspect(path, range(5, min(n, 9) + 1))
            chords, charges, turns, groups, _ = info
            count += 1
            max_charge = max(max_charge, max(charges.values(), default=0))
            max_group = max(max_group, max(map(len, groups.values()), default=0))
            collided += sum(ch is not None for _, ch in turns)
            if n <= 9:
                probability(path, info)
        print(f'n={n} paths={count} collision_turns={collided} '
              f'max_charge={max_charge} max_shared_midpoint={max_group} '
              f'windows=5..{min(n,9)} exact_probability={n <= 9}', flush=True)
    print('PASS all assertions')


if __name__ == '__main__':
    main()
