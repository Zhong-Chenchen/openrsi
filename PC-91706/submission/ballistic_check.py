#!/usr/bin/env python3
"""Exact tests of the weak transport algebra and terminal reconstruction.

The inputs below are finite measures and symmetric formal kernels. They are
independent of a PDE integrator and do not certify Euler dynamics.
"""
from fractions import Fraction as F
from itertools import product


def positive(x):
    return max(F(0), x)


def check_flux():
    # Multiply the weak form by 4*pi. The entries stand for F1/p and p F2.
    # Test off-diagonal pairs, for which a direct velocity sum is well-defined.
    sites = [(F(1, 2), F(-7, 3), F(1, 3)),
             (F(1), F(2, 7), F(2, 5)),
             (F(3, 2), F(1, 4), F(4, 15))]
    assert sum(m for r, z, m in sites) == 1
    count = 0
    for scale, order, shift in product([F(1, 4), F(1, 41)], range(1, 5), [-2, 0, 3]):
        direct = F(0)
        symmetric = F(0)
        for i, (r, z, mass) in enumerate(sites):
            y = scale * (z - shift)
            test = y**order / scale
            slope = order * y**(order - 1)
            ur = uz = F(0)
            for j, (rp, zp, other) in enumerate(sites):
                if i == j:
                    continue
                dr, dz = r - rp, z - zp
                first = 1 / (dr**2 + dz**2)
                second = F(3 + i + j, 7)
                ur += 2 * other * first * dz / r
                uz += 2 * other * (-first * dr / r + second / r**2)
                yp = scale * (zp - shift)
                test_p = yp**order / scale
                slope_p = order * yp**(order - 1)
                pair = 2 * (test - test_p) * dz - (r * slope - rp * slope_p) * dr
                symmetric += mass * other * (first * pair + 2 * second * slope)
            direct += mass * (2 * r * test * ur + r**2 * slope * uz)
        assert symmetric == direct
        count += 1
    # Coefficients in (1), omitting the common E/2 and multiplying by 4*pi.
    for numerator in range(101):
        angular = F(numerator, 100)
        assert (3 - 3 * angular) - F(3, 2) * (1 - 2 * angular) == F(3, 2)
    print(f"Direct and symmetrized weak flux: {count} exact comparisons")
    print("Localized virial cancellation: 101 rational angular means")


def integrated_rate(interval_values, limit):
    width = F(1, len(interval_values))
    total = F(0)
    for i, q in enumerate(interval_values):
        total += q * positive(min(limit, (i + 1) * width) - i * width)
    return total


def check_reconstruction():
    records = 0
    polynomial = 0
    negative = 0
    for jumps in product([F(0), F(1, 3), F(3, 4)], repeat=4):
        releases = [(F(i, 4), jump) for i, jump in enumerate(jumps)]
        rates = [sum(jumps[:i + 1]) for i in range(4)]
        for degree in range(1, 6):
            signed = sum(jump * (y**degree - 1) for y, jump in releases)
            flux = -sum(q * (F(i + 1, 4)**degree - F(i, 4)**degree)
                        for i, q in enumerate(rates))
            assert signed == flux
            polynomial += 1
        for length in (11, 67, 1024):
            # Perturb the rescaled endpoint by the allowed O(1/L).
            for shift in (-1, 0, 1):
                endpoint = 1 + F(shift, length)
                measure = [(y, jump / length) for y, jump in releases]
                measure.append((endpoint, 1 - sum(jumps) / length))
                assert sum(mass for y, mass in measure) == 1
                assert all(mass >= 0 for y, mass in measure)
                assert all(0 <= y <= endpoint for y, mass in measure if mass)
                profile = []
                for j in range(17):
                    s = F(j, 16)
                    ramp = sum(length * mass * positive(s * endpoint - positive(y))
                               for y, mass in measure)
                    integral = integrated_rate(rates, s)
                    assert abs(ramp - integral) <= sum(jumps) * abs(endpoint - 1)
                    if shift == 0:
                        assert ramp == integral
                    profile.append(ramp)
                    records += 1
                assert all(x <= y for x, y in zip(profile, profile[1:]))
                assert all(x - 2 * y + z >= 0
                           for x, y, z in zip(profile, profile[1:], profile[2:]))
                for eta in (F(1, 5), F(1, 2), F(3, 4)):
                    lag_mass = sum(mass for y, mass in measure if y <= endpoint - eta)
                    assert length * eta * lag_mass <= profile[-1]
    # A decreasing step in the rate violates positivity against a tent.
    for boundary in range(1, 4):
        values = [F(2)] * boundary + [F(1)] * (4 - boundary)
        tent = [F(int(i == boundary)) for i in range(5)]
        sign = -sum(q * (tent[i + 1] - tent[i]) for i, q in enumerate(values))
        assert sign == -1
        negative += 1
    print(f"Polynomial weak tests at unit endpoint: {polynomial} exact equalities")
    print(f"Terminal ramp samples: {records}, including endpoint perturbations")
    print(f"Negative control for decreasing rates: {negative} rejected tent tests")
    print("PASS: sign, lag threshold, uniform ramp error and convexity on finite models")


if __name__ == "__main__":
    check_flux()
    check_reconstruction()
    print("These checks do not evolve Euler flow or prove the asymptotic theorem.")
