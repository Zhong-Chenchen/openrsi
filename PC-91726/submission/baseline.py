"""Exact-law benchmarks for the discrete Gaussian chain. Python >=3.10."""
from math import ceil, erf, exp, expm1, log, log1p, sqrt


def benchmark(d, h, curvature, start, n, eps=0.1):
    """All d components start at the same value relative to the minimum."""
    log_a = log1p(-h * curvature)
    stationary = 2 / (curvature * (2 - h * curvature))
    v = exp(2 * n * log_a)
    ratio = -expm1(2 * n * log_a)
    mean = exp(n * log_a) * start
    neglog_bc = d * (-log(ratio) / 4 + log1p(-v / 2) / 2
                     + mean**2 / (8 * stationary * (1 - v / 2)))
    spectral_sum = d * v**2
    assert neglog_bc + 1e-12 >= spectral_sum / 16
    window = ceil(3 * log(1 / eps) / (curvature * h))
    assert exp(window * log_a) / sqrt(eps) <= eps
    print(f'd={d} h={h:g} lambda={curvature:g} x_i={start:g} n={n} '
          f'mean_i={mean:.12g} var_i={stationary * ratio:.12g} '
          f'var_inf={stationary:.12g} S={spectral_sum:.12g} '
          f'-logBC={neglog_bc:.12g} PRS_window={window}')
    if start == 0 and d == 1:
        # At the two crossing points of the centered Gaussian densities.
        cross = sqrt(-ratio * log(ratio) / v)
        tv = erf(cross / sqrt(2 * ratio)) - erf(cross / sqrt(2))
        assert -expm1(-neglog_bc) <= tv <= sqrt(-expm1(-2 * neglog_bc))
        print(f'centered scalar TV={tv:.12g}')


if __name__ == '__main__':
    benchmark(1, 0.5, 1, 0, 1)
    benchmark(4096, 0.125, 2, 0, 7)
    benchmark(4096, 0.125, 2, 0.25, 7)
    benchmark(4096, 1e-12, 2, 0, 10**12)
