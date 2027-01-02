"""Deterministic diagnostics for the ideal Hermite path and the limiting profile.

The path is evaluated in log radius, without constructing a vector of size d.
All output is JSON. Only the Python standard library is needed.
"""
import json
import math

A = 0.75
J = 10_000
PREFIX = 200
B = 8 * (J + PREFIX + 1)
ANGLE = math.pi / (2 * J)


def rotation(step):
    """Return b, k in plane coordinates, and log(c/a**j) on plane j."""
    theta = step * ANGLE
    psi = theta + ANGLE
    cosine, sine = math.cos(theta), math.sin(theta)
    b = ((cosine * math.sin(psi) - A * sine * math.cos(psi))
         / (A * cosine * math.cos(psi) + sine * math.sin(psi)))
    gradient = (-A * b * sine, A * b * cosine)
    w = (cosine - b * sine, sine + b * cosine)
    factor = math.hypot(A * w[0], A * A * w[1])
    return b, gradient, math.log(factor)


def path_report():
    steps = [rotation(i) for i in range(J)]
    jumps = [math.dist(a[1], b[1]) for a, b in zip(steps, steps[1:])]
    first, last = steps[0][1], steps[-1][1]
    junction = math.dist((*last, 0.0), (0.0, *first))
    # With p complete planes, sum j over the planes before multiplying by J.
    per_plane = math.fsum(s[2] for s in steps)
    examples = []
    for m in (64, 256, 1024, 4096):
        count = m - 1
        log_variance_gap = 2 * PREFIX * m * math.log(A)
        log_radius = log_variance_gap - math.log1p(math.sqrt(-math.expm1(log_variance_gap)))
        log_radius += count * per_plane + math.log(A) * J * count * (count + 1) / 2
        examples.append({'m': m, 'log_terminal_radius_over_m_squared': round(log_radius / m**2, 8)})
    return {
        'b_min': round(min(s[0] for s in steps), 11),
        'b_max': round(max(s[0] for s in steps), 11),
        'max_gradient_jump_in_plane': round(max(jumps), 11),
        'gradient_jump_at_junction': round(junction, 11),
        'terminal_path': examples,
        'terminal_limit': round(math.log(A) * J / 2, 8),
    }


def scalar_tv(t):
    """Total variation of N(0,1-exp(-2t)) versus N(0,1)."""
    q = -math.expm1(-2 * t)
    if q == 1:
        return 0.0
    crossing = math.sqrt(-q * math.log(q) / (1 - q))
    return math.erf(crossing / math.sqrt(2 * q)) - math.erf(crossing / math.sqrt(2))


def inverse_tv(level):
    lo, hi = 0.0, 10.0
    for _ in range(90):
        mid = (lo + hi) / 2
        if scalar_tv(mid) > level:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def profile_report():
    tau = PREFIX + math.sqrt(J / abs(math.log(A)))
    levels = (0.999, 0.9, 0.5, 0.1, 0.001)
    times = {level: max(tau, B * inverse_tv(level)) for level in levels}
    return {
        'tau': round(tau, 9),
        'right_limit_at_tau': round(scalar_tv(tau / B), 10),
        'tv_at_T_over_4': round(scalar_tv(0.25), 10),
        'tv_at_T_over_2': round(scalar_tv(0.50), 10),
        'mixing_time_over_m_limit': {str(u): round(t, 8) for u, t in times.items()},
        'ratio_limit_at_epsilon_0.001': round(times[0.001] / times[0.999], 8),
    }


if __name__ == '__main__':
    report = {
        'parameters': {'a': A, 'J': J, 'N_over_m': PREFIX, 'T_over_m': B},
        'ideal_rotation': path_report(),
        'limiting_profile': profile_report(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
