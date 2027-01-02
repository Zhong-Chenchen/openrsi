#!/usr/bin/env python3
"""Check the ballot-number correction against exhaustive graph enumeration."""
from itertools import product
from math import comb, pi, sqrt

from exact import crossing, walk
from verify import alternate


def correction_numerator(m):
    """Return 4**m times the loss from one of the two boundary events."""
    total = 0
    counts = {r: comb(m, (m + r) // 2) for r in range(1, m + 1, 2)}
    tail_count = tail_sum = 0
    for r in range(m, 0, -2):
        ballot_count = r * counts[r] // m
        total += ballot_count * (tail_sum - r * tail_count)
        tail_count += counts[r]
        tail_sum += r * counts[r]
    return total


def main():
    for m in range(1, 10, 2):
        paths = [walk(bits) for bits in product((-1, 1), repeat=m)]
        min_loss = positive_loss = 0
        for u in paths:
            for v in paths:
                d = v[-1] - u[-1]
                strict_min = all(v[-1] < height for height in v[:-1])
                positive = all(height > 0 for height in v[1:])
                if strict_min and d > 0:
                    assert not crossing(u, v) and not alternate(u, v)
                    min_loss += d
                if positive and d < 0:
                    assert crossing(u, v) and alternate(u, v)
                    positive_loss -= d
        expected = correction_numerator(m)
        assert min_loss == positive_loss == expected
        print(f'm={m} strict_min_loss={min_loss} positive_loss={positive_loss} '
              f'ballot_sum={expected} pairs={4**m}')

    limit = 1 / pi - 0.25
    print(f'predicted_limit={limit:.12f}')
    for m in (101, 501, 1001):
        # 2 L_m tends to the coefficient in the normalized bound.
        value = 2 * (correction_numerator(m) / 4**m)
        print(f'm={m} scaled_correction={value:.12f} '
              f'difference={value-limit:.12f}')


if __name__ == '__main__':
    main()
