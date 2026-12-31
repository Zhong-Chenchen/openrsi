"""Independent exact checks using column heights and forward survival of paths.

The fixed-path test integrates growth histories in chronological order.  The
separate Bellman calculation uses exact Fractions and no fixed-point rounding.
Neither calls growth.py or certify.cpp.
"""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
import json
import sys


@lru_cache(None)
def boundary(height, rows):
    return tuple((x, h) for x, h in enumerate(height)
                 if h < rows and (x == 0 or h < height[x - 1]))


def add_cell(height, x):
    return height[:x] + (height[x] + 1,) + height[x + 1:]


def path_word(m, n, north_indices):
    return "".join("N" if i in north_indices else "E" for i in range(m+n))


def path_probability(m, n, word):
    """A forward sum over unmarked column ideals for a fixed path.

    Each time a path vertex is filled, the *other* predecessor of its next
    vertex must already have been filled. This is precisely the condition
    that the last-passage geodesic uses the designated path edge.
    """
    x = y = 0
    required = {}
    for step in word:
        if step == "E":
            required[(x, y)] = (x+1, y-1) if y else None
            x += 1
        else:
            required[(x, y)] = (x-1, y+1) if x else None
            y += 1
    assert (x, y) == (m, n)
    distribution = {(0,) * (m+1): Fraction(1)}
    for _ in range((m+1)*(n+1)):
        nxt = defaultdict(Fraction)
        for shape, mass in distribution.items():
            available = boundary(shape, n+1)
            for x, y in available:
                other = required.get((x, y))
                if other is not None and shape[other[0]] <= other[1]:
                    continue
                nxt[add_cell(shape, x)] += mass / len(available)
        distribution = nxt
    assert all(shape == (n+1,)*(m+1) for shape in distribution)
    return sum(distribution.values(), Fraction())


def fixed_paths(maximum):
    for n in range(1, maximum+1):
        reference = json.loads(Path(f"results/all-{n}.json").read_text())
        for indices in combinations(range(2*n), n):
            word = path_word(n, n, frozenset(indices))
            exact = path_probability(n, n, word)
            assert exact == Fraction(reference[word]), (n, word, exact, reference[word])
        print(f"square n={n}: all {comb(2*n,n)} path probabilities match", flush=True)


def bellman(n, width=None):
    """Three exact rational values in a different coordinate representation."""
    if width is None:
        width = n
    @lru_cache(None)
    def value(shape, mark_x):
        y = shape[mark_x]
        if (mark_x, y) == (width, n):
            return Fraction(1), Fraction(1), Fraction(0)
        active = boundary(shape, n+1)
        sums = [Fraction(0), Fraction(0), Fraction(0)]
        for x, row in active:
            after = add_cell(shape, x)
            if x != mark_x:
                item = value(after, mark_x)
            else:
                new_active = set(boundary(after, n+1))
                zero = (Fraction(0),) * 3
                e = value(after, x+1) if (x+1, row) in new_active else zero
                north = value(after, x) if (x, row+1) in new_active else zero
                adaptive = max(e[0], north[0])
                corner = e[1] if x < width else north[1]
                other = (e[2] if (x, row) == (0, 0) else max(e[2], north[0])) if x < width else Fraction(0)
                item = adaptive, corner, other
            for j in range(3):
                sums[j] += item[j]
        return tuple(q/len(active) for q in sums)

    result = value((0,)*(width+1), 0)
    count = value.cache_info().currsize
    value.cache_clear()
    return result, count


def exact_bellman(maximum):
    rows = {}
    for line in Path("results/certificate.txt").read_text().splitlines()[1:]:
        parts = line.split()
        if len(parts) == 8:
            rows[int(parts[0])] = list(map(int, parts[1:7]))
    for n in range(1, maximum+1):
        (adaptive, corner, other), states = bellman(n)
        _, marked, scale, lower, other_upper, adaptive_upper = rows[n]
        assert states == marked, (n, states, marked)
        assert Fraction(lower,scale) <= corner <= adaptive <= Fraction(adaptive_upper,scale)
        assert other <= Fraction(other_upper,scale) < Fraction(lower,scale)
        exact_corner = Fraction(json.loads(Path(f"results/all-{n}.json").read_text())["E"*n+"N"*n])
        assert corner == exact_corner
        print(f"n={n} states={states} corner={corner} other_adaptive={other} all_adaptive={adaptive}", flush=True)
        print(f"n={n} exact rationals lie in independent integer bounds: PASS", flush=True)


def two_column(maximum):
    q = [Fraction(comb(2*j,j), 4**j) for j in range(maximum+1)]
    for n in range(1, maximum+1):
        probabilities = []
        for s in range(n+1):
            p = path_probability(1, n, "N"*s + "E" + "N"*(n-s))
            assert p == q[s]*q[n-s], (n,s,p,q[s]*q[n-s])
            probabilities.append(p)
        assert sum(probabilities) == 1
        assert all(p < q[n] for p in probabilities[1:-1])
        print(f"width=1 height={n}: corner={q[n]}, {n+1} exact probabilities and strict interior comparisons PASS", flush=True)


if __name__ == "__main__":
    mode, maximum = sys.argv[1], int(sys.argv[2])
    {"paths": fixed_paths, "bellman": exact_bellman, "two-column": two_column}[mode](maximum)
