"""Reproduce marginal probabilities, the path-count argument and Chen's contour estimate."""
from collections import defaultdict
from fractions import Fraction as F


def arrows(model, epsilon):
    law = defaultdict(F)
    for first in range(4):
        law[1 << first] += (1 - epsilon) / 4
        turns = (2,) if model == "stick" else (1, -1)
        for delta in turns:
            second = (first + delta) % 4
            law[(1 << first) | (1 << second)] += epsilon / (4 * len(turns))
    return law


def local():
    for eps in (F(0), F(17, 25), F(23, 25), F(99, 100), F(1)):
        for rule in ("stick", "corner"):
            law = arrows(rule, eps)
            assert sum(law.values()) == 1
            p = (1 + eps) / 4
            for d in range(4):
                assert sum(v for k, v in law.items() if k & (1 << d)) == p
            if rule == "stick":
                delta = 1 - eps
                costs = [sum(v for k, v in law.items() if not k & subset)
                         for subset in (1, 5, 3, 7, 15)]
                assert costs == [F(1, 2)+delta/4, F(1, 2), delta/2, delta/4, 0]
    print("Both local arrow laws and Chen Table 1: PASS")
    print("Coupier et al. simulated marginal p = 0.42, 0.48 maps to epsilon =",
          *(4*p-1 for p in (F(42, 100), F(48, 100))))


def count_paths(limit):
    counts = [0] * (limit + 1)
    seen = {0j}

    def visit(x, length):
        counts[length] += 1
        if length < limit:
            for step in (1, -1, 1j, -1j):
                if x + step not in seen:
                    seen.add(x + step)
                    visit(x + step, length + 1)
                    seen.remove(x + step)
    visit(0j, 0)
    return counts


def chen():
    # Chen (9)-(12). Use a rational majorant of the one irrational entry.
    assert 3250**2 < 2*2299**2
    b1, b2, b3 = F(209, 250), F(13, 400), F(143, 1600)
    d = 1 - b1 - b2 - b3
    assert d > F(21, 500)
    series = (b1+4*b2+9*b3)/d + ((b1+2*b2+3*b3)/d)**2
    assert series < 820 and F(820, 2)/F(11, 2)**4 < F(9, 20)
    print("Chen at epsilon=99/100: weighted trace sum < 820, theta > 11/20")


if __name__ == "__main__":
    local()
    counts = count_paths(12)
    assert counts == [1, 4, 12, 36, 100, 284, 780, 2172, 5916, 16268, 44100, 120292, 324932]
    print("Self-avoiding path counts through length 12:", counts)
    mu_upper = F("2.679192495")
    print("Quoted connective-constant bound gives epsilon_c >=", 4 / mu_upper - 1)
    chen()
