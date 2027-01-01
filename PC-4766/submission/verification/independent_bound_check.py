"""Independent inclusion-exclusion and finite-enumeration checks.

Run from the study root: python -B verification/independent_bound_check.py
Uses only the Python standard library; no network or external data are needed.
The Monte Carlo seed and repetition count are fixed for exact replay.
"""

from fractions import Fraction
from itertools import product
from math import comb, sqrt
from random import Random
import json
import platform


def numerator_intersection(n, k, m):
    """Weighted ordered draws in which m specified cap counts each reach k.

    A draw has five equally likely symbols: one per marked cap and 5-m other
    symbols. All factorial/binomial operations are integer-valued.
    """
    def visit(left, caps_left):
        if caps_left == 0:
            return (5-m)**left
        return sum(comb(left, count)*visit(left-count, caps_left-1)
                   for count in range(k, left+1))
    return visit(n, m)


def union_exact(n, k):
    intersections = [numerator_intersection(n, k, m) for m in (1, 2, 3)]
    numerator = 3*intersections[0]-3*intersections[1]+intersections[2]
    return Fraction(numerator, 5**n), intersections


def brute_small(n, k):
    """Literally enumerate all labelled outcomes (two symbols mean outside)."""
    hits = 0
    for draws in product(range(5), repeat=n):
        counts = [draws.count(i) for i in range(3)]
        hits += max(counts) >= k
    return Fraction(hits, 5**n)


def mc(n, k, repetitions, seed):
    rng = Random(seed)
    hits = 0
    for _ in range(repetitions):
        counts = [0, 0, 0]
        for _ in range(n):
            category = rng.randrange(5)
            if category < 3:
                counts[category] += 1
        hits += max(counts) >= k
    p = hits/repetitions
    se = sqrt(p*(1-p)/repetitions)
    return {"seed": seed, "repetitions": repetitions, "hits": hits,
            "p": p, "se": se}


def main():
    print(json.dumps({"python": platform.python_version(),
                      "calculation": "inclusion-exclusion of marked cap events"}))
    for n in range(1, 8):
        for k in range(1, n+1):
            exact, _ = union_exact(n, k)
            assert exact == brute_small(n, k), (n, k)
    print(json.dumps({"small_exact_enumeration": "PASS", "n_range": [1, 7],
                      "k_range": "1 through n", "individual_outcome_symbols": 5}))
    for k in (19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32):
        exact, intersections = union_exact(64, k)
        print(json.dumps({"n": 64, "k": k, "intersection_numerators": intersections,
                          "denominator": 5**64, "bound_fraction": str(exact),
                          "bound_decimal": float(exact)}))
    # Independent explicit categorical draws rather than multinomial sampling.
    result = mc(64, 19, 100000, 47662027)
    expected = float(union_exact(64, 19)[0])
    result["difference_in_mc_standard_errors"] = (result["p"]-expected)/result["se"]
    assert abs(result["difference_in_mc_standard_errors"]) < 5
    print(json.dumps({"monte_carlo": result}))


if __name__ == "__main__":
    main()
