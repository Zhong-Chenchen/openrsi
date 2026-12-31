"""Independent scalar and exactly soluble white-noise shear checks."""

from fractions import Fraction as F
import json
import math
import random


def inversion(r, delta, flatness, increment):
    w = (1 - r)**2 * min(1.0, math.e * math.log(1 / r) / 2)
    kappa = flatness / (2 * w)
    h = kappa + 2 / 7
    target = max(0.0, r - delta + 2 * increment / 7)

    def f(z):
        return h * z + math.sqrt(z * (1 + kappa * z))

    upper = 1.0
    while f(upper) < target:
        upper *= 2
    lower = 0.0
    for _ in range(100):
        middle = (lower + upper) / 2
        if f(middle) < target:
            lower = middle
        else:
            upper = middle
    root = (lower + upper) / 2
    closed = 2 * target**2 / (
        1 + 2 * h * target + math.sqrt(1 + 4 * h * target + 4 * kappa * target**2)
    )
    assert abs(root - closed) < 1e-13
    return max(0.0, (root - increment) / 7), kappa


def gaussian_upper(c, r):
    def u(x):
        return (1 - x) * math.sqrt((3 + 2*x + x*x) / 2)

    return min(4 * (1-c), 4 * (1-r), 2 * u(c) * u(r))


def shear():
    # omega=A cos(x)+B sin(x), A,B independent N(0,1).
    # nu=1/2, alpha=0 and q=M=1 give a stationary OU law.
    # Choose K so G(1)=1/2, hence G(2)=1/16.
    r = c = F(1, 2)
    d = (1 + r**4) / 2
    increment = 2 * (1 - c - r + d)
    lam = r**4
    pair_lhs = (1 + lam - c - r)**2
    pair_rhs = (1 + lam) * increment
    assert increment == F(17, 16)
    assert pair_lhs == F(1, 256) and pair_rhs == F(289, 256)
    assert pair_lhs <= pair_rhs
    flatness = F(2) + r**2
    bound, kappa = inversion(float(r), float(1-c), float(flatness), float(increment))
    assert bound == 0.0
    assert float(lam) <= kappa * float(increment)
    assert float(increment) <= gaussian_upper(float(c), float(r))
    # Exact Wick contractions give I_B = (4+2r^4)qM and
    # I_S = 6r qM, and both equal their OU damping magnitudes.
    b_pump = 4 + 2 * r**4
    s_pump = 6 * r
    assert b_pump == F(33, 8) and s_pump == 3
    return {"r": str(r), "increment": str(increment), "lambda": str(lam),
            "B_larger_width_over_M2": str(flatness),
            "B_pump_over_qM": str(b_pump), "S_pump_over_qM": str(s_pump),
            "both_nonlinear_exports": "0", "bound": bound}


def random_algebra_checks():
    random.seed(1641)
    checked = 0
    for _ in range(20000):
        r = random.uniform(0.1, 0.9)
        delta = random.uniform(0.0, 0.05)
        increment = random.uniform(0.0, 4 * delta)
        flatness = random.uniform(1.0, 5.0)
        bound, kappa = inversion(r, delta, flatness, increment)
        s = random.uniform(-0.2, 0.2)
        b = random.uniform(-0.4, 0.4)
        lam = random.uniform(0.0, 1.0)
        dissipation = increment + 2 * s - b
        if dissipation < 0 or lam > kappa * dissipation:
            continue
        if (delta + lam - r + s)**2 > (1 + lam) * dissipation:
            continue
        maximum = max(0.0, s / 2, -b / 3)
        assert maximum + 1e-13 >= bound
        checked += 1
    assert checked > 1000
    return checked


def random_spectral_checks():
    random.seed(1641001)
    largest_ratio = 0.0
    for _ in range(1000):
        width = random.uniform(3.0, 15.0)
        force = [(random.randint(-9, 9), random.randint(-9, 9), random.random())
                 for _ in range(6)]
        state = [(random.randint(-9, 9), random.randint(-9, 9), random.random())
                 for _ in range(6)]
        force = force + [(-x, -y, weight) for x, y, weight in force]
        state = state + [(-x, -y, weight) for x, y, weight in state]
        q = sum(weight for _, _, weight in force)
        m = sum(weight for _, _, weight in state)

        def g(x, y):
            return math.exp(-(x*x + y*y) / width**2)

        c = sum(weight * g(x, y) for x, y, weight in force) / q
        r = sum(weight * g(x, y) for x, y, weight in state) / m
        d = sum(qp * mk * g(px+kx, py+ky)
                for px, py, qp in force for kx, ky, mk in state) / (q*m)
        actual = 2 * (1-c-r+d)
        bound = gaussian_upper(c, r)
        assert actual >= -1e-12 and actual <= bound + 1e-12
        assert bound <= 6 * (1-c) * (1-r) + 1e-12
        if bound > 0:
            largest_ratio = max(largest_ratio, actual / bound)
    return {"cases": 1000, "maximum_actual_to_upper_ratio": largest_ratio}


def main():
    # Hypothetical finite-scale observables, not a turbulent measurement.
    r, delta, flatness = 0.5, 0.01, 3.0
    increment = gaussian_upper(1-delta, r)
    refined, _ = inversion(r, delta, flatness, increment)
    w = (1-r)**2 * min(1.0, math.e * math.log(1/r) / 2)
    h = flatness / (2*w) + 2/7
    old_z = (2*r / (math.sqrt(2 + 4*h*r) + math.sqrt(2)))**2
    old = max(0.0, (old_z - 4*delta)/7)
    assert refined > 0 and old == 0
    print(json.dumps({"ou_shear": shear(),
                      "illustration": {"r": r, "c": 1-delta,
                                       "B_larger_width_over_M2": flatness,
                                       "increment_upper_bound": increment,
                                       "new_bound": refined,
                                       "previous_bound": old},
                      "random_feasible_algebra_cases": random_algebra_checks(),
                      "random_spectrum_checks": random_spectral_checks(),
                      "root_check": "closed form agrees with independent bisection"}, indent=2))


if __name__ == "__main__":
    main()
