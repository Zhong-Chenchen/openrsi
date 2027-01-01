"""Uniform lower counts of recovered compositions with a genuine probability gain."""
from fractions import Fraction
from math import floor, log, log1p

from retry import (FAILED, FAIL_RECOVERED, FAIL_SAMPLE, PASSED, PASS_RETAINED,
                   PASS_SAMPLE, TOTAL, lower_total)


def excluded(k, improvement, recovered, lost, j):
    """Exact test that a true count <= k would force a martingale crossing."""
    if k < 0:
        return True
    a, b = improvement.numerator, improvement.denominator
    scale = 2**j
    threshold = 60 * j * (j + 1)
    # Clear the denominators of
    # (1+1/scale)^(recovered-k) (1-1/scale)^lost / (1+improvement/scale)^(TOTAL-k).
    left = (scale + 1)**(recovered - k) * (scale - 1)**lost
    left *= b**(TOTAL - k) * scale**(TOTAL - recovered - lost)
    return left >= threshold * (scale * b + a)**(TOTAL - k)


def lower_count(improvement, recovered, lost, j=5):
    # Approximate only to propose a candidate. Certify adjacent integers exactly.
    rate = 2**(-j)
    adjusted = log1p(rate * float(improvement))
    numerator = (recovered * log1p(rate) + lost * log1p(-rate)
                 - TOTAL * adjusted - log(60 * j * (j + 1)))
    proposal = max(0, 1 + floor(numerator / (log1p(rate) - adjusted)))
    assert excluded(proposal - 1, improvement, recovered, lost, j)
    assert not excluded(proposal, improvement, recovered, lost, j)
    return proposal


def main():
    alpha = Fraction(1, 60)
    recovered = lower_total(FAILED, FAIL_SAMPLE, FAIL_RECOVERED, alpha)
    lost = PASSED - lower_total(PASSED, PASS_SAMPLE, PASS_RETAINED, alpha)
    assert (recovered, lost) == (17789, 6231)
    print("Two design bounds at one-sided 1/60. Recoveries >=", recovered, "losses <=", lost)
    print("Simultaneous gain thresholds, j=5, rate=1/32, crossing=1800")
    for pp in (0, 5, 10, 15, 18, 19, 20):
        lower = lower_count(Fraction(pp, 100), recovered, lost)
        print("Probability advantage strictly above", pp, "pp, recovered count >=", lower)
    print("PASS exact adjacent-integer verification")


if __name__ == "__main__":
    main()
