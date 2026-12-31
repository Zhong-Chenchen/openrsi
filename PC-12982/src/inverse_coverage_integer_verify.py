#!/usr/bin/env python3
"""Independently verify the exact witness and both signs around its breakpoint."""

import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import mpmath as mp


DIRECTORY = Path("results/inverse_coverage_integer")
CUTOFF = Fraction(22831610843028, 442856756569375)
mp.iv.dps = 90
iv = mp.iv


def ceiling(value):
    return -(-value.numerator // value.denominator)


def floor(value):
    return value.numerator // value.denominator


def coefficient(xs, areas, ys):
    xmean, amean, ymean = iv.fsum(xs) / 99, iv.fsum(areas) / 99, iv.fsum(ys) / 99
    xc = [x - xmean for x in xs]
    ac = [area - amean for area in areas]
    yc = [y - ymean for y in ys]
    xx = iv.fsum(x * x for x in xc)
    aa = iv.fsum(a * a for a in ac)
    xa = iv.fsum(x * a for x, a in zip(xc, ac))
    xy = iv.fsum(x * y for x, y in zip(xc, yc))
    ay = iv.fsum(a * y for a, y in zip(ac, yc))
    determinant = xx * aa - xa * xa
    assert determinant.a > 0
    return (xx * ay - xa * xy) / determinant, xc, ac, xx, xa, determinant


def main():
    with open("results/calibration_audit_terra_witness.csv", encoding="utf-8", newline="") as handle:
        inputs = {
            row["code"]: row for row in csv.DictReader(handle)
            if row["control_year"] == row["graph_year"] == "2010"
        }
    with (DIRECTORY / "witness.csv").open(encoding="utf-8", newline="") as handle:
        witness = list(csv.DictReader(handle))
    assert len(inputs) == len(witness) == 99
    assert len({row["code"] for row in witness}) == 99

    xs = [iv.ln(iv.mpf(row["N"])) for row in witness]
    areas = [iv.ln(iv.mpf(row["area2019"])) for row in witness]
    before = [iv.ln(iv.mpf(row["T_before"]) / iv.mpf(row["N"])) for row in witness]
    at = [iv.ln(iv.mpf(row["T_at"]) / iv.mpf(row["N"])) for row in witness]
    negative = [iv.ln(iv.mpf(row["T_same_L_negative"]) / iv.mpf(row["N"])) for row in witness]
    before_beta, xc, ac, xx, xa, determinant = coefficient(xs, areas, before)
    at_beta = coefficient(xs, areas, at)[0]
    negative_beta = coefficient(xs, areas, negative)[0]
    assert before_beta.b < 0 and at_beta.a > 0 and negative_beta.b < 0
    baseline_logs = [
        iv.ln(iv.mpf(row["L"]) * (int(row["N"]) - 1)
              / (int(row["U"]) * (int(row["U"]) - 1)))
        for row in witness
    ]
    baseline_beta = coefficient(xs, areas, baseline_logs)[0]
    h = [(xx * a - xa * x) / determinant for x, a in zip(xc, ac)]
    magnitude = iv.fsum(weight if weight.a > 0 else -weight for weight in h)
    assert baseline_beta.b < 0 and magnitude.a > 0
    exp_term = iv.exp(-2 * baseline_beta / magnitude)
    continuous_cutoff = (exp_term - 1) / (exp_term + 1)
    cutoff_interval = iv.mpf(CUTOFF.numerator) / CUTOFF.denominator
    assert (cutoff_interval - continuous_cutoff).a > 0

    preceding = []
    next_jumps = []
    max_deviation = Fraction(0)
    minimum_slacks = []
    changed = []
    for index, row in enumerate(witness):
        original = inputs[row["code"]]
        n, u, sample = int(row["N"]), int(row["U"]), int(row["L"])
        t_before, t_at, t_neg = (int(row[name]) for name in ("T_before", "T_at", "T_same_L_negative"))
        assert row["N"] == original["n_graph"] == original["n_control"]
        assert row["U"] == original["u"] and row["area2019"] == original["area2019"]
        assert row["W"] == original["w"] and row["city"] == original["city"]
        cents = int(Decimal(original["w"]) * 100)
        low = ceiling(Fraction(u * (2 * cents - 1), 200))
        high = floor(Fraction(u * (2 * cents + 1), 200))
        assert (low, high) == (int(original["sample_lower"]), int(original["sample_upper"]))
        weight_numerator = xx * ac[index] - xa * xc[index]
        positive = weight_numerator.a > 0
        assert positive or weight_numerator.b < 0
        assert row["weight_sign"] == ("+" if positive else "-")
        assert sample == (high if positive else low)
        scale = Fraction(n * (n - 1) * sample, u * (u - 1))
        low_bound, high_bound = scale * (1 - CUTOFF), scale * (1 + CUTOFF)
        assert t_at == (floor(high_bound) if positive else ceiling(low_bound))
        assert t_neg == (ceiling(low_bound) if positive else floor(high_bound))

        following = (Fraction(t_before + 1, 1) / scale - 1 if positive
                     else 1 - Fraction(t_before - 1, 1) / scale)
        assert following == Fraction(row["next_jump"]) and following >= CUTOFF
        next_jumps.append(following)
        current = Fraction(t_at, 1) / scale - 1 if positive else 1 - Fraction(t_at, 1) / scale
        assert current <= CUTOFF
        if current < CUTOFF:
            preceding.append(current)
        if t_at != t_before:
            changed.append((row["city"], t_before, t_at))
            assert current == CUTOFF and abs(t_at - t_before) == 1

        for total in (t_before, t_at, t_neg):
            ratio = Fraction(total, 1) / scale
            assert abs(ratio - 1) <= CUTOFF
            max_deviation = max(max_deviation, abs(ratio - 1))
            assert n >= 2 * u and 0 <= total - sample - n
            available = (n - u) * (n - u - 1) - (n - 2 * u)
            assert total - sample - n <= available
            minimum_slacks.append((n - 2 * u, total - sample - n, available - (total - sample - n)))

    assert min(next_jumps) == max_deviation == CUTOFF
    previous_jump = max(preceding)
    midpoint = (previous_jump + CUTOFF) / 2
    for row in witness:
        n, u, sample = int(row["N"]), int(row["U"]), int(row["L"])
        scale = Fraction(n * (n - 1) * sample, u * (u - 1))
        expected = (floor(scale * (1 + midpoint)) if row["weight_sign"] == "+"
                    else ceiling(scale * (1 - midpoint)))
        assert expected == int(row["T_before"])

    print("Independent 90-digit interval verification, centered two-variable covariance formula")
    print("before =", before_beta)
    print("at =", at_beta)
    print("same L and arbitrary fixed sample topology, negative =", negative_beta)
    print("baseline coefficient =", baseline_beta)
    print("continuous threshold =", continuous_cutoff)
    print("integer minus continuous threshold =", cutoff_interval - continuous_cutoff)
    print("exact cutoff =", CUTOFF)
    print("previous endpoint jump =", previous_jump)
    print("exact midpoint in preceding plateau =", midpoint)
    print("next jump from preceding plateau =", min(next_jumps))
    print("changed rows =", changed)
    print("greatest exact absolute calibration deviation =", max_deviation)
    print("99 cities, all W endpoints, weight signs and 297 strong-graph capacities checked")
    print("minimum N-2U, T-L-N, unused outside capacity =", *(min(s[i] for s in minimum_slacks) for i in range(3)))


if __name__ == "__main__":
    main()
