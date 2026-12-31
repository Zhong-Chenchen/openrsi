"""Measure sparse transfer-plot baselines in Bowman's 2013 author PDF.

Usage: python3 -B src/bowman_figure.py .private/refs/t4.pdf
Requires qpdf. No extraction of DNS samples is implied.
"""

import argparse
import hashlib
import json
import math
import re
import subprocess
from bisect import bisect_left
from itertools import pairwise
from pathlib import Path


SHA256 = 'ff64b64edba8144f26ff1d22a70a7957e9b5450718e9d67ed85a74380b4fc9ab'
# Page, form object, y tick sequence (including the printed 0 and highest tick).
FIGURES = {
    4: (7, 62, [0, 0.1, 0.2]),
    5: (8, 63, list(range(-4, 15, 2))),
    9: (10, 73, [i / 10 for i in range(-1, 11)]),
    10: (11, 74, [0, 100]),
}
# The reference intervals come from the *spectral* checks in Figs. 3 and 8.
REFERENCE = (10, 65), (51, 200)
PROBES = (
    (1, 5, 10, 15, 20, 30, 40, 50, 65, 100, 160, 200, 250, 260, 300, 500),
    (1, 5, 10, 15, 30, 51, 75, 100, 150, 200, 300, 450, 500, 550, 700, 1000),
)
# Vertices near the forcing jump. x calibration errors are magnified by steep
# line segments, so report actual vertices here instead of interpolating.
JUMP_INDICES = (1, 2, 3), (19, 20, 21)


def read_form(pdf, number):
    raw = subprocess.check_output([
        'qpdf', f'--show-object={number}', '--filtered-stream-data', str(pdf)
    ])
    lines = [line.strip() for line in raw.decode('latin1').splitlines()]
    strokes = '\n'.join(lines).split('\nS\n')
    assert len(strokes) == 8 and ' cm' not in '\n'.join(lines)
    axes, blue, red, zero, blue_key, red_key, _, _ = strokes
    assert all('0 0 1 SCN' in s for s in (blue, blue_key))
    assert all('1 0 0 SCN' in s for s in (red, red_key))
    assert '[]0 d' in axes and ' d' not in blue and '[]0 d' in blue_key
    width = float(re.search(r'([0-9.]+) w', blue)[1])
    dash = re.search(r'\[([0-9.]+) ([0-9.]+) \]0 d', red)
    assert dash[1] == dash[2] and ' w' not in red

    def vertices(stroke):
        data = [line.split() for line in stroke.splitlines() if line.endswith((' m', ' l'))]
        return [(float(x), float(y)) for x, y, _ in data]

    ticks = vertices(axes)
    pi, eta, baseline = map(vertices, (blue, red, zero))
    for stroke, curve in ((blue, pi), (red, eta)):
        assert stroke.count(' m') == 1 and stroke.count(' l') == len(curve) - 1
        assert ' c' not in stroke and all(a < b for (a, _), (b, _) in pairwise(curve))
    assert len(baseline) == 2 and baseline[0][1] == baseline[1][1]
    assert {x for x, _ in pi} <= {x for x, _ in eta}
    assert all([curve[0][0], curve[-1][0]] == [x for x, _ in baseline] for curve in (pi, eta))
    return ticks, pi, eta, baseline[0][1], width, float(dash[1])


def calibrate(ticks, zero, labels):
    # Major ticks are 5.49–5.77 PDF points long, minor ticks 2.74–2.89.
    # All positions must occur on opposite sides of the frame.
    def marks(vertical, lower, upper):
        values = []
        for a, b in zip(ticks[::2], ticks[1::2]):
            coord = 0 if vertical else 1
            if a[coord] == b[coord] and lower < math.dist(a, b) < upper:
                values.append(a[coord])
        assert all(values.count(v) == 2 for v in values)
        return sorted(set(values))

    xm, ym = marks(True, 5, 6), marks(False, 5, 6)
    xn, yn = marks(True, 2, 3), marks(False, 2, 3)
    assert len(ym) == len(labels) and ym[labels.index(0)] == zero
    sx = (xm[-1] - xm[0]) / (len(xm) - 1)
    sy = (ym[-1] - zero) / labels[-1]
    x_errors = [p - xm[0] - sx * i for i, p in enumerate(xm)]
    for i, p in enumerate(xn):
        x_errors.append(p - xm[0] - sx * (i // 8 + math.log10(2 + i % 8)))
    y_errors = [p - zero - sy * v for p, v in zip(ym, labels)]
    step = labels[1] - labels[0]
    for i, p in enumerate(yn):
        y_errors.append(p - zero - sy * (labels[0] + (i - 0.5) * step))
    dx, dy = max(map(abs, x_errors)), max(map(abs, y_errors))
    assert max(dx, dy) < 0.003
    return {'x_at_1': xm[0], 'x_per_decade': sx, 'y_at_0': zero, 'y_per_unit': sy,
            'x_tick_counts': [len(xm), len(xn)], 'y_tick_counts': [len(ym), len(yn)],
            'max_tick_error_pt': [dx, dy]}


def ordinate(curve, x):
    """Evaluate a piecewise linear curve in its native log(k) graph coordinates."""
    i = bisect_left(curve, (x,))
    if i < len(curve) and curve[i][0] == x:
        return curve[i][1]
    assert 0 < i < len(curve)
    (x0, y0), (x1, y1) = curve[i - 1:i + 1]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def overlap_fraction(knots, differences, threshold):
    """Fraction of log-width where centerlines differ by at most threshold."""
    covered = 0.0
    for (a, b), (u, v) in zip(pairwise(knots), pairwise(differences)):
        if u == v:
            fraction = float(abs(u) <= threshold)
        else:
            lower, upper = sorted(((-threshold - u) / (v - u), (threshold - u) / (v - u)))
            fraction = max(0, min(1, upper) - max(0, lower))
        covered += fraction * (b - a)
    return covered / (knots[-1] - knots[0])


def measure(pdf, fig):
    page, form, labels = FIGURES[fig]
    ticks, pi, eta, zero, width, dash = read_form(pdf, form)
    axes = calibrate(ticks, zero, labels)
    x0, sx, sy = axes['x_at_1'], axes['x_per_decade'], axes['y_per_unit']
    case = int(fig >= 9)
    lo, hi = REFERENCE[case]

    def abscissa(k):
        return x0 + sx * math.log10(k)

    def pair_at(x):
        return [(ordinate(c, x) - zero) / sy for c in (pi, eta)]

    # Inspect a regular half-integer grid hypothesis using every red-path point.
    grid_error = max(abs(x - abscissa(i + 0.5)) for i, (x, _) in enumerate(eta) if i)
    assert grid_error < 0.003 and eta[0][0] == x0
    markers = []
    for i in (*JUMP_INDICES[case], len(eta) - 1):
        x = eta[i][0]
        assert (x, ordinate(pi, x)) in pi
        markers.append({'k_from_ticks': 10 ** ((x - x0) / sx), 'pi_eta': pair_at(x)})

    a, b = abscissa(lo), abscissa(hi)
    # All blue abscissae occur among the red vertices. Use the union including
    # both window boundaries so extrema and trapezoids are exact on the polylines.
    knots = [a, *(x for x, _ in eta if a < x < b), b]
    values = [pair_at(x) for x in knots]
    gaps = [p - e for p, e in values]
    window = {'k': [lo, hi], 'max_abs_gap': max(map(abs, gaps)),
              'within_one_width': overlap_fraction(knots, gaps, width / sy),
              'within_half_width': overlap_fraction(knots, gaps, width / (2 * sy))}
    for j, (name, curve) in enumerate((('pi', pi), ('eta', eta))):
        yy = [v[j] for v in values]
        area = math.fsum((v - u) * (p + q) / 2 for (u, v), (p, q) in zip(pairwise(knots), pairwise(yy)))
        # Combined coordinate perturbation of 0.01 graph points in x and y.
        slope = max(abs((v - u) / (d - c)) for (c, u), (d, v) in pairwise(curve)
                    if c <= b + 0.01 and d >= a - 0.01)
        endpoint_shift = max(abs(pair_at(abscissa(k + shift))[j] - pair_at(abscissa(k))[j])
                             for k in (lo, hi) for shift in (-0.5, 0.5))
        window[name] = {'mean_dlogk': area / (b - a), 'range': [min(yy), max(yy)],
                        'endpoints': [yy[0], yy[-1]], 'jitter_0.01pt_bound': 0.01 * (1 + slope) / sy,
                        'max_endpoint_shift_half_shell': endpoint_shift}
    return {'page': page, 'form': form, 'axes_pt': axes, 'width_pt': width, 'red_dash_pt': dash,
            'vertical_halfwidth': width / (2 * sy), 'vertex_counts': [len(pi), len(eta)],
            'red_half_grid_max_error_pt': grid_error, 'reference': window,
            'samples_pi_eta': {str(k): pair_at(abscissa(k)) for k in PROBES[case]},
            'jump_and_terminal_vertices': markers}


def compact(obj):
    if isinstance(obj, dict):
        return {key: compact(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [compact(value) for value in obj]
    return round(obj, 8) if isinstance(obj, float) else obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    pdf = parser.parse_args().pdf
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != SHA256:
        parser.error('This extraction targets the author PDF identified in notes/bowman_figure.md')
    result = {'source_sha256': SHA256,
              'quantity': 'PDF path readouts in printed units, ordered [blue Pi, red eta]',
              'figures': {str(i): measure(pdf, i) for i in FIGURES}}
    print(json.dumps(compact(result), indent=2))


if __name__ == '__main__':
    main()
