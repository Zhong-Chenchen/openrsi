#!/usr/bin/env python3
"""Small, independent arithmetic and quantifier checks on retained witnesses."""

import csv
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path


ROOT = Path.cwd()
PRIMARY_FACTOR = Fraction(59478035694, 58322711287)
UNIVERSAL_FACTOR = Fraction(8945234229, 8753540587)
MONOTONE_FACTOR = Fraction(844659705, 644246098)


def ceiling(numerator, denominator):
    return -(-numerator // denominator)


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def weights(rows):
    log_n = [Decimal(row["n_graph"]).ln() for row in rows]
    log_a = [Decimal(row["area2019"]).ln() for row in rows]
    nbar = sum(log_n) / len(rows)
    abar = sum(log_a) / len(rows)
    centered_n = [value - nbar for value in log_n]
    centered_a = [value - abar for value in log_a]
    coefficient = sum(x * y for x, y in zip(centered_n, centered_a)) / sum(
        x * x for x in centered_n
    )
    residual = [y - coefficient * x for x, y in zip(centered_n, centered_a)]
    denominator = sum(value * value for value in residual)
    return [value / denominator for value in residual]


def slope(rows, totals, h):
    return sum(
        weight * (Decimal(total) / int(row["n_graph"])).ln()
        for row, total, weight in zip(rows, totals, h)
    )


def maximal_total(row, sample, weight, factor):
    n = int(row["n_graph"])
    u = int(row["u"])
    p, q = factor.numerator, factor.denominator
    if weight > 0:
        return n * sample * p // (u * q)
    return ceiling(n * sample * q, u * p)


def check_completion(n, u, sample, total):
    outside = n - u
    extra = total - sample - n
    capacity = outside * (outside - 1) - (outside - u)
    assert n >= 2 * u and 0 <= extra <= capacity
    return 2 * ceiling(extra, outside) + 2


def histogram_possible_zeros(row, sample, mean_thousandths):
    u = int(row["u"])
    lower_h = ceiling(2000 * sample, 2 * mean_thousandths + 1)
    upper_h = 2000 * sample // (2 * mean_thousandths - 1)
    lower_h = max(1, lower_h)
    upper_h = min(u, upper_h)
    assert lower_h <= upper_h
    return u - upper_h, u - lower_h


def main():
    with localcontext() as context:
        context.prec = 80
        rows = [
            row for row in load_csv(ROOT / "results/calibration_audit_terra_witness.csv")
            if row["control_year"] == row["graph_year"] == "2010"
        ]
        assert len(rows) == 99
        h = weights(rows)
        assert all(weight != 0 for weight in h)
        favorable, adverse, baseline, at, negative = [], [], [], [], []
        jumps = []
        changed = []
        for row, weight in zip(rows, h):
            n, u = int(row["n_graph"]), int(row["u"])
            lo, hi = int(row["sample_lower"]), int(row["sample_upper"])
            fav = hi if weight > 0 else lo
            adv = lo if weight > 0 else hi
            assert fav == int(row["sample_favorable"])
            assert adv == int(row["sample_guarantee"])
            before, total = int(row["T_before"]), int(row["T_at"])
            assert total == maximal_total(row, fav, weight, PRIMARY_FACTOR)
            ratio = Fraction(total * u, n * fav)
            before_ratio = Fraction(before * u, n * fav)
            assert 1 / PRIMARY_FACTOR <= ratio <= PRIMARY_FACTOR
            assert 1 / PRIMARY_FACTOR <= before_ratio <= PRIMARY_FACTOR
            jump = (Fraction((before + 1) * u, n * fav) if weight > 0
                    else Fraction(n * fav, u * (before - 1)))
            jumps.append(jump)
            if before != total:
                changed.append((row["code"], row["city"], before, total))
            check_completion(n, u, fav, total)
            check_completion(n, u, fav, int(row["T_same_sample_negative"]))
            favorable.append(fav)
            adverse.append(adv)
            baseline.append(before)
            at.append(total)
            negative.append(int(row["T_same_sample_negative"]))
        assert min(jumps) == PRIMARY_FACTOR
        assert len(changed) == 1 and abs(changed[0][2] - changed[0][3]) == 1
        print("Primary exact factor:", PRIMARY_FACTOR)
        print("At-threshold changing city and totals:", changed)
        print("Before, at, same-sample negative coefficients:",
              slope(rows, baseline, h), slope(rows, at, h), slope(rows, negative, h))
        assert slope(rows, baseline, h) < 0 < slope(rows, at, h)
        assert slope(rows, negative, h) < 0

        adverse_at_primary = [maximal_total(row, sample, weight, PRIMARY_FACTOR)
                              for row, sample, weight in zip(rows, adverse, h)]
        for row, sample, total in zip(rows, adverse, adverse_at_primary):
            check_completion(int(row["n_graph"]), int(row["u"]), sample, total)
        adverse_slope = slope(rows, adverse_at_primary, h)
        print("At primary factor, maximum for adverse sample counts:", adverse_slope)
        assert adverse_slope < 0

        favorable_half_even = []
        changed_rounding = []
        for row, weight in zip(rows, h):
            u = int(row["u"])
            cents = int(Decimal(row["w"]) * 100)
            lower_numerator, upper_numerator = (2 * cents - 1) * u, (2 * cents + 1) * u
            closed = (ceiling(lower_numerator, 200), upper_numerator // 200)
            assert closed == (int(row["sample_lower"]), int(row["sample_upper"]))
            half_even = ((lower_numerator // 200 + 1, (upper_numerator - 1) // 200)
                         if cents % 2 else closed)
            if half_even != closed:
                changed_rounding.append((row["code"], closed, half_even))
            favorable_half_even.append(half_even[1] if weight > 0 else half_even[0])
        assert changed_rounding == [("5103403", (297816, 298428), (297816, 298427))]
        print("Closed versus half-even changed city and count endpoints:", changed_rounding)
        half_even_totals = [maximal_total(row, sample, weight, PRIMARY_FACTOR)
                            for row, sample, weight in zip(rows, favorable_half_even, h)]
        half_even_slope = slope(rows, half_even_totals, h)
        print("At primary factor, maximum under half-even rounding:", half_even_slope)
        assert half_even_slope < 0

        universal_at = []
        universal_before = []
        universal_jumps = []
        count_intervals_checked = 0
        smallest_capacity_slack = None
        for row, sample, weight in zip(rows, adverse, h):
            n, u = int(row["n_graph"]), int(row["u"])
            before = int(row["T_guarantee_before"])
            total = int(row["T_guarantee_at"])
            assert total == maximal_total(row, sample, weight, UNIVERSAL_FACTOR)
            ratio = Fraction(total * u, n * sample)
            assert 1 / UNIVERSAL_FACTOR <= ratio <= UNIVERSAL_FACTOR
            universal_jumps.append(Fraction((before + 1) * u, n * sample) if weight > 0
                                   else Fraction(n * sample, u * (before - 1)))
            check_completion(n, u, sample, total)
            universal_at.append(total)
            universal_before.append(before)
            previous_total = None
            previous_extra = None
            for candidate_sample in range(int(row["sample_lower"]),
                                          int(row["sample_upper"]) + 1):
                candidate_total = maximal_total(row, candidate_sample, weight, UNIVERSAL_FACTOR)
                p, q = UNIVERSAL_FACTOR.numerator, UNIVERSAL_FACTOR.denominator
                assert candidate_total * u * q <= n * candidate_sample * p
                assert candidate_total * u * p >= n * candidate_sample * q
                extra = candidate_total - candidate_sample - n
                outside = n - u
                slack = outside * (outside - 1) - (outside - u) - extra
                assert n >= 2 * u and extra >= 0 and slack >= 0
                if previous_total is not None:
                    assert candidate_total >= previous_total and extra >= previous_extra
                previous_total, previous_extra = candidate_total, extra
                smallest_capacity_slack = (slack if smallest_capacity_slack is None
                                           else min(smallest_capacity_slack, slack))
                count_intervals_checked += 1
        assert min(universal_jumps) == UNIVERSAL_FACTOR
        print("Universal exact factor:", UNIVERSAL_FACTOR)
        print("Universal adverse before, at coefficients:",
              slope(rows, universal_before, h), slope(rows, universal_at, h))
        print("Universal factor all-count interval checks, min capacity slack:",
              count_intervals_checked, smallest_capacity_slack)
        assert slope(rows, universal_before, h) < 0 < slope(rows, universal_at, h)

        monotone = load_csv(ROOT / "results/monotone_witness.csv")
        assert len(monotone) == len(rows)
        monotone_changed_samples = 0
        for old, row, favorable_sample in zip(rows, monotone, favorable):
            assert row["code"] == old["code"]
            assert row["n"] == old["n_graph"] and row["u"] == old["u"]
            sample = int(row["sample_edges"])
            assert int(old["sample_lower"]) <= sample <= int(old["sample_upper"])
            monotone_changed_samples += sample != favorable_sample
            assert Fraction(row["coverage"]) == Fraction(int(row["u"]) - 1,
                                                         int(row["n"]) - 1)
        print("Monotone sample counts different from primary favorable counts:",
              monotone_changed_samples)
        order = sorted(range(99), key=lambda i: Fraction(monotone[i]["coverage"]))
        assert len({row["coverage"] for row in monotone}) == 99
        prefixes, running = [], Decimal(0)
        for index in order[:-1]:
            running += h[index]
            prefixes.append(running)
        assert prefixes.index(max(prefixes)) == 85
        sample_slope = sum(weight * (Decimal(sample) / int(row["u"])).ln()
                           for row, sample, weight in zip(rows, favorable, h))
        lower = (-sample_slope / (2 * max(prefixes))).exp()
        assert Decimal("1.311057426235256266995101351875") < lower
        assert lower < Decimal("1.311057426235256266995101351876")
        print("Monotone continuous relaxation, optimum prefix:", lower, 86)
        factors = {}
        for kind in ("positive", "negative"):
            ratios, totals, outside_bounds = [], [], []
            for old, row in zip(rows, monotone):
                n, u, sample = int(row["n"]), int(row["u"]), int(row["sample_edges"])
                total = int(row[kind + "_edges"])
                ratio = Fraction(total * u, n * sample)
                assert ratio == Fraction(row[kind + "_factor"])
                assert 1 / MONOTONE_FACTOR <= ratio <= MONOTONE_FACTOR
                ratios.append(ratio)
                totals.append(total)
                outside_bounds.append(check_completion(n, u, sample, total))
            assert all(ratios[i] >= ratios[j] for i, j in zip(order, order[1:]))
            print("Monotone", kind, "slope, max outside incident bound:",
                  slope(rows, totals, h), max(outside_bounds))
            factors[kind] = ratios
        assert factors["positive"] != factors["negative"]
        assert max(max(r, 1 / r) for r in factors["positive"]) == MONOTONE_FACTOR

        for code, mean in [("1200401", 4040), ("3548500", 4968), ("3551009", 4642)]:
            row = next(row for row in rows if row["code"] == code)
            print("Histogram mean hypothetical zeros, city and favorable/adverse L:",
                  row["city"], histogram_possible_zeros(row, int(row["sample_favorable"]), mean),
                  histogram_possible_zeros(row, int(row["sample_guarantee"]), mean))

        # An illustrative histogram consistent with the reported Rio Branco
        # mean can rule out the favorable endpoint without claiming it is the
        # empirical histogram. Use the same closed rounding convention.
        rio = next(i for i, row in enumerate(rows) if row["code"] == "1200401")
        row = rows[rio]
        represented = int(row["u"]) - 700
        lower_l = max(int(row["sample_lower"]), ceiling((2 * 4040 - 1) * represented, 2000))
        upper_l = min(int(row["sample_upper"]), (2 * 4040 + 1) * represented // 2000)
        assert 0 < lower_l <= upper_l < favorable[rio]
        assert h[rio] > 0 and ceiling(upper_l, represented) <= 5
        conditional_totals = list(at)
        conditional_totals[rio] = maximal_total(row, upper_l, h[rio], PRIMARY_FACTOR)
        conditional_slope = slope(rows, conditional_totals, h)
        outside_bound = check_completion(int(row["n_graph"]), int(row["u"]),
                                         upper_l, conditional_totals[rio])
        # Cyclic shifts on the represented vertices give at most five
        # incoming and five outgoing sample arcs; the 700 other rows are zero.
        assert max(2 * ceiling(upper_l, represented) + 2, outside_bound) <= 22
        assert conditional_slope < 0
        print("Hypothetical Rio histogram z=700, compatible L interval and max slope:",
              (lower_l, upper_l), conditional_slope)

        # Boundary counterexample to the unqualified assertion in issue.md.
        # The sampled graph is already the entire strongly connected 2-vertex graph.
        u, n, sample = 2, 2, 2
        sources = sinks = 1
        claimed = sample + max((n - u) + max(sources, sinks), sources + sinks)
        actual = sample
        print("M=0 counterexample, (U,N,L), actual T, unqualified formula:",
              (u, n, sample), actual, claimed)
        assert actual == 2 and claimed == 4 and actual < claimed
        print("All checks passed. Decimal precision 80; integer/rational comparisons exact.")


if __name__ == "__main__":
    main()
