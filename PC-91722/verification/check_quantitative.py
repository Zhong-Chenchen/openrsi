"""Numerically check the explicit deficit against direct trial integration."""
from collections import Counter
from math import cosh, hypot, sinh, sqrt, tanh
from pathlib import Path
import platform
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_trapezoid_trial import integrate
from rectangle_baseline import root


def check():
    counts = Counter()
    minimum_slack = float('inf')
    for height in (0.4, 0.8, 0.999, 1, 1.001, 1.2, 1.8, 2, 2.05, 2.5, 3, 5):
        for beta in (0.01, 0.1, 1, 2.5, 4, 6, 10):
            q, b = root(1, beta), root(height, beta)
            a = root(1 / height, beta) if height <= 1 else sqrt(2*q*q-b*b)
            paired = height < 2 or a*a / beta <= a / tanh(a / height) + 2 / height
            for skew, taper in ((0, 0), (0, 0.99), (0.63, -0.87), (-1.9, 0.28), (1.24, 0)):
                left, right = taper / height**2 - skew, taper / height**2 + skew
                side_excess = hypot(1, left) + hypot(1, right) - 2
                vertical = b*b + beta*height*(side_excess + 2) - 2*q*q
                lower, trial_a, branch = vertical, 0, 'vertical'
                if paired:
                    z = a / height
                    d = a*sinh(z) - beta*cosh(z)
                    maximum = cosh(a*(1/height + height*max(abs(left), abs(right)))/2)**2
                    maximum *= cosh(b*height/2)**2
                    rectangle_gap = a*a + b*b - 2*q*q if height <= 1 else 0
                    paired_lower = rectangle_gap + height*(beta-d + beta*side_excess)/maximum
                    if paired_lower >= vertical:
                        lower, trial_a, branch = paired_lower, a, 'paired'
                quotient = integrate(height, beta, left, right, trial_a, b, 72)
                gap = -2*q*q - quotient
                slack = gap - lower
                assert slack > -1e-9 * max(1, abs(gap)), (height, beta, left, right, lower, gap)
                if height != 1 or left != 0 or right != 0:
                    assert lower > 0, (height, beta, left, right, lower)
                else:
                    assert abs(lower) < 1e-12
                counts[branch] += 1
                minimum_slack = min(minimum_slack, slack)
    print('Python', platform.python_version(), 'NumPy', np.__version__, 'Gauss order 72')
    print('Cases by branch', dict(counts))
    print('Minimum trial gap minus bound', format(minimum_slack, '.12g'))
    print('PASS explicit deficit checked against direct trial integration')


if __name__ == '__main__':
    check()
