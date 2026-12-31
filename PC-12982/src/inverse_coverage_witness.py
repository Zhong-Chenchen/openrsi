#!/usr/bin/env python3
"""Construct near-inverse-coverage integer graph witnesses for seven cases."""

import argparse
import csv
from collections import defaultdict
from fractions import Fraction
import io
from pathlib import Path

import mpmath as mp


SOURCE = Path("results/calibration_audit_terra_witness.csv")


def nearest_even(numerator, denominator):
    quotient, remainder = divmod(numerator, denominator)
    if 2 * remainder > denominator or (2 * remainder == denominator and quotient % 2):
        return quotient + 1
    return quotient


def area_weights(rows):
    iv = mp.iv
    log_population = [iv.ln(iv.mpf(row["n_control"])) for row in rows]
    log_area = [iv.ln(iv.mpf(row["area2019"])) for row in rows]
    xbar = sum(log_population) / len(rows)
    abar = sum(log_area) / len(rows)
    xc = [value - xbar for value in log_population]
    ac = [value - abar for value in log_area]
    projection = sum(x * a for x, a in zip(xc, ac)) / sum(x * x for x in xc)
    residual = [a - projection * x for x, a in zip(xc, ac)]
    norm = sum(value * value for value in residual)
    assert norm > 0
    return [value / norm for value in residual]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, help="Write or verify the city-level witness table")
    args = parser.parse_args()

    groups = defaultdict(list)
    with SOURCE.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            groups[(row["control_year"], row["graph_year"])].append(row)
    assert len(groups) == 7
    mp.iv.dps = 80
    witness = []
    overall_error = Fraction(0)
    for specification in sorted(groups):
        rows = groups[specification]
        assert len(rows) == 99
        weights = area_weights(rows)
        for scenario, field in (("favorable", "sample_favorable"),
                                ("adverse", "sample_guarantee")):
            totals = []
            errors = []
            for row in rows:
                n, u, sample = int(row["n_graph"]), int(row["u"]), int(row[field])
                assert int(row["sample_lower"]) <= sample <= int(row["sample_upper"])
                numerator = n * sample * (n - 1)
                denominator = u * (u - 1)
                total = nearest_even(numerator, denominator)
                relative_error = Fraction(total * denominator - numerator, numerator)
                outside = n - u
                extra = total - sample - n
                capacity = outside * (outside - 1) - (n - 2 * u)
                assert n >= 2 * u and 0 <= extra <= capacity
                totals.append(total)
                errors.append(abs(relative_error))
                witness.append({
                    "control_year": specification[0], "graph_year": specification[1],
                    "scenario": scenario, "code": row["code"], "city": row["city"],
                    "sample_edges": sample, "total_edges": total,
                    "relative_error": str(relative_error),
                })
            slope = sum(
                weight * mp.iv.ln(mp.iv.mpf(total) / int(row["n_graph"]))
                for weight, total, row in zip(weights, totals, rows)
            )
            assert slope < 0
            maximum_error = max(errors)
            overall_error = max(overall_error, maximum_error)
            print("control, graph, scenario:", *specification, scenario)
            print("  directed-interval slope:", slope)
            print("  maximum absolute relative correction error:", maximum_error,
                  "approximately", float(maximum_error))
    assert len(witness) == 1386
    print("All 1,386 totals satisfy the interleaved-cycle capacity for any fixed sample graph.")
    print("Largest relative error across all witnesses:", overall_error,
          "approximately", float(overall_error))
    print("Totals use nearest-integer, ties-to-even rounding; no random numbers used.")

    if args.csv is not None:
        fields = ["control_year", "graph_year", "scenario", "code", "city",
                  "sample_edges", "total_edges", "relative_error"]
        with io.StringIO(newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(witness)
            content = stream.getvalue()
        if args.csv.exists():
            if args.csv.read_text(encoding="utf-8") != content:
                raise FileExistsError(f"Refusing to replace a different witness: {args.csv}")
        else:
            args.csv.write_text(content, encoding="utf-8")
        print("Witness table:", args.csv)


if __name__ == "__main__":
    main()
