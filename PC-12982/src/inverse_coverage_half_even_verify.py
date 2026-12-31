#!/usr/bin/env python3
"""Independently check the half-even witness using the existing interval verifier."""
import csv
from decimal import Decimal
from fractions import Fraction
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "prior_verify", "src/inverse_coverage_integer_verify.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
iv = prior.iv
cutoff = Fraction(28258516533425, 548120052069161)
midpoint = Fraction(1445183512261923376876743961,
                    28031693249479611059522156860)

with open("results/calibration_audit_terra_witness.csv", encoding="utf-8", newline="") as f:
    source = {r["code"]: r for r in csv.DictReader(f)
              if r["control_year"] == r["graph_year"] == "2010"}
with open("results/inverse_coverage_integer/half_even_witness.csv",
          encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(source) == len(rows) == len({r["code"] for r in rows}) == 99

xs = [iv.ln(iv.mpf(r["N"])) for r in rows]
areas = [iv.ln(iv.mpf(source[r["code"]]["area2019"])) for r in rows]
y_at = [iv.ln(iv.mpf(r["T_at"]) / int(r["N"])) for r in rows]
slope_at, xc, ac, xx, xa, determinant = prior.coefficient(xs, areas, y_at)
ys_before = [iv.ln(iv.mpf(r["T_before"]) / int(r["N"])) for r in rows]
ys_negative = [iv.ln(iv.mpf(r["T_same_L_negative"]) / int(r["N"])) for r in rows]
slope_before = prior.coefficient(xs, areas, ys_before)[0]
slope_negative = prior.coefficient(xs, areas, ys_negative)[0]
assert slope_before.b < 0 and slope_at.a > 0 and slope_negative.b < 0

jumps = []
changed = []
slacks = []
for index, r in enumerate(rows):
    original = source[r["code"]]
    n, u, sample = int(r["N"]), int(r["U"]), int(r["L"])
    assert r["N"] == original["n_graph"] == original["n_control"]
    assert r["U"] == original["u"] and r["W"] == original["w"]
    assert r["city"] == original["city"]
    cents = int(Decimal(original["w"]) * 100)
    low_edge = Fraction(u * (2 * cents - 1), 200)
    high_edge = Fraction(u * (2 * cents + 1), 200)
    low_closed, high_closed = prior.ceiling(low_edge), prior.floor(high_edge)
    low_even = low_closed + int(low_edge.denominator == 1 and cents % 2 == 1)
    high_even = high_closed - int(high_edge.denominator == 1 and cents % 2 == 1)
    low_up = low_closed
    high_up = high_closed - int(high_edge.denominator == 1)
    assert (low_even, high_even) == (low_up, high_up)
    assert (low_even, high_even) == (int(r["half_even_L_lower"]), int(r["half_even_L_upper"]))
    assert (low_up, high_up) == (int(r["half_up_L_lower"]), int(r["half_up_L_upper"]))
    weight = xx * ac[index] - xa * xc[index]
    assert weight.a > 0 or weight.b < 0
    positive = weight.a > 0
    assert sample == (high_even if positive else low_even)
    scale = Fraction(n * (n - 1) * sample, u * (u - 1))
    old, new, neg = (int(r[key]) for key in ("T_before", "T_at", "T_same_L_negative"))
    assert old == (prior.floor(scale * (1 + midpoint)) if positive
                   else prior.ceiling(scale * (1 - midpoint)))
    assert new == (prior.floor(scale * (1 + cutoff)) if positive
                   else prior.ceiling(scale * (1 - cutoff)))
    assert neg == (prior.ceiling(scale * (1 - cutoff)) if positive
                   else prior.floor(scale * (1 + cutoff)))
    following = (Fraction(old + 1, 1) / scale - 1 if positive
                 else 1 - Fraction(old - 1, 1) / scale)
    assert following == Fraction(r["next_jump"]) and following >= cutoff
    jumps.append(following)
    if old != new:
        changed.append((r["city"], old, new))
        assert abs(new - old) == 1 and following == cutoff
    available = (n - u) * (n - u - 1) - (n - 2 * u)
    for total in (old, new, neg):
        assert abs(Fraction(total, 1) / scale - 1) <= cutoff
        assert n >= 2 * u and 0 <= total - sample - n <= available
        slacks.append((n - 2 * u, total - sample - n,
                       available - (total - sample - n)))
assert min(jumps) == cutoff
assert changed == [("ribeirao preto", 32456884, 32456885)]
print("Existing 90-digit covariance verifier with independently checked rational endpoints")
print("Previous plateau:", slope_before)
print("At threshold:", slope_at)
print("Same sample, negative:", slope_negative)
print("Exact threshold:", cutoff)
print("Changed city:", changed)
print("99 sample intervals, 99 next jumps, 297 graph capacities passed")
print("Minimum capacities:", *(min(s[i] for s in slacks) for i in range(3)))
