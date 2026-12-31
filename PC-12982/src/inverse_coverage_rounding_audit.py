#!/usr/bin/env python3
"""Check the inverse-coverage threshold under a stricter rounding endpoint."""

from fractions import Fraction

import inverse_coverage_integer_threshold as model


def main():
    rows = model.read_rows()
    weights = model.weights(rows, model.iv)
    positive = []
    for weight in weights:
        assert weight.a > 0 or weight.b < 0
        positive.append(weight.a > 0)

    favorable = [
        int(row["sample_upper"] if sign else row["sample_lower"])
        for row, sign in zip(rows, positive)
    ]
    adverse = [
        int(row["sample_lower"] if sign else row["sample_upper"])
        for row, sign in zip(rows, positive)
    ]
    index = next(i for i, row in enumerate(rows) if row["code"] == "5103403")
    city = rows[index]
    assert positive[index]
    assert (city["city"], int(city["u"]), city["w"], favorable[index]) == (
        "cuiaba", 61216, "4.87", 298428
    )
    assert Fraction(favorable[index], int(city["u"])) == Fraction(4875, 1000)

    # Either positive half-up or half-even rounds 4.875 to 4.88, so this
    # particular endpoint cannot have produced the reported 4.87.
    favorable[index] -= 1
    radius = Fraction(22831610843028, 442856756569375)
    stricter_totals = model.integer_totals(rows, favorable, positive, radius, True)
    adverse_totals = model.integer_totals(rows, adverse, positive, radius, True)
    stricter_slope = model.slope(rows, weights, stricter_totals, model.iv)
    adverse_slope = model.slope(rows, weights, adverse_totals, model.iv)
    assert stricter_slope.b < 0 and adverse_slope.b < 0

    for samples, totals in ((favorable, stricter_totals), (adverse, adverse_totals)):
        for row, sample, total in zip(rows, samples, totals):
            n, u = int(row["n_graph"]), int(row["u"])
            assert n >= 2 * u
            capacity = (n - u) * (n - u - 1) - (n - 2 * u)
            assert 0 <= total - sample - n <= capacity

    print("Cuiaba 4.875 endpoint excluded under half-up and half-even")
    print("Compatible sample count upper bound:", favorable[index])
    print("Upper slope envelope at the closed-rounding cutoff:", stricter_slope)
    print("Adverse-count maximum slope at the same cutoff:", adverse_slope)
    print("Both selected totals satisfy all 198 strong-completion capacity checks.")
    print("The remaining cities still use the closed rounding envelope.")


if __name__ == "__main__":
    main()
