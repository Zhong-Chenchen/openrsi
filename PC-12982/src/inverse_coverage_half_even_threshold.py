#!/usr/bin/env python3
"""Exact inverse-coverage threshold under decimal half-even and half-up rounding."""
import csv
import io
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import mpmath as mp

ROOT = Path("results/inverse_coverage_integer")
INPUT = Path("results/calibration_audit_terra_witness.csv")
mp.iv.dps = 90
iv = mp.iv


def floor(value):
    return value.numerator // value.denominator


def ceiling(value):
    return -(-value.numerator // value.denominator)


def rounded_cents(edges, users, mode):
    whole, remainder = divmod(100 * edges, users)
    if 2 * remainder > users:
        return whole + 1
    if 2 * remainder < users:
        return whole
    if mode == "half_up" or whole % 2:
        return whole + 1
    return whole


def endpoints(users, cents, mode):
    lower_boundary = Fraction(users * (2 * cents - 1), 200)
    upper_boundary = Fraction(users * (2 * cents + 1), 200)
    lower = ceiling(lower_boundary)
    upper = floor(upper_boundary)
    if lower_boundary.denominator == 1 and rounded_cents(lower, users, mode) != cents:
        lower += 1
    if upper_boundary.denominator == 1 and rounded_cents(upper, users, mode) != cents:
        upper -= 1
    assert lower <= upper
    assert rounded_cents(lower, users, mode) == cents
    assert rounded_cents(upper, users, mode) == cents
    assert rounded_cents(lower - 1, users, mode) != cents
    assert rounded_cents(upper + 1, users, mode) != cents
    return lower, upper


def regressors(rows):
    x = [iv.ln(iv.mpf(row["n_graph"])) for row in rows]
    a = [iv.ln(iv.mpf(row["area2019"])) for row in rows]
    xc = [value - iv.fsum(x) / len(x) for value in x]
    ac = [value - iv.fsum(a) / len(a) for value in a]
    xx = iv.fsum(value * value for value in xc)
    aa = iv.fsum(value * value for value in ac)
    xa = iv.fsum(one * two for one, two in zip(xc, ac))
    determinant = xx * aa - xa * xa
    assert determinant.a > 0
    h = [(xx * area - xa * population) / determinant
         for population, area in zip(xc, ac)]
    signs = []
    for weight in h:
        assert weight.a > 0 or weight.b < 0
        signs.append(weight.a > 0)
    return x, a, xc, ac, xx, xa, determinant, h, signs


def integer_totals(scales, signs, rho, maximize):
    totals = []
    for scale, positive in zip(scales, signs):
        if positive == maximize:
            totals.append(floor(scale * (1 + rho)))
        else:
            totals.append(ceiling(scale * (1 - rho)))
    return totals


def main():
    with INPUT.open(encoding="utf-8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle)
                if row["control_year"] == row["graph_year"] == "2010"]
    assert len(rows) == len({row["code"] for row in rows}) == 99

    records = []
    changed = []
    for row in rows:
        n, u = int(row["n_graph"]), int(row["u"])
        assert n == int(row["n_control"]) and 1 < u and 2 * u <= n
        cents_decimal = Decimal(row["w"]) * 100
        cents = int(cents_decimal)
        assert cents_decimal == cents and cents > 0
        closed = (ceiling(Fraction(u * (2 * cents - 1), 200)),
                  floor(Fraction(u * (2 * cents + 1), 200)))
        even = endpoints(u, cents, "half_even")
        half_up = endpoints(u, cents, "half_up")
        assert closed == (int(row["sample_lower"]), int(row["sample_upper"]))
        assert even == half_up
        assert 0 <= even[0] <= even[1] <= u * (u - 1)
        if even != closed:
            changed.append((row["city"], closed, even))
        records.append({"row": row, "n": n, "u": u, "closed": closed,
                        "even": even, "half_up": half_up})
    assert changed == [("cuiaba", (297816, 298428), (297816, 298427))]

    x, areas, xc, ac, xx, xa, determinant, weights, signs = regressors(rows)
    samples = [record["even"][1 if positive else 0]
               for record, positive in zip(records, signs)]
    scales = [Fraction(record["n"] * (record["n"] - 1) * sample,
                       record["u"] * (record["u"] - 1))
              for record, sample in zip(records, samples)]

    def weighted_slope(totals):
        return iv.fsum(weight * iv.ln(iv.mpf(total) / record["n"])
                       for record, weight, total in zip(records, weights, totals))

    def covariance_slope(totals):
        ys = [iv.ln(iv.mpf(total) / record["n"])
              for record, total in zip(records, totals)]
        ymean = iv.fsum(ys) / len(ys)
        yc = [value - ymean for value in ys]
        xy = iv.fsum(one * two for one, two in zip(xc, yc))
        ay = iv.fsum(one * two for one, two in zip(ac, yc))
        return (xx * ay - xa * xy) / determinant

    lower, upper = Fraction(0), Fraction(1, 2)
    assert weighted_slope(integer_totals(scales, signs, lower, True)).b < 0
    assert weighted_slope(integer_totals(scales, signs, upper, True)).a > 0
    for _ in range(90):
        middle = (lower + upper) / 2
        current = weighted_slope(integer_totals(scales, signs, middle, True))
        if current.b < 0:
            lower = middle
        else:
            assert current.a > 0
            upper = middle

    before = integer_totals(scales, signs, lower, True)
    jumps = [(Fraction(total + 1, 1) / scale - 1 if positive
              else 1 - Fraction(total - 1, 1) / scale)
             for total, scale, positive in zip(before, scales, signs)]
    cutoff = min(jumps)
    assert lower < cutoff <= upper < 1
    at = integer_totals(scales, signs, cutoff, True)
    negative = integer_totals(scales, signs, cutoff, False)
    changed_rows = [(record["row"]["city"], old, new)
                    for record, old, new in zip(records, before, at) if old != new]
    assert changed_rows and all(abs(old - new) == 1 for _, old, new in changed_rows)

    predecessor_jumps = []
    for scale, positive, total, old in zip(scales, signs, at, before):
        jump = Fraction(total, 1) / scale - 1 if positive else 1 - Fraction(total, 1) / scale
        assert jump <= cutoff
        if jump < cutoff:
            predecessor_jumps.append(jump)
        else:
            assert total != old
    previous_jump = max(predecessor_jumps)
    midpoint = (previous_jump + cutoff) / 2
    assert integer_totals(scales, signs, midpoint, True) == before
    assert min(jumps) == cutoff
    assert all(jump > midpoint for jump in jumps)

    slacks = []
    deviations = []
    output_rows = []
    for record, sample, positive, scale, jump, old, new, neg in zip(
            records, samples, signs, scales, jumps, before, at, negative):
        n, u = record["n"], record["u"]
        available = (n - u) * (n - u - 1) - (n - 2 * u)
        assert n >= 2 * u and sample <= u * (u - 1)
        for total in (old, new, neg):
            deviation = abs(Fraction(total, 1) / scale - 1)
            assert deviation <= cutoff
            deviations.append(deviation)
            extra = total - sample - n
            assert 0 <= extra <= available
            slacks.append((n - 2 * u, extra, available - extra))
        assert abs(Fraction(old, 1) / scale - 1) <= midpoint
        output_rows.append({
            "code": record["row"]["code"], "city": record["row"]["city"],
            "N": n, "U": u, "W": record["row"]["w"],
            "closed_L_lower": record["closed"][0], "closed_L_upper": record["closed"][1],
            "half_even_L_lower": record["even"][0], "half_even_L_upper": record["even"][1],
            "half_up_L_lower": record["half_up"][0], "half_up_L_upper": record["half_up"][1],
            "weight_sign": "+" if positive else "-", "L": sample, "T_before": old,
            "T_at": new, "T_same_L_negative": neg, "next_jump": str(jump),
            "ratio_at": str(Fraction(new, 1) / scale),
            "ratio_negative": str(Fraction(neg, 1) / scale),
            "N_minus_2U": n - 2 * u, "T_at_minus_L_minus_N": new - sample - n,
            "at_unused_outside_capacity": available - (new - sample - n),
            "T_negative_minus_L_minus_N": neg - sample - n,
            "negative_unused_outside_capacity": available - (neg - sample - n),
        })
    assert max(deviations) == cutoff
    signs_at_cutoff = [covariance_slope(totals) for totals in (before, at, negative)]
    assert signs_at_cutoff[0].b < 0 and signs_at_cutoff[1].a > 0
    assert signs_at_cutoff[2].b < 0
    assert weighted_slope(before).b < 0 and weighted_slope(at).a > 0

    path = ROOT / "half_even_witness.csv"
    with io.StringIO(newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output_rows)
        content = handle.getvalue().encode("utf-8")
    if path.exists():
        if path.read_bytes() != content:
            raise FileExistsError(f"Refusing to replace a different result: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(content)

    print("Decimal half-even and half-up endpoints checked for all 99 cities")
    print("Endpoint changes relative to both-inclusive closed intervals:", changed)
    print("C=1 exact first positive integer threshold:", cutoff)
    print("90-digit interval threshold:", iv.mpf(cutoff.numerator) / cutoff.denominator)
    print("Previous endpoint jump:", previous_jump)
    print("Exact midpoint in previous plateau:", midpoint)
    print("Changed rows at cutoff:", changed_rows)
    print("Preceding plateau coefficient, covariance formula:", signs_at_cutoff[0])
    print("At cutoff coefficient, covariance formula:", signs_at_cutoff[1])
    print("Same-L negative coefficient, covariance formula:", signs_at_cutoff[2])
    print("At cutoff coefficient, independent weight sum:", weighted_slope(at))
    print("Maximum actual relative deviation at cutoff:", max(deviations))
    print("Checked 99 next jumps and 297 strong-graph capacity triples")
    print("Minimum N-2U, T-L-N, unused outside capacity:",
          *(min(item[i] for item in slacks) for i in range(3)))
    print("City-level evidence:", path)


if __name__ == "__main__":
    main()
