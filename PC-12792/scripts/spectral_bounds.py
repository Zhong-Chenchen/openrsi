"""Outer enclosures for the five published late marks. See submission/spectrum.md.

Use directed MPFR at rational endpoints and unbounded integer sums/products.
The finite right endpoint raises a lower-tail CDF because smearing at fixed
positive threshold is decreasing in true positron energy.
"""
import csv
import json
from math import factorial, prod
from pathlib import Path
import sys

import gmpy2 as g
from gmpy2 import mpfr, mpq

ROOT = Path(__file__).resolve().parents[1]
PRECISION = 96
SCALE = 1 << 60
DIGITS = 12
MEANS = (12, 13, 14, 15, 16, 17, 18, 20, 22, 25, 28, 30)
BOXES = 64
STEP = mpq(1, 100)
START, STOP = mpq(51, 100), mpq(100)
Q, MASS = mpq(1293, 1000), mpq(511, 1000)
SCENARIOS = {
    "printed": (mpq(0), mpq(1)),
    "rounded": (mpq(1, 20), mpq(1)),
    "up_5_percent": (mpq(1, 20), mpq(21, 20)),
    "up_10_percent": (mpq(1, 20), mpq(11, 10)),
}


def directed(upper):
    return g.local_context(precision=PRECISION, round=g.RoundUp if upper else g.RoundDown,
                           trap_overflow=True, trap_underflow=True, trap_invalid=True)


def integer(value, upper):
    exact = mpq(value)*SCALE
    quotient, remainder = divmod(exact.numerator, exact.denominator)
    return int(quotient) + int(upper and remainder != 0)


def decimal_upper(value):
    """Exact ceiling to a fixed number of decimal places."""
    scale = 10**DIGITS
    exact = mpq(value)*scale
    result = int(-(-exact.numerator // exact.denominator))
    return f"{result // scale}.{result % scale:0{DIGITS}d}"


def events():
    with (ROOT/"data/events.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["late_flag"] == "1"]
    assert [(r["detector"], int(r["event"])) for r in rows] == [
        ("KII", 10), ("KII", 11), ("KII", 12), ("Baksan", 4), ("Baksan", 5)]
    return [mpq(r["energy_mev"]) for r in rows]


def cross_eff(left, right, upper):
    """Bound IBD times both efficiencies. Omit constant cross-section scale."""
    e = right if upper else left
    # The correction polynomial in log(nu) is decreasing. Its derivative
    # reaches its maximum for nonnegative log(nu) near 1.312, still below 0.
    opposite = left if upper else right
    with directed(not upper):
        t = mpq(g.log(mpfr(opposite + Q)))
        gap = (e-3)*(e-4)
        kam_norm = g.sqrt(mpfr(gap**2 + 34**2))
        power = (e/mpq("10.17"))**9
        if power > 100:
            # Avoid underflow in the far tail using 0 <= exp(-power) <= exp(-100).
            bak_exp = mpfr(0) if upper else g.exp(mpfr(-100))
        else:
            bak_exp = g.exp(mpfr(-power))
    correction = -mpq(".07056")*t + mpq(".02018")*t**2 - mpq(".001953")*t**4
    with directed(upper):
        momentum = g.sqrt(mpfr(max(0, e**2-MASS**2)))
        cross = mpfr(e) * momentum * g.exp(mpfr(correction))
        kam = mpfr(mpq(".932")*gap)/kam_norm if e > 4 else mpfr(0)
        bak = mpfr(".8") * (mpfr(1)-bak_exp)
        return integer(cross*kam, upper), integer(cross*bak, upper)


def response_upper(e, threshold, sigma):
    """Phi((threshold-e)/(sigma*sqrt(e))) with a one-sided error."""
    square = (e-threshold)**2 / (2*e*sigma**2)
    with directed(e < threshold):
        magnitude = g.sqrt(mpfr(square))
    with directed(True):
        value = g.erfc(-magnitude if e < threshold else magnitude)/2
        return integer(value, True)


def cells(marks):
    sigmas = [mpq(".60")]*3 + [mpq(".72")]*2
    thresholds = [(scale*(energy + delta), sigma)
                  for delta, scale in SCENARIOS.values()
                  for energy, sigma in zip(marks, sigmas)]
    grid = []
    assert (STOP-START)/STEP == int((STOP-START)/STEP)
    for i in range(int((STOP-START)/STEP)):
        left = START + STEP*i
        right = left + STEP
        low = cross_eff(left, right, False)
        high = cross_eff(left, right, True)
        upper = [response_upper(left, y, sigma) for y, sigma in thresholds]
        assert all(0 <= a <= b for a, b in zip(low, high))
        assert all(0 <= x <= SCALE for x in upper)
        grid.append((left+Q, right+Q, low, high, upper))
    return grid


def shape_step(x, upper):
    """Enclose exp((1 + log(x) - x)/BOXES) at one rational x."""
    with directed(upper):
        exponent = (mpfr(1-x) + g.log(mpfr(x))) / BOXES
        return integer(g.exp(exponent), upper)


def shape_range(left, right, mean):
    a, b = left/mean, right/mean
    # h(x)=1+log x-x peaks at 1. The most negative endpoint gives the minimum.
    if b <= 1:
        lo, hi = shape_step(a, False), shape_step(b, True)
    elif a >= 1:
        lo, hi = shape_step(b, False), shape_step(a, True)
    else:
        lo, hi = min(shape_step(a, False), shape_step(b, False)), SCALE
    assert 0 < lo <= hi <= SCALE
    with directed(False):
        low = integer(g.exp(mpfr(-b)) * (mpfr(lo)/SCALE)**(2*BOXES), False)
    with directed(True):
        high = integer(g.exp(mpfr(-a)) * (mpfr(hi)/SCALE)**(2*BOXES), True)
    return low, high, lo, hi


def cdf_bounds(grid, mean):
    # Integer units are SCALE^2 in the denominators and SCALE^3 in the
    # numerators. Equal integration widths cancel. A column is a shape box.
    total = [[0]*BOXES for _ in range(2)]
    tail = [[0]*BOXES for _ in range(5*len(SCENARIOS))]
    for left, right, low, high, response in grid:
        lower, upper, step_lo, step_hi = shape_range(left, right, mean)
        coefficients = [high[int(i % 5 >= 3)]*value for i, value in enumerate(response)]
        for j in range(BOXES):
            # Lower weight at right alpha edge, upper weight at left alpha edge.
            lower = lower*step_lo // SCALE
            total[0][j] += lower*low[0]
            total[1][j] += lower*low[1]
            for row, weight in zip(tail, coefficients):
                row[j] += upper*weight
            upper = (upper*step_hi + SCALE-1) // SCALE
    values = []
    for index, row in enumerate(tail):
        den = total[int(index % 5 >= 3)]
        vals = [min(mpq(1), mpq(n, d*SCALE)) for n, d in zip(row, den)]
        values.append(max(vals))
    return values


def product_cdf(product, count):
    """Upper bound for the CDF of a product of count independent uniforms."""
    assert 0 < product <= 1
    with directed(False):
        log_low = g.log(mpfr(product))
    with directed(True):
        z = -log_low
        factor = mpfr(1)
        for i in range(1, count):
            factor += z**i / factorial(i)
        return min(mpq(1), mpq(mpfr(product)*factor))


def combine(values):
    ordered = sorted(values, reverse=True)
    raw = [product_cdf(prod(ordered[:k]), k) for k in range(1, 6)]
    # H(k+1) is contained in H(k). Test from five down, stopping at the first
    # non-rejection. For a given cutoff only the largest true k can break FWER.
    closed = [max(raw[i:]) for i in range(5)]
    return dict(cdf_upper=list(map(decimal_upper, values)),
                p_upper=list(map(decimal_upper, raw)),
                fixed_mean_stepdown=list(map(decimal_upper, closed)))


def main(path):
    assert __debug__
    with directed(False):
        third = mpfr(1)/3
    with directed(True):
        assert third < mpq(1, 3) < mpfr(1)/3
    assert decimal_upper(mpq(1, 2) + mpq(1, 10**60)) == "0.500000000001"
    marks = events()
    grid = cells(marks)
    result = dict(precision_bits=PRECISION, scale=SCALE, alpha_boxes=BOXES,
                  step_MeV=str(STEP), grid_end_MeV=str(STOP), cells=len(grid),
                  marks_MeV=list(map(str, marks)), by_mean={})
    for mean in MEANS:
        values = cdf_bounds(grid, mean)
        report = {key: combine(values[5*i:5*i+5]) for i, key in enumerate(SCENARIOS)}
        result["by_mean"][mean] = report
        print(mean, "rounded p upper k=1..5", *report["rounded"]["p_upper"], flush=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
