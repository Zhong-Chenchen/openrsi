"""Independent rational Taylor certificate for the measurement entropy gap."""
from fractions import Fraction as F


def log_one_plus_bounds(t, terms=64):
    total = sum(((-1) ** (k + 1) * t ** k / k for k in range(1, terms + 1)), F(0))
    error = abs(t) ** (terms + 1) / ((terms + 1) * (1 - abs(t)))
    return total - error, total + error


def weighted_log_bounds(t):
    lo, hi = log_one_plus_bounds(t)
    return (1 + t) * lo, (1 + t) * hi


def main():
    deviations = [F(9, 40), F(7, 40), -F(5, 40), -F(11, 40)]
    values = [weighted_log_bounds(t) for t in deviations]
    plus = weighted_log_bounds(F(1, 5))
    minus = weighted_log_bounds(-F(1, 5))
    numerator_lo = plus[0] + minus[0] - sum(v[1] for v in values) / 4
    numerator_hi = plus[1] + minus[1] - sum(v[0] for v in values) / 4
    # log(2)=2 atanh(1/3), independently bounded by a geometric tail.
    z = F(1, 3)
    ln2_lo = 2 * sum((z ** (2 * k + 1) / (2 * k + 1) for k in range(32)), F(0))
    ln2_hi = ln2_lo + 2 * z ** 65 / (65 * (1 - z * z))
    gap_lo = numerator_lo / ln2_hi
    gap_hi = numerator_hi / ln2_lo
    assert F(26, 1000) < gap_lo <= gap_hi < F(27, 1000)
    assert 32 * F(29, 160) ** 2 == F(841, 800)
    print('independent Taylor certificate: 0.026 < gap < 0.027')
    print('independent Taylor gap interval:', float(gap_lo), float(gap_hi))
    print('spectral lower bound: 841/800')
    print('separation_independent=PASS')


if __name__ == '__main__':
    main()
