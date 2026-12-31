"""Exact two-wave Rayleigh quotient from independent bilinear convolutions."""

from fractions import Fraction as F
import json


ZERO = (F(0), F(0))
ONE = (F(1), F(0))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def multiply(a, b):
    return (a[0] * b[0] - a[1] * b[1],
            a[0] * b[1] + a[1] * b[0])


def conjugate(a):
    return (a[0], -a[1])


def scale(a, r):
    return (r * a[0], r * a[1])


def norm2(k):
    return k[0] * k[0] + k[1] * k[1]


def wave_pairs(entries):
    result = {}
    for k, coefficient in entries:
        result[k] = coefficient
        result[(-k[0], -k[1])] = conjugate(coefficient)
    return result


def case(n, moving, theta, psi):
    a = F(2 * (2 * n * n + 2 * n + 1), 2 * n + 1)
    base = wave_pairs([
        ((1, 0), (-F(1, 2), F(0))),
        ((n, n), (F(n), F(0))),
        ((n + 1, n), (a / 2, -a / 2 if moving else F(0))),
        ((0, n), (F(n, 2), F(0))),
        ((2, -2 * n), scale(theta, F(n, 2))),
        ((2 * n, -n), (F(2 * n), F(0))),
        ((1 - 6 * n, 3 * n), scale(psi, F(2 * n))),
    ])
    q = (0, 1)
    k = (1 - 6 * n, 3 * n + 1)
    perturbation = wave_pairs([(q, ONE), (k, scale(psi, -1))])
    derivative = {v: ZERO for v in perturbation}

    # Differentiate each factor of the original quadratic Euler convolution.
    for first, second in ((base, perturbation), (perturbation, base)):
        for p, wp in first.items():
            for t, wt in second.items():
                out = (p[0] + t[0], p[1] + t[1])
                if out not in derivative:
                    continue
                factor = F(p[1] * t[0] - p[0] * t[1], norm2(p))
                derivative[out] = add(derivative[out], scale(multiply(wp, wt), factor))

    nu = F(1, n**4)
    for mode, value in perturbation.items():
        loss = nu * norm2(mode) + (1 - nu) * (norm2(mode) == 1)
        derivative[mode] = add(derivative[mode], scale(value, -loss))
    inner = ZERO
    for mode, value in perturbation.items():
        inner = add(inner, multiply(conjugate(value), derivative[mode]))
    rayleigh = inner[0] / 4
    assert inner[1] == 0
    k2 = norm2(k)
    expected = n * (6 * n - 1) * (1 - F(1, k2)) - (1 + nu * k2) / 2
    assert rayleigh == expected
    assert rayleigh > 0
    assert norm2(k) <= (7 * n)**2
    return {"n": n, "moving": moving, "rayleigh_exact": str(rayleigh),
            "rayleigh_decimal": float(rayleigh), "k_squared": k2}


def main():
    # Rational points on the unit circle avoid floating-point phase arithmetic.
    theta = (F(-5, 13), F(12, 13))
    psi = (F(3, 5), F(4, 5))
    results = [case(n, moving, theta, psi)
               for n in (16, 32, 64, 128) for moving in (False, True)]
    print(json.dumps({"method": "independent exact bilinear convolution",
                      "theta_cos_sin": ["-5/13", "12/13"],
                      "psi_cos_sin": ["3/5", "4/5"],
                      "cases": results}, indent=2))


if __name__ == "__main__":
    main()
