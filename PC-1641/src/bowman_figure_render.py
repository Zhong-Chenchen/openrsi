"""Cross-check printed values by independent Poppler raster readout at 576 dpi."""

import argparse
import hashlib
import json
import math
import subprocess
from itertools import groupby
from pathlib import Path
from statistics import mean

import bowman_figure as vector


# Per page crop origin in pixels, two scan coordinates for major ticks, then
# a lower limit (in labelled units) to exclude legends below the curves.
CROPS = {
    4: (1363, 2513, 48, 1406, 0.121),
    5: (1232, 434, 48, 1408, 6.2),
    9: (1260, 2617, 48, 1410, 0.9),
    10: (1363, 444, 47, 1411, 140),
}


def tick_centers(pixels):
    centers = []
    for _, run in groupby(enumerate(pixels), lambda t: t[1] - t[0]):
        coords = [x for _, x in run]
        if len(coords) >= 3:
            centers.append(mean(coords))
    return centers


def raster_readout(pdf, fig):
    page, _, labels = vector.FIGURES[fig]
    left, top, x_scan, y_scan, floor = CROPS[fig]
    ppm = subprocess.check_output([
        'pdftoppm', '-f', str(page), '-l', str(page), '-singlefile', '-r', '576',
        '-x', str(left), '-y', str(top), '-W', '1680', '-H', '1520', str(pdf)
    ])
    header, dims, depth, pixels = ppm.split(b'\n', 3)
    assert (header, dims, depth) == (b'P6', b'1680 1520', b'255')

    def rgb(x, y):
        i = 3 * (1680 * y + x)
        return pixels[i:i + 3]

    # The scans pass outside the minor ticks. The final x mark and the outer
    # two y marks are the frame. Multiple x columns handle partially hidden ticks.
    xt = tick_centers(x for x in range(1680) if max(rgb(x, y_scan)) < 130)
    yt = tick_centers(y for y in range(1452)
                      if any(max(rgb(x, y)) < 130 for x in range(x_scan - 7, x_scan + 8)))
    assert len(xt) == (4 if fig <= 5 else 5) and len(yt) == len(labels) + 2
    x0, y0 = xt[0], yt[1 + labels[::-1].index(0)]
    sx = (xt[-2] - x0) / (len(xt) - 2)
    sy = (y0 - yt[1]) / labels[-1]
    lo, hi = vector.REFERENCE[int(fig >= 9)]
    start = math.ceil(x0 + sx * math.log10(lo))
    stop = math.floor(x0 + sx * math.log10(hi))
    points = {'pi': [], 'eta': []}
    for x in range(start, stop + 1):
        blue, red = [], []
        for y in range(round(yt[0]) - 4, round(y0 - floor * sy)):
            r, g, b = rgb(x, y)
            if r - max(g, b) > 70:
                red.append(y)
            if b - max(r, g) > 70:
                blue.append(y)
        # The red dash is painted over the blue stroke. Use blue in the gaps
        # only, skipping thin and mixed columns at the ends of the dashes.
        if len(red) >= 6:
            name, center = 'eta', mean(red)
        elif len(blue) >= 6 and not red:
            name, center = 'pi', mean(blue)
        else:
            continue
        points[name].append(((x - x0) / sx, (y0 - center) / sy))
    return sx, sy, stop - start + 1, points


def compare(pdf, fig):
    sx, sy, ncols, points = raster_readout(pdf, fig)
    _, form, labels = vector.FIGURES[fig]
    ticks, pi, eta, zero, _, _ = vector.read_form(pdf, form)
    axes = vector.calibrate(ticks, zero, labels)
    result = {'pixels_per_decade': sx, 'pixels_per_unit': sy, 'window_columns': ncols}
    for name, curve in (('pi', pi), ('eta', eta)):
        errors = []
        for logk, observed in points[name]:
            x = axes['x_at_1'] + axes['x_per_decade'] * logk
            reference = (vector.ordinate(curve, x) - zero) / axes['y_per_unit']
            errors.append(abs(observed - reference))
        result[name] = {'compared_columns': len(errors), 'mean_abs_error_px': mean(errors) * sy,
                        'max_abs_error_px': max(errors) * sy, 'max_abs_error_units': max(errors)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    pdf = parser.parse_args().pdf
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != vector.SHA256:
        parser.error('Provide the author PDF identified in notes/bowman_figure.md')
    result = {'source_sha256': vector.SHA256, 'dpi': 576,
              'figures': {str(i): compare(pdf, i) for i in CROPS}}
    print(json.dumps(vector.compact(result), indent=2))


if __name__ == '__main__':
    main()
