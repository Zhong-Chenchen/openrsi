"""Independent endpoint checks, using descending hypergeometric and binomial tails."""
from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb


def sample_tail(N, K, n, x):
    # Condition on the sample places and count assignments of population labels.
    value = comb(n, x) * comb(N - n, K - x)
    total = value
    for j in range(x, n):
        value, rem = divmod(value * (n - j) * (K - j), (j + 1) * (N - n - K + j + 1))
        assert rem == 0
        total += value
    return Fraction(total, comb(N, K))


def retry_tail(bound, numerator, denominator):
    # Sum the upper tail from bound+1. The decreasing geometric envelope on
    # omitted terms gives an independent exact rational test on each side.
    population = 57655
    b = denominator - numerator
    k = bound + 1
    weight = comb(population, k) * numerator ** k * b ** (population - k)
    normalization = denominator ** population
    total = weight
    while k < population:
        ratio_top = (population - k) * numerator
        ratio_bottom = (k + 1) * b
        assert ratio_top < ratio_bottom
        if total * 40 > normalization:
            return "above"
        if (normalization - 40 * total) * (ratio_bottom - ratio_top) > 40 * weight * ratio_top:
            return "below"
        weight, remainder = divmod(weight * ratio_top, ratio_bottom)
        assert remainder == 0
        total += weight
        k += 1
    raise ArithmeticError("inconclusive tail comparison")


def main():
    for N, n, x, threshold in [(25738, 309, 231, 17904), (31917, 157, 137, 25862),
                               (25738, 309, 78, 5283)]:
        assert 40 * sample_tail(N, threshold - 1, n, x) < 1
        assert 40 * sample_tail(N, threshold, n, x) > 1
        print("alternative hypergeometric identity", threshold, "PASS")
    gap_lower = Fraction(25862, 31917) - Fraction(25738 - 5283, 25738)
    assert gap_lower > Fraction(155, 10000)
    print("residual success-rate contrast exceeds 1.55 percentage points", gap_lower, "PASS")
    for upper, a, b in [(14618, 1, 4), (17657, 121, 400)]:
        assert retry_tail(upper, a, b) == "below"
        assert retry_tail(upper - 1, a, b) == "above"
        print("upper-tail geometric certificate", upper, "PASS")
    with localcontext() as ctx:
        ctx.prec = 30
        gap = Decimal(14740) - Decimal(57655) / 4
        error = (-2 * gap**2 / 57655).exp()
        assert error < Decimal("0.025")
        print("looser concentration bound at 14740", error, "PASS")


if __name__ == "__main__":
    main()
