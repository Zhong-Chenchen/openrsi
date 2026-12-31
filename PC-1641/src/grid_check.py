"""Independent physical-space quadrature of the challenge and travelling waves.

No sparse convolution routines are imported. Analytic trigonometric derivatives
supply N. The filter is applied by real FFTs. Shape indexes are (x, y).
"""
import json

import numpy as np
from scipy.fft import irfft2, rfft2


real = np.longdouble
pi = np.arccos(real(-1))


def synthesize(modes, shape, viscosity=0, speed=(0, 0)):
    x, y = [2*pi*np.arange(m, dtype=real)/m for m in shape]
    x = x[:, None]
    w, ux, uy, wx, wy, d = np.zeros((6, *shape), dtype=real)
    for k, j, cos_amp, sin_amp in modes:
        phase = k*x + j*y
        cos, sin = np.cos(phase), np.sin(phase)
        value = cos_amp*cos + sin_amp*sin
        deriv = sin_amp*cos - cos_amp*sin
        k2 = k*k + j*j
        w += value
        ux += j*deriv/k2
        uy -= k*deriv/k2
        wx += k*deriv
        wy += j*deriv
        d -= (1 if k2 == 1 else viscosity*k2)*value
    nonlin = -ux*wx - uy*wy
    transport = -speed[0]*wx - speed[1]*wy
    return w, nonlin, transport - nonlin - d, d


def trial(n, beta, sigma):
    a = real(2)*(2*n*n+2*n+1)/(2*n+1)
    md = 2*n*n + a*a
    u = -(real(2)/n - real(2*n)/(4+4*n*n))*n**3 / 4
    v = (real(-3)/(5*n) + real(3*n)/((6*n-1)**2+9*n*n))*(4*n)**4 / 16
    cos_t = (beta+1)/u
    cos_r = (sigma+real(0.75)+9*md/4+51*n*n-3*(beta+1)/4)/v
    return [
        (1, 0, -1, 0), (n, n, 2*n, 0), (n+1, n, a, a),
        (0, n, n, 0), (2, -2*n, n*cos_t, -n*np.sqrt(1-cos_t**2)),
        (2*n, -n, 4*n, 0), (1-6*n, 3*n, 4*n*cos_r, -4*n*np.sqrt(1-cos_r**2)),
    ]


def k_squared(shape):
    x, y = shape
    k = (np.arange(x)+x//2) % x - x//2
    return k[:, None]**2 + np.arange(y//2+1)**2


def apply_filter(z, mask):
    return irfft2(rfft2(z)*mask, s=z.shape)


def variations(w, terms, mask):
    a = apply_filter(w, mask)
    b = apply_filter(w*w, mask)
    rows = []
    for rhs in terms:
        rhs_g = apply_filter(rhs, mask)
        rows.append([4*np.mean(a*a*a*rhs_g),
                     4*np.mean(b*apply_filter(w*rhs, mask)),
                     np.mean(w*w*(w*rhs_g + 3*a*rhs))])
    return np.array(rows)


def challenge():
    modes = [(1, 0, 2, 0), (1, 1, 2, 0), (2, 0, 2, 0)]
    w, nl, _, _ = synthesize(modes, (32, 32))
    rates, = variations(w, [nl], k_squared(w.shape) <= 4)
    err = np.max(abs(rates - [12, -8, 3]))
    assert err < 1e-12
    return dict(derivative=list(rates), max_abs_error=err)


def check_grid(n, shape, beta, sigma, check_filters):
    modes = trial(n, beta, sigma)
    w, nl, forcing, damping = synthesize(modes, shape, real(1)/n**4, (1, np.sqrt(real(2))))
    k2 = k_squared(shape)
    sharp = k2 <= 4**2
    out = {'n': n, 'shape': shape, 'targets': [-1.5, beta, sigma]}
    out['low_force_rms'] = np.sqrt(np.mean(apply_filter(forcing, k2 < (n-4)**2)**2))
    out['global_drift'] = 4*np.mean(w*w*w*nl)
    cut = apply_filter(nl, k2 <= (7*n)**2)
    out['cut_global_drift'] = 4*np.mean(w*w*w*cut)
    out['cut_gap_export'] = -variations(w, [cut], sharp)[0]
    masks = {'sharp': sharp}
    if check_filters:
        # Low harmonics 1 and 2 get distinct nonunit gains. A further Gaussian
        # test uses K=2, so high tails are small but finite on the chosen grid.
        masks['two_gain'] = np.where(k2 == 0, 1, np.where(k2 == 1, real(2)/3,
                                 np.where(k2 == 4, real(1)/5, 0)))
        masks['gaussian'] = np.exp(-k2.astype(real)/8)
    for name, mask in masks.items():
        neg_pi, inj, damp = variations(w, (nl, forcing, damping), mask)
        g1, g2 = real(mask[1, 0]), real(mask[2, 0])
        expected = np.array([-1.5*g1**4, beta*g2**2, sigma*g1])
        out[name] = {'export': -neg_pi, 'I': inj, 'D': damp,
                     'max_export_difference_from_low_formula': max(abs(-neg_pi-expected)),
                     'max_abs_budget_residual': max(abs(neg_pi+inj+damp))}
    return out


def simple(obj):
    if isinstance(obj, np.ndarray):
        return [float(x) for x in obj]
    return float(obj)


def main():
    report = {'challenge': challenge(), 'machine_epsilon': np.finfo(real).eps,
              'resolution': [], 'negative_controls': []}
    n = 16
    for shape in [(14*n, 7*n), (20*n-2, 10*n)]:
        report['negative_controls'].append(check_grid(n, shape, 2, -3, False))
    for shape, beta, sigma in [((480, 250), 2, -3), ((576, 288), 2, -3),
                                ((480, 250), -2, 3)]:
        report['resolution'].append(check_grid(n, shape, beta, sigma, True))
    print(json.dumps(report, default=simple, indent=2))
    # Under-resolved physical products can pass the sum budget while reversing S.
    for row in report['negative_controls']:
        assert row['sharp']['export'][2] > 1e4
        assert abs(row['global_drift']) > 1e6
    for row in report['resolution']:
        assert abs(row['global_drift']) < 1e-5
        assert abs(row['cut_global_drift']) > 1e6
        assert abs(row['cut_gap_export'][2]) > 1e6
        assert row['low_force_rms'] < 1e-9
        for name in ['sharp', 'two_gain', 'gaussian']:
            assert row[name]['max_export_difference_from_low_formula'] < 1e-5
            assert row[name]['max_abs_budget_residual'] < 1e-5


if __name__ == '__main__':
    main()
