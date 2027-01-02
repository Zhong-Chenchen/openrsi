"""Rational interval certificate for the Bell-diagonal information gap."""
from fractions import Fraction as F


def log_bounds(x, terms=160):
    """Bounds for log(x), x >= 1, using the positive atanh series."""
    z = (x - 1) / (x + 1)
    total = F(0)
    for k in range(terms):
        total += z ** (2 * k + 1) / (2 * k + 1)
    lower = 2 * total
    tail = 2 * z ** (2 * terms + 1) / ((2 * terms + 1) * (1 - z * z))
    return lower, lower + tail


def entropy_bounds(probabilities):
    lower = F(0)
    upper = F(0)
    for p in probabilities:
        lo, hi = log_bounds(1 / p)
        lower += p * lo
        upper += p * hi
    log2_lo, log2_hi = log_bounds(F(2))
    return lower / log2_hi, upper / log2_lo


def main():
    h_bell_lo, h_bell_hi = entropy_bounds([F(7, 16), F(33, 80), F(9, 80), F(3, 80)])
    h_z_lo, h_z_hi = entropy_bounds([F(3, 20), F(17, 20)])
    gap_lo = h_bell_lo - 2 * h_z_hi
    gap_hi = h_bell_hi - 2 * h_z_lo
    assert gap_lo > F(36, 100)
    assert gap_hi < F(37, 100)
    print('rational certificate 0.36 < H(Bell spectrum)-2 h2(3/20) < 0.37 PASS')
    print('gap interval', float(gap_lo), float(gap_hi))


if __name__ == '__main__':
    main()
