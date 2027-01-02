"""Offline independent checks. Run with python3 -I -B submission/verify.py."""
import itertools
import json
import math
import statistics
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_script(name):
    return subprocess.run(
        [sys.executable, '-I', '-B', str(HERE / name)],
        check=True, text=True, capture_output=True,
    ).stdout


def standard_normal_moment(k):
    if k % 2:
        return 0
    return math.prod(range(1, k, 2))


def check_polynomials():
    # Unnormalized monic He_k, coefficients in ascending order.
    a = Q(3, 4)
    noise_variance = 1 - a * a
    poly = [1]
    for k in range(19):
        norm_sq = sum(x * y * standard_normal_moment(i + j)
                      for i, x in enumerate(poly) for j, y in enumerate(poly))
        assert norm_sq == math.factorial(k)
        evolved = [Q(0)] * (k + 1)
        for i, coefficient in enumerate(poly):
            for j in range(i + 1):
                moment = standard_normal_moment(i - j)
                evolved[j] += (coefficient * math.comb(i, j) * a**j
                               * noise_variance**((i - j) // 2) * moment)
        assert evolved == [a**k * value for value in poly]
        # x He_k - He_k' = He_(k+1), the inverse-derivative identity in §3.
        next_poly = [0] + poly
        for j in range(1, k + 1):
            next_poly[j - 1] -= j * poly[j]
        poly = next_poly
    print('PASS exact Gaussian moments, norms and OU action on He_0 through He_18')


def check_bounds():
    a, M, K = Q(3, 4), Q(1, 5), Q(3, 25)
    assert 1 - a**2 == 2 * Q(7, 32)
    assert (a - M, a + M) == (Q(11, 20), Q(19, 20))
    assert 1 - (a - M) == Q(9, 20) < Q(1, 2)
    # pi < 4, sin x <= x, cos x >= 1 - x^2/2.
    angle = Q(1, 5000)
    tangent = angle / (1 - angle**2 / 2)
    root_lower = Q(86, 100)
    assert root_lower**2 < a
    b_max = Q(16, 100)
    assert (1 - a) / (2 * root_lower) + tangent / a < b_max
    assert (1 - a) * (1 + tangent) * (1 + b_max) / a < 1
    assert max((1 + a) * tangent, a * (1 + b_max) * angle) < Q(1, 1000)
    assert a * b_max == K
    assert a**4 * (1 + b_max**2) < Q(3, 5)**2
    assert a**2 * (1 + b_max**2) < 1
    assert 400 * sum((1 - a)**k / k for k in range(1, 9)) > 115
    assert Q(142, 100)**2 > 2
    assert 2 * Q(142, 100) / 10 + Q(2, 100) < Q(31, 100)
    series = Q(3, 5) / (1 - Q(3, 5))**2
    y_ratio = K + Q(1, 1000) * series / Q(2, 5)
    cross = 2 * K * Q(1, 1000) * series / Q(2, 5)**2
    assert y_ratio < Q(13, 100) and cross < Q(6, 1000)
    margin = M**2 - Q(13, 100)**2 - 2 * M * Q(6, 1000)
    assert margin == Q(207, 10000)
    # The TV lower bound follows from 1-exp(-x) >= x/(1+x) and e < 3.
    assert Q(1, 16 * 9 + 1) > Q(1, 1000)
    assert Q(1, 2) < Q(999, 1000)**2
    print(f'PASS rational bounds for slopes, rotations, clipping and TV, jet margin={margin}')


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def check_interpolation():
    # Small rational data, separate from the asymptotic family. The two
    # tangential vectors are orthogonal to the respective displacements.
    M = Q(1, 5)
    z = (-3, -1, 1, 3)
    u, v = (3, 1, -1, -3), (1, -3, 3, -1)
    zero = (0,) * 4
    data = [(zero, zero), (z, zero)]
    for radius, cosine, sine in [(Q(1, 16), 1, 0), (Q(1, 32), Q(9999, 10001), Q(200, 10001))]:
        x = tuple(t + radius * (cosine * p + sine * q) for t, p, q in zip(z, u, v))
        y = tuple(radius * (-sine * p + cosine * q) / 10 for p, q in zip(u, v))
        data.append((x, y))
    count = 0
    for (x, y), (other_x, other_y) in itertools.product(data, repeat=2):
        for order in itertools.permutations(range(4)):
            xp = tuple(other_x[i] for i in order)
            yp = tuple(other_y[i] for i in order)
            dx, dy = sub(xp, x), sub(yp, y)
            p = tuple(M * t + g for t, g in zip(x, y))
            pp = tuple(M * t + g for t, g in zip(xp, yp))
            dp = sub(pp, p)
            signed = M**2 * dot(dx, dx) - dot(dy, dy) - 2 * M * (dot(y, dx) + dot(yp, dx))
            conjugate = 4 * M * (M * (dot(xp, xp) - dot(x, x)) / 2 - dot(p, dx)) - dot(dp, dp)
            assert signed == conjugate and signed >= 0
            if order == (0, 1, 2, 3):
                sorted_slack = signed
            assert signed >= sorted_slack
            count += 1
    print(f'PASS exact four-coordinate fixture, {count} ordered relative permutation checks')


def check_quantiles():
    # B=1 on the left half-line, -1 on the right. Its perturbed CDF has
    # an elementary piecewise inverse. Check both sides and a moving kink.
    normal = statistics.NormalDist()
    residuals = []
    for delta in (0.01, 0.001, 0.0001):
        largest = 0.0
        for j in range(-400, 401):
            x = j / 100
            p = normal.cdf(x)
            if p <= (1 + delta) / 2:
                q = normal.inv_cdf(p / (1 + delta))
            else:
                q = -normal.inv_cdf(normal.cdf(-x) / (1 - delta))
            derivative = -normal.cdf(-abs(x)) / normal.pdf(x)
            largest = max(largest, abs(q - x - delta * derivative))
        assert largest < 2 * delta**2
        residuals.append(round(largest / delta**2, 4))
    print('PASS piecewise density quantiles, max error / delta^2 at 1e-2,1e-3,1e-4', residuals)


def check_profile(report):
    # Recover b from the desired next vector by inverting the diagonal
    # Gaussian operator, independently of the trigonometric formula.
    a, steps = 0.75, 10000
    values = []
    for index in range(steps):
        theta = math.pi * index / (2 * steps)
        psi = math.pi * (index + 1) / (2 * steps)
        old = (math.cos(theta), math.sin(theta))
        target = (math.cos(psi), math.sin(psi) / a)
        b = dot((-old[1], old[0]), target) / dot(old, target)
        values.append(b)
    rotation = report['ideal_rotation']
    assert abs(max(values) - rotation['b_max']) < 1e-10
    assert abs(min(values) - rotation['b_min']) < 1e-10
    assert rotation['gradient_jump_at_junction'] < 0.001
    assert rotation['max_gradient_jump_in_plane'] < 0.001
    print('PASS inverse diagonal rotation on all 10000 steps')
    # Independent maximization of the difference of centered interval masses.
    normal = statistics.NormalDist()

    def tv(t):
        scale = math.sqrt(-math.expm1(-2 * t))

        def interval_gap(x):
            return 2 * (normal.cdf(x / scale) - normal.cdf(x))

        left, right = 0.0, 8.0
        for _ in range(100):
            x, y = (2 * left + right) / 3, (left + 2 * right) / 3
            if interval_gap(x) < interval_gap(y):
                left = x
            else:
                right = y
        return interval_gap((left + right) / 2)

    profile = report['limiting_profile']
    assert abs(tv(0.25) - profile['tv_at_T_over_4']) < 1e-9
    assert abs(tv(0.50) - profile['tv_at_T_over_2']) < 1e-9
    assert tv(0.25) < 0.999 and tv(0.50) > 0.001
    tau = profile['tau']
    assert abs(math.log(4 / 3) * (tau - 200)**2 / steps - 1) < 1e-9
    for level, time in profile['mixing_time_over_m_limit'].items():
        if abs(time - tau) < 1e-7:
            assert tv(tau / 81608) < float(level)
        else:
            assert time > tau and abs(tv(time / 81608) - float(level)) < 1e-9
    print('PASS Gaussian TV by interval maximization and all five inverse levels')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run verification with assertions enabled.')
    print('PC-91726 | local reproducibility checks | expert review')
    print('Python', sys.version.split()[0], '| standard library | lead checks use no random samples')
    print(run_script('baseline.py'), end='')
    generated = run_script('diagnostics.py')
    print(generated, end='')
    assert generated == (HERE / 'results.json').read_text(encoding='utf-8')
    print('PASS regenerated results.json byte for byte')
    check_bounds()
    check_polynomials()
    check_interpolation()
    check_quantiles()
    check_profile(json.loads(generated))
    print('Supplementary blind AI audit | seed 91726 | main construction and baseline scope')
    blind_output = run_script('blind-review/check.py')
    print(blind_output, end='')
    assert blind_output == (HERE / 'blind-review/check-output.txt').read_text(encoding='utf-8')
    print('PASS independent blind-audit output reproduced byte for byte')
    print('All local checks passed. The mathematical argument is in solution.md and profile.md.')
