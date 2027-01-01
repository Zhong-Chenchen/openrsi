"""Finite-population inversion and a comparison with an unobserved AIRSS retry."""
from fractions import Fraction
from math import comb


# Yang et al., arXiv:2311.09235v2, Section 3.3 and Appendix 8.
FAILED = 25_738
PASSED = 31_917
TOTAL = FAILED + PASSED
FAIL_SAMPLE = 309
FAIL_RECOVERED = 231
PASS_SAMPLE = 157
PASS_RETAINED = 137
ALPHA = Fraction(1, 40)


def upper_tail(population, positives, sample, observed):
    """Probability of at least observed positives in a simple random subset."""
    terms = (comb(positives, k) * comb(population - positives, sample - k)
             for k in range(observed, min(sample, positives) + 1))
    return Fraction(sum(terms), comb(population, sample))


def lower_total(population, sample, observed, alpha=ALPHA):
    """First integer K whose upper tail reaches the one-sided test size."""
    low, high = observed - 1, population
    while high - low > 1:
        midpoint = (low + high) // 2
        if upper_tail(population, midpoint, sample, observed) < alpha:
            low = midpoint
        else:
            high = midpoint
    below = upper_tail(population, low, sample, observed)
    at = upper_tail(population, high, sample, observed)
    assert below < alpha <= at
    print("N n x", population, sample, observed, "lower", high,
          "tails at lower-1 and lower", f"{float(below):.12f}", f"{float(at):.12f}")
    return high


def upper_retry_count(probability):
    """First integer u with P(Bin(TOTAL, probability) > u) <= ALPHA."""
    # Use common denominator b^TOTAL for p=a/b. No floating-point quantile.
    a, b = probability.numerator, probability.denominator
    denominator = b ** TOTAL
    term = (b - a) ** TOTAL
    cumulative = term
    for count in range(1, TOTAL + 1):
        term, remainder = divmod(term * (TOTAL - count + 1) * a, count * (b - a))
        assert remainder == 0
        cumulative += term
        if ALPHA.denominator * (denominator - cumulative) <= ALPHA.numerator * denominator:
            previous = Fraction(denominator - cumulative + term, denominator)
            at = Fraction(denominator - cumulative, denominator)
            assert at <= ALPHA < previous
            print("event cap", probability, "upper", count, "tails above upper-1 and upper",
                  f"{float(previous):.12f}", f"{float(at):.12f}")
            return count
    raise ArithmeticError("binomial inversion failed")


def main():
    assert TOTAL == 57_655
    estimated = (FAILED * Fraction(FAIL_RECOVERED, FAIL_SAMPLE)
                 + PASSED * Fraction(PASS_RETAINED, PASS_SAMPLE)) / TOTAL
    print("AIRSS composition success", Fraction(PASSED, TOTAL), float(Fraction(PASSED, TOTAL)))
    print("stratified UniMat composition success", estimated, float(estimated))
    rescued = lower_total(FAILED, FAIL_SAMPLE, FAIL_RECOVERED)
    retained = lower_total(PASSED, PASS_SAMPLE, PASS_RETAINED)
    rescue_upper = FAILED - lower_total(FAILED, FAIL_SAMPLE, FAIL_SAMPLE - FAIL_RECOVERED)
    assert (rescued, retained, rescue_upper) == (17904, 25862, 20455)
    contrast = Fraction(retained, PASSED) - Fraction(rescue_upper, FAILED)
    print("95% lower for previously converged minus failed, UniMat rates",
          contrast, float(contrast))
    print("95% design-based overall lower", rescued + retained, "of", TOTAL,
          "net vs first AIRSS", rescued + retained - PASSED)
    print("97.5% design-based failed-stratum lower", rescued, "of", FAILED, float(Fraction(rescued, FAILED)))
    for drift in (Fraction(0), Fraction(1, 10)):
        cap = (1 + drift) ** 2 / 4
        upper = upper_retry_count(cap)
        gain = rescued - upper
        print("95% joint coverage, allowance", drift, "net lower", gain, "of", FAILED,
              "fraction", float(Fraction(gain, FAILED)))
        assert gain == (3286 if drift == 0 else 247)
    # Two marginally identical draws can be deliberately anticorrelated.
    # Select two disjoint failure sets of the observed size uniformly.
    assert 2 * FAILED <= TOTAL
    print("dependent retry example: identical marginal success", Fraction(PASSED, TOTAL),
          "retry rescues", FAILED, "of", FAILED)
    print("PASS")


if __name__ == "__main__":
    main()
