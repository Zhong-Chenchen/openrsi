"""Numerically check the continuous integral used in the inversion note."""

import math


def log_primitive(t, oscillatory):
    log_t = math.log(t)
    h_t = t / log_t
    slope = (log_t - 1) / log_t**2

    def integrand(z):
        u = t - z / slope
        h_u = u / math.log(u)
        factor = 1.0
        if oscillatory:
            factor += math.sin(h_u) / math.sqrt(math.log(u))
        return math.exp(h_u - h_t) / factor

    points = 4000
    step = 40.0 / points
    total = integrand(0) + integrand(40)
    for i in range(1, points):
        total += (4 if i % 2 else 2) * integrand(i * step)
    return h_t - math.log(slope) + math.log(total * step / 3)


def inverse_shift(t, oscillatory):
    q = math.log(2)
    target = log_primitive(t - q, oscillatory) - q
    low, high = 0.0, 4 * math.log(t)
    for _ in range(50):
        middle = (low + high) / 2
        if log_primitive(t - middle, oscillatory) > target:
            low = middle
        else:
            high = middle
    return (low + high) / 2


for t in (1e4, 1e6, 1e8):
    q = math.log(2)
    ell = math.log(t)
    phase = t / ell

    def g(v):
        return (math.sin(v) - math.cos(v)) / 2

    canonical = inverse_shift(t, False)
    oscillating = inverse_shift(t, True)
    prediction = q * ell + 2 * q - math.sqrt(ell) * (g(phase - q) - g(phase))
    print(f"t={t:.0e} canonical residual={canonical - q * ell - 2 * q:.4f} "
          f"oscillatory residual={oscillating - prediction:.4f}")
