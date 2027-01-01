"""Exact arithmetic for the fixed-direction benchmark and a global-scan bound.

The published integer benchmark counts one hit per axis. Posterior probabilities
attached to uncertain axes require a separate measurement model.
"""
from fractions import Fraction
from math import comb
import json


def fixed(n, threshold):
    numerator = sum(comb(n, k) * 4**(n-k) for k in range(threshold, n+1))
    return Fraction(numerator, 5**n)


def by_complement(n, threshold):
    # Three disjoint caps of probability 1/5 each and one outside category.
    count = 0
    for i in range(min(n+1, threshold)):
        for j in range(min(n-i+1, threshold)):
            for k in range(min(n-i-j+1, threshold)):
                outside = n-i-j-k
                count += comb(n,i)*comb(n-i,j)*comb(n-i-j,k)*2**outside
    return 1-Fraction(count, 5**n)


def by_recursion(n, threshold):
    # A draw either lands outside (two colours) or increases one cap count.
    # Sort each state to combine permutations, retaining their multiplicities.
    alive = {(0, 0, 0): 1}
    for _ in range(n):
        updated = {}
        for state, ways in alive.items():
            updated[state] = updated.get(state, 0)+2*ways
            for i in range(3):
                counts = list(state)
                counts[i] += 1
                if counts[i] == threshold:
                    continue
                key = tuple(sorted(counts))
                updated[key] = updated.get(key, 0)+ways
        alive = updated
    return 1-Fraction(sum(alive.values()), 5**n)


def main():
    nominal = fixed(64,19)
    assert round(100*nominal,1) == Fraction(42,10)
    print(json.dumps({"n":64,"threshold":19,"fixed":str(nominal),"probability":float(nominal)}))
    for cut in (19,20,21,22):
        lower = by_complement(64,cut)
        assert lower == by_recursion(64,cut)
        assert fixed(64,cut) <= lower <= 3*fixed(64,cut)
        print(json.dumps({"threshold":cut,"fixed":float(fixed(64,cut)),
                          "global_lower_bound":float(lower),"exact_bound":str(lower)}))


if __name__ == "__main__":
    main()
