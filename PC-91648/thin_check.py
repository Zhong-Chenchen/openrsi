"""Check the scalar comparisons directly, using exact binomial coefficients."""
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

from independent_check import boundary, path_probability


def main(source, limit):
    scale = 2**58
    lines = Path(source).read_text().splitlines()
    assert len(lines) == limit + 1
    q_upper = [scale]
    corners = [(scale,scale)]
    worst = Fraction()
    worst_at = None
    min_gap = scale
    for n,line in enumerate(lines[1:],1):
        index,low,high,other,cut,status = line.split()
        index,low,high,other,cut = map(int,(index,low,high,other,cut))
        assert index == n and status == "PASS" and 0 < low <= high <= scale
        assert low > other
        corners.append((low,high))
        if n <= limit//2:
            # Ceiling once on the exact probability instead of propagating ratios.
            q_upper.append(-(-(comb(2*n,n)*scale) // 4**n))
        if n >= 2:
            assert 1 <= cut <= n//2
            exact_up = max(q_upper[t]*corners[n-t][1] for t in range(1,n//2+1))
            assert exact_up <= other*scale
            if Fraction(other,low) > worst:
                worst = Fraction(other,low)
                worst_at = n
            min_gap = min(min_gap,low-other)
        if n <= 32:
            # The fixed path code integrates over growth of a full 3-column
            # rectangle. It does not condition on the first middle clock.
            p = path_probability(2, n, "EE" + "N"*n)
            assert low <= p*scale <= high
            boundary.cache_clear()
            print(n, "exact forward corner", p, "PASS", flush=True)
    print("lengths",limit,"cuts checked",sum(n//2 for n in range(1,limit+1)))
    print("largest certified interior / corner ratio",float(worst),"at",worst_at)
    print("smallest numerator gap",min_gap,"scale",scale)
    print("PASS independent corner samples and every scalar comparison")


if __name__ == "__main__":
    main(sys.argv[1],int(sys.argv[2]))
