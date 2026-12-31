#!/usr/bin/env python3
"""Check rounded inverse-coverage graph completions using exact integers."""

import csv
import io
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path


INPUT = Path("results/calibration_audit_terra_witness.csv")
OUTPUT = Path("results/inverse_coverage_integer/rounded_witness.csv")
SPECS = {
    ("2010", "2010"), ("2013", "2010"), ("2013", "2013"),
    ("2019", "2010"), ("2019", "2019"),
    ("2022", "2010"), ("2022", "2022"),
}
ERROR_BOUND = Fraction("0.00000005634")


def ceil_fraction(value):
    return -((-value.numerator) // value.denominator)


def nearest_integer(value):
    """Round a positive fraction to the nearest integer, half up."""
    quotient, remainder = divmod(value.numerator, value.denominator)
    return quotient + (2 * remainder >= value.denominator), 2 * remainder == value.denominator


def logarithm_ratio(numerator, denominator):
    return Decimal(numerator).ln() - Decimal(denominator).ln()


def regression(rows, precision):
    """Centered normal equations for an intercept, log population and log area."""
    with localcontext() as context:
        context.prec = precision
        count = Decimal(len(rows))
        x = [Decimal(row["n_control"]).ln() for row in rows]
        z = [Decimal(row["area2019"]).ln() for row in rows]
        mx, mz = sum(x) / count, sum(z) / count
        x = [v - mx for v in x]
        z = [v - mz for v in z]
        sxx = sum(v * v for v in x)
        szz = sum(v * v for v in z)
        sxz = sum(a * b for a, b in zip(x, z))
        determinant = sxx * szz - sxz * sxz
        assert determinant > 0
        weights = [(sxx * b - sxz * a) / determinant for a, b in zip(x, z)]

        def area_coefficient(y):
            # Centered normal equations, independently of summing FWL weights.
            my = sum(y) / count
            syx = sum(a * (v - my) for a, v in zip(x, y))
            syz = sum(b * (v - my) for b, v in zip(z, y))
            return (sxx * syz - sxz * syx) / determinant

        slopes = {}
        for case in ("favorable", "adverse"):
            counts = []
            totals = []
            for row, weight in zip(rows, weights):
                lower, upper = int(row["sample_lower"]), int(row["sample_upper"])
                favorable = upper if weight > 0 else lower
                adverse = lower if weight > 0 else upper
                sample = favorable if case == "favorable" else adverse
                n, u = int(row["n_graph"]), int(row["u"])
                ideal = Fraction(n * sample * (n - 1), u * (u - 1))
                total, _ = nearest_integer(ideal)
                counts.append(sample)
                totals.append(total)
            actual = [logarithm_ratio(t, int(r["n_graph"])) for t, r in zip(totals, rows)]
            ideal = [
                logarithm_ratio(l * (int(r["n_graph"]) - 1), int(r["u"]) * (int(r["u"]) - 1))
                for l, r in zip(counts, rows)
            ]
            slopes[case] = (area_coefficient(actual), area_coefficient(ideal))

        # These two continuous corrections use the printed W directly.
        prior = []
        finite = []
        for row in rows:
            n, u = int(row["n_graph"]), int(row["u"])
            w = Decimal(row["w"]).ln()
            prior.append(w + logarithm_ratio(n, u))
            finite.append(w + logarithm_ratio(n - 1, u - 1))
        return weights, slopes, area_coefficient(prior), area_coefficient(finite)


def main():
    groups = defaultdict(list)
    with INPUT.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            groups[(row["control_year"], row["graph_year"])].append(row)
    assert set(groups) == SPECS
    codes = {row["code"] for row in groups[("2010", "2010")]}
    assert len(codes) == 99
    common_inputs = {}
    populations = {}
    for specification, rows in groups.items():
        for row in rows:
            code = row["code"]
            common = tuple(row[name] for name in (
                "u", "w", "area2019", "sample_lower", "sample_upper"
            ))
            assert common_inputs.setdefault(code, common) == common
            for year, field in zip(specification, ("n_control", "n_graph")):
                key = (code, year)
                assert populations.setdefault(key, row[field]) == row[field]
    assert len(common_inputs) == 99 and len(populations) == 396
    all_records = []
    failures = []
    global_max = None
    total_ties = 0
    print("Rounded eta=1, C=1 inverse-coverage graph witnesses")
    print("Nearest integer, positive half ties upward; no random numbers")
    print("Regression uses Decimal centered normal equations at 80 and 120 digits")
    for spec in sorted(groups):
        rows = groups[spec]
        assert len(rows) == 99 and {r["code"] for r in rows} == codes
        assert len({r["code"] for r in rows}) == len(rows)
        weights80, slopes80, prior80, finite80 = regression(rows, 80)
        weights, slopes, prior, finite = regression(rows, 120)
        assert all(w != 0 and (w > 0) == (v > 0) for w, v in zip(weights, weights80))
        assert slopes["adverse"][0] < slopes["favorable"][0] < 0
        assert slopes["adverse"][1] < slopes["favorable"][1] < 0
        with localcontext() as context:
            context.prec = 100
            precision_delta = max(
                [abs(weights[i] - weights80[i]) for i in range(len(rows))]
                + [abs(slopes[case][j] - slopes80[case][j]) for case in slopes for j in (0, 1)]
                + [abs(prior - prior80), abs(finite - finite80)]
            )
            assert precision_delta < Decimal("1e-60")
            epsilon = Decimal(ERROR_BOUND.numerator) / Decimal(ERROR_BOUND.denominator)
            rounding_band = sum(
                weight * (Decimal(1) + epsilon if weight > 0 else Decimal(1) - epsilon).ln()
                for weight in weights
            )
            upper_with_band = slopes["favorable"][1] + rounding_band
            assert upper_with_band < 0
        print(f"\ncontrol={spec[0]} graph={spec[1]} rows={len(rows)}")
        print(f"  min |area weight|={min(abs(w) for w in weights):.12E} 80-vs-120-digit max difference={precision_delta:.3E}")
        print(f"  W*N/U prior slope={prior:.15f}  W/q finite-population slope={finite:.15f}")
        print(f"  upper slope with arbitrary common C and |error| <= 0.00000005634 is {upper_with_band:.15f}")
        for case in ("favorable", "adverse"):
            samples = []
            record_group = []
            for row, weight in zip(rows, weights):
                n, u = int(row["n_graph"]), int(row["u"])
                lower, upper = int(row["sample_lower"]), int(row["sample_upper"])
                w = Fraction(row["w"])
                expected_lower = ceil_fraction(u * (w - Fraction(1, 200)))
                expected_upper = (u * (w + Fraction(1, 200))).__floor__()
                assert (lower, upper) == (expected_lower, expected_upper)
                assert n >= 2 * u and u > 1 and 0 <= lower <= upper <= u * (u - 1)
                assert n * (n - 1) > u * (u - 1)
                favorable = upper if weight > 0 else lower
                adverse = lower if weight > 0 else upper
                assert favorable == int(row["sample_favorable"])
                assert adverse == int(row["sample_guarantee"])
                sample = favorable if case == "favorable" else adverse
                ideal = Fraction(n * sample * (n - 1), u * (u - 1))
                total, tie = nearest_integer(ideal)
                total_ties += int(tie)
                difference = Fraction(abs(total * ideal.denominator - ideal.numerator), ideal.numerator)
                assert 2 * abs(total * ideal.denominator - ideal.numerator) <= ideal.denominator
                assert difference < ERROR_BOUND
                m = n - u
                extra = total - sample - n
                free = m * (m - 1) - (n - 2 * u)
                remaining = free - extra
                if not (extra >= 0 and remaining >= 0):
                    failures.append((spec, case, row["code"], extra, remaining))
                q = Fraction(u - 1, n - 1)
                factor = Fraction(total * u, n * sample)
                record_group.append((q, factor, row["code"]))
                samples.append((difference, row["code"], n - 2 * u, extra, remaining))
                all_records.append({
                    "control_year": spec[0], "graph_year": spec[1], "case": case,
                    "code": row["code"], "city": row["city"], "n_control": row["n_control"],
                    "n_graph": n, "u": u, "w": row["w"], "area2019": row["area2019"],
                    "sample_L": sample, "total_T": total,
                    "ideal_T_num": ideal.numerator, "ideal_T_den": ideal.denominator,
                    "relative_error_num": difference.numerator,
                    "relative_error_den": difference.denominator,
                    "extra_outside_arcs": extra, "outside_capacity_remaining": remaining,
                    "q_num": q.numerator, "q_den": q.denominator,
                    "factor_num": factor.numerator, "factor_den": factor.denominator,
                })
            max_error = max(samples)
            if global_max is None or max_error[0] > global_max[0]:
                global_max = (max_error[0], spec, case, max_error[1])
            ordered = sorted(record_group)
            violations = []
            for left, right in zip(ordered, ordered[1:]):
                if (left[0] == right[0] and left[1] != right[1]) or (left[0] < right[0] and left[1] < right[1]):
                    violations.append((left[2], right[2]))
            print(f"  {case} graph slope={slopes[case][0]:.15f} ideal slope={slopes[case][1]:.15f}")
            with localcontext() as context:
                context.prec = 80
                print(f"    graph minus ideal={slopes[case][0] - slopes[case][1]:.12E}")
                print(f"    max |T/a-1|={max_error[0]} = {Decimal(max_error[0].numerator) / Decimal(max_error[0].denominator):.12E} city={max_error[1]}")
            print(f"    min N-2U={min(x[2] for x in samples)} min T-L-N={min(x[3] for x in samples)} min residual capacity={min(x[4] for x in samples)}")
            print(f"    adjacent nonincreasing-factor violations={len(violations)} examples={violations[:3]}")
    assert len(all_records) == 1386
    assert not failures, failures
    print(f"\nchecked={len(all_records)} failures={len(failures)} nearest-integer ties={total_ties}")
    print(f"global max relative error={global_max[0]} spec={global_max[1]} case={global_max[2]} code={global_max[3]}")
    with io.StringIO(newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(all_records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_records)
        content = handle.getvalue().encode("utf-8")
    if OUTPUT.exists():
        if OUTPUT.read_bytes() != content:
            raise FileExistsError(f"Refusing to replace a different result: {OUTPUT}")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("xb") as handle:
            handle.write(content)


if __name__ == "__main__":
    main()
