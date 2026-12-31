"""Exact tagged-corner recursion. Histories preceding a marked cell are integrated out."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from math import comb
import json
import sys


def children(shape):
    return tuple(y for y, x in enumerate(shape)
                 if x < (shape[y-1] if y else len(shape)))


def add(shape, y):
    return shape[:y] + (shape[y] + 1,) + shape[y+1:]


def run(n):
    @lru_cache(None)
    def race(shape, row):
        if row == n and shape[row] == n:
            return {"": Fraction(1)}
        choices = children(shape)
        sums = defaultdict(Fraction)
        for y in choices:
            nxt = add(shape, y)
            if y != row:
                branches = [("", row)]
            else:
                branches = [("E" if z == y else "N", z) for z in children(nxt)
                            if z == y or z not in choices]
            for letter, mark in branches:
                for suffix, mass in race(nxt, mark).items():
                    sums[letter+suffix] += mass
        return {word: q/len(choices) for word, q in sums.items()}

    dist = race((0,) * (n+1), 0)
    assert len(dist) == comb(2*n, n) and sum(dist.values()) == 1
    assert all(q == dist[path[::-1]] == dist[path.translate(str.maketrans('EN','NE'))]
               for path, q in dist.items())
    leaders = sorted(dist.items(), key=lambda entry: -entry[1])
    print(n, race.cache_info(), "top probabilities",
          [(w, float(p)) for w,p in leaders[:7]], flush=True)
    with open(f"results/all-{n}.json", "w") as out:
        json.dump({s: str(v) for s,v in sorted(dist.items())}, out, indent=1)
        print(file=out)
    race.cache_clear()


if __name__ == "__main__":
    for size in map(int, sys.argv[1:]):
        run(size)
