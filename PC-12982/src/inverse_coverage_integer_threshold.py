#!/usr/bin/env python3
"""Exact integer-breakpoint search for the inverse-coverage band."""

import csv
import io
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import mpmath as mp


DIRECTORY = Path("results/inverse_coverage_integer")
INPUT = Path("results/calibration_audit_terra_witness.csv")
mp.mp.dps = 80
mp.iv.dps = 80
iv = mp.iv



def save_or_verify(path, content):
    """Preserve an existing witness unless it exactly matches this calculation."""
    encoded = content.encode("utf-8")
    if path.exists():
        if path.read_bytes() != encoded:
            raise FileExistsError(f"Refusing to replace a different result: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(encoded)


def ceil_div(numerator, denominator):
    return -(-numerator // denominator)


def weights(rows, context):
    log_n = [context.ln(context.mpf(row["n_control"])) for row in rows]
    log_area = [context.ln(context.mpf(row["area2019"])) for row in rows]
    mean_n = context.fsum(log_n) / len(rows)
    mean_area = context.fsum(log_area) / len(rows)
    centered_n = [value - mean_n for value in log_n]
    centered_area = [value - mean_area for value in log_area]
    coefficient = context.fsum(
        x * y for x, y in zip(centered_n, centered_area)
    ) / context.fsum(x * x for x in centered_n)
    residual = [y - coefficient * x for x, y in zip(centered_n, centered_area)]
    norm = context.fsum(value * value for value in residual)
    return [value / norm for value in residual]


def read_rows():
    with INPUT.open(encoding="utf-8", newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["control_year"] == row["graph_year"] == "2010"
        ]
    assert len(rows) == len({row["code"] for row in rows}) == 99
    for row in rows:
        n, u = int(row["n_graph"]), int(row["u"])
        cents = int(Decimal(row["w"]) * 100)
        assert Decimal(row["w"]) * 100 == cents
        lower = ceil_div((2 * cents - 1) * u, 200)
        upper = (2 * cents + 1) * u // 200
        assert int(row["n_control"]) == n
        assert (int(row["sample_lower"]), int(row["sample_upper"])) == (lower, upper)
        assert 1 < u and 2 * u <= n and u - 1 < lower <= upper <= u * (u - 1)
    return rows


def integer_totals(rows, favorable, positive, rho, maximize):
    p, q = rho.numerator, rho.denominator
    assert 0 <= p < q
    totals = []
    for row, sample, increasing in zip(rows, favorable, positive):
        n, u = int(row["n_graph"]), int(row["u"])
        numerator = n * (n - 1) * sample
        denominator = u * (u - 1)
        if increasing == maximize:
            total = numerator * (q + p) // (denominator * q)
        else:
            total = ceil_div(numerator * (q - p), denominator * q)
        assert total > 0
        totals.append(total)
    return totals


def slope(rows, weights_, totals, context):
    return context.fsum(
        weight * context.ln(context.mpf(total) / int(row["n_graph"]))
        for row, weight, total in zip(rows, weights_, totals)
    )


def main():
    rows = read_rows()
    approximate_weights = weights(rows, mp.mp)
    interval_weights = weights(rows, iv)
    positive = []
    for precise, bound in zip(approximate_weights, interval_weights):
        if bound.a > 0:
            assert precise > 0
            positive.append(True)
        else:
            assert bound.b < 0 and precise < 0
            positive.append(False)
    favorable = [
        int(row["sample_upper"] if increasing else row["sample_lower"])
        for row, increasing in zip(rows, positive)
    ]
    assert all(int(row["sample_favorable"]) == value for row, value in zip(rows, favorable))

    h_norm = iv.fsum(weight if sign else -weight for weight, sign in zip(interval_weights, positive))
    base = iv.fsum(
        weight * iv.ln(
            iv.mpf(sample) * (int(row["n_graph"]) - 1)
            / (int(row["u"]) * (int(row["u"]) - 1))
        )
        for row, sample, weight in zip(rows, favorable, interval_weights)
    )
    assert base.b < 0 and h_norm.a > 0
    exp_term = iv.exp(-2 * base / h_norm)
    continuous = (exp_term - 1) / (exp_term + 1)
    print("2010 control and graph, 99 cities, 80-digit directed intervals")
    print("sum(abs(h)) =", h_norm)
    print("favorable inverse-coverage baseline slope =", base)
    print("sharp continuous relaxation rho =", continuous)

    lower, upper = Fraction(0), Fraction(1, 2)
    lower_slope = slope(rows, approximate_weights, integer_totals(rows, favorable, positive, lower, True), mp.mp)
    upper_slope = slope(rows, approximate_weights, integer_totals(rows, favorable, positive, upper, True), mp.mp)
    assert lower_slope < 0 < upper_slope
    trace = []
    for step in range(90):
        middle = (lower + upper) / 2
        totals = integer_totals(rows, favorable, positive, middle, True)
        value = slope(rows, approximate_weights, totals, mp.mp)
        trace.append((step, str(lower), str(upper), str(middle), mp.nstr(value, 40)))
        if value < 0:
            lower = middle
        else:
            upper = middle
    with io.StringIO(newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("step", "lower", "upper", "midpoint", "approximate_max_slope"))
        writer.writerows(trace)
        save_or_verify(DIRECTORY / "bisection.csv", handle.getvalue())

    before = integer_totals(rows, favorable, positive, lower, True)
    jumps = []
    for row, sample, increasing, total in zip(rows, favorable, positive, before):
        n, u = int(row["n_graph"]), int(row["u"])
        scale_num = n * (n - 1) * sample
        scale_den = u * (u - 1)
        jump = (Fraction((total + 1) * scale_den, scale_num) - 1 if increasing
                else 1 - Fraction((total - 1) * scale_den, scale_num))
        assert jump > lower
        jumps.append(jump)
    cutoff = min(jumps)
    assert lower < cutoff <= upper < 1
    at = integer_totals(rows, favorable, positive, cutoff, True)
    negative = integer_totals(rows, favorable, positive, cutoff, False)
    affected = [row["city"] for row, one, two in zip(rows, before, at) if one != two]
    assert affected
    assert all(abs(one - two) <= 1 for one, two in zip(before, at))

    interval_slopes = {
        name: slope(rows, interval_weights, totals, iv)
        for name, totals in (("before", before), ("at", at), ("same_sample_negative", negative))
    }
    assert interval_slopes["before"].b < 0
    assert interval_slopes["at"].a > 0
    assert interval_slopes["same_sample_negative"].b < 0

    fields = ["code", "city", "N", "U", "W", "area2019", "weight_sign", "L_lower", "L_upper", "L",
              "T_before", "T_at", "T_same_L_negative", "next_jump", "ratio_at", "ratio_negative",
              "N_minus_2U", "T_at_minus_L_minus_N", "at_unused_outside_capacity",
              "T_negative_minus_L_minus_N", "negative_unused_outside_capacity"]
    records = []
    slacks = []
    for row, sample, increasing, jump, t_before, t_at, t_negative in zip(
        rows, favorable, positive, jumps, before, at, negative
    ):
        n, u = int(row["n_graph"]), int(row["u"])
        scale_num, scale_den = n * (n - 1) * sample, u * (u - 1)
        available = (n - u) * (n - u - 1) - (n - 2 * u)
        for total in (t_before, t_at, t_negative):
            ratio = Fraction(total * scale_den, scale_num)
            assert 1 - cutoff <= ratio <= 1 + cutoff
            assert max(n, sample + n - u + 1) <= total <= sample + n * (n - 1) - u * (u - 1)
            assert n >= 2 * u and 0 <= total - sample - n <= available
            slacks.append((n - 2 * u, total - sample - n, available - (total - sample - n)))
        records.append({
            "code": row["code"], "city": row["city"], "N": n, "U": u, "W": row["w"],
            "area2019": row["area2019"], "weight_sign": "+" if increasing else "-",
            "L_lower": row["sample_lower"], "L_upper": row["sample_upper"], "L": sample,
            "T_before": t_before, "T_at": t_at, "T_same_L_negative": t_negative,
            "next_jump": str(jump), "ratio_at": str(Fraction(t_at * scale_den, scale_num)),
            "ratio_negative": str(Fraction(t_negative * scale_den, scale_num)), "N_minus_2U": n - 2 * u,
            "T_at_minus_L_minus_N": t_at - sample - n,
            "at_unused_outside_capacity": available - (t_at - sample - n),
            "T_negative_minus_L_minus_N": t_negative - sample - n,
            "negative_unused_outside_capacity": available - (t_negative - sample - n),
        })
    with io.StringIO(newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
        save_or_verify(DIRECTORY / "witness.csv", handle.getvalue())

    print("exact minimal rho =", cutoff)
    print("decimal rho =", mp.nstr(mp.mpf(cutoff.numerator) / cutoff.denominator, 70))
    print("bisection lower =", lower)
    print("bisection upper =", upper)
    print("cities changing at first positive jump =", affected)
    print("count change =", [(row["city"], a, b) for row, a, b in zip(rows, before, at) if a != b])
    for name, result in interval_slopes.items():
        print(name, "slope interval =", result)
    print("checked strong interleaved graph totals =", len(slacks))
    print("minimum N-2U, T-L-N, unused outside capacity =", *(min(s[i] for s in slacks) for i in range(3)))
    print("verified or wrote", DIRECTORY / "witness.csv", "and", DIRECTORY / "bisection.csv")


if __name__ == "__main__":
    main()
