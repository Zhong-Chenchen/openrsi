#!/usr/bin/env python3
"""Check the proposed four-mode crossover profile using exact shell coefficients.

Place this script beside four.py and run with Python 3.10+; optional positional
ranks override 12 24 48 80 120. Decimal calculations are repeated at two
independent precisions. The shell expansion is exact, but this is not an
interval-arithmetic proof.
"""
import argparse
from collections import defaultdict
from decimal import Decimal, localcontext
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import four


def pi_decimal():
    """Chudnovsky series with a few guard digits in the active context."""
    with localcontext() as ctx:
        ctx.prec += 12
        m = 1
        ell = 13591409
        x = 1
        kk = 6
        total = Decimal(ell)
        for j in range(1, ctx.prec // 14 + 2):
            m = m * (kk**3 - 16 * kk) // j**3
            ell += 545140134
            x *= -262537412640768000
            total += Decimal(m * ell) / x
            kk += 12
        value = 426880 * Decimal(10005).sqrt() / total
    return +value


def aggregate(rank):
    sums = defaultdict(lambda: [0] * 7)
    for s in range(rank + 1):
        weight = comb(rank - s + 2, 2)
        for q, coefficients in four.shell(s).items():
            row = sums[q]
            for j in range(7):
                row[j] += weight * coefficients[j]
    return dict(sums)


def profile(rank, coefficients, precision):
    with localcontext() as ctx:
        ctx.prec = precision
        pi = pi_decimal()
        n = Decimal(rank + 3)
        a = pi**5 / 8
        exp_pi = pi.exp()
        coth = (exp_pi + 1) / (exp_pi - 1)
        b = 2 * pi**5 * coth**2 / (1 - (-2*pi).exp())**3
        optimum = (b/a).ln() / 2
        results = []
        for delta in (-1, 0, 1):
            u = optimum + delta
            strength = (pi*n - n.ln()/4 + u) / n**2
            base = (-strength).exp()
            powers = [Decimal(1)]
            for _ in range(max(coefficients)):
                powers.append(powers[-1] * base)
            total = Decimal(0)
            for q, poly in coefficients.items():
                value = Decimal(poly[6])
                for j in range(5, -1, -1):
                    value = value*strength + poly[j]
                total += value * powers[q]
            epsilon = total / (288 * four.dimension(rank))
            observed = epsilon / ((n.ln()/4 - pi*n).exp())
            expected = a * u.exp() + b * (-u).exp()
            results.append((u, strength, observed, expected, observed/expected - 1))
        return a, b, optimum, results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('ranks', nargs='*', type=int, default=[12, 24, 48, 80, 120])
    args = parser.parse_args()
    print('four-mode crossover profile; Decimal and exact integer shells', flush=True)
    print('rank delta x observed predicted relative_error precision_disagreement', flush=True)
    for rank in args.ranks:
        coefficients = aggregate(rank)
        precision = 2*rank + 100
        first = profile(rank, coefficients, precision)
        second = profile(rank, coefficients, precision + 50)
        if rank == args.ranks[0]:
            print('A =', format(second[0], '.18g'), 'B =', format(second[1], '.18g'),
                  'u0 =', format(second[2], '.18g'), flush=True)
        for delta, low, high in zip((-1, 0, 1), first[3], second[3]):
            with localcontext() as ctx:
                ctx.prec = precision + 50
                disagreement = abs(low[2] / high[2] - 1)
            print(rank, delta, format(high[1], '.12g'), format(high[2], '.14g'),
                  format(high[3], '.14g'), format(high[4], '.8g'),
                  format(disagreement, '.4g'), flush=True)
        print('rank', rank, 'q terms', len(coefficients), 'precisions', precision,
              precision + 50, flush=True)


if __name__ == '__main__':
    main()
