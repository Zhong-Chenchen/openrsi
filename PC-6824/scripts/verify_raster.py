#!/usr/bin/env python3
"""Digitize the OQMD panel of arXiv:2406.06489 using visible pixels only."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np
from PIL import Image


PDF_SHA256 = '62414499c28181d487d921f5f6c4d43de67e417f5a76ec122fd9ef78421c6b8a'
ROOT = Path(__file__).resolve().parents[1]


def render(pdf, work):
    """Use the original RGB and opacity layers for Fig. 5e, Poppler for S19."""
    subprocess.run(['pdfimages', '-f', '8', '-l', '8', '-png', pdf, work / 'p8'], check=True)
    with Image.open(work / 'p8-000.png') as rgb, Image.open(work / 'p8-001.png') as mask:
        image = Image.composite(rgb, Image.new('RGB', rgb.size, 'white'), mask)
        image.save(work / 'panel.png')
    subprocess.run([
        'pdftoppm', '-f', '29', '-l', '29', '-r', '864', '-singlefile',
        '-x', '2880', '-y', '5650', '-W', '1970', '-H', '1990', '-png',
        pdf, work / 'supplement',
    ], check=True)


def centers(values):
    pixels = np.flatnonzero(values < 125)
    groups = np.split(pixels, np.flatnonzero(np.diff(pixels) > 1) + 1)
    return np.array([g.mean() for g in groups])


def calibration(rgb, supplement):
    # Major and minor tick centers on the bottom and left margins. Exclude
    # the opposite edges (left and top spines), whose labels are implicit.
    left, bottom = (58, 1941) if supplement else (207, 865)
    x = centers(rgb[bottom, left:, 0]) + left
    y = centers(rgb[:, left, 0])
    xvalues = np.r_[[60, 70, 80, 90], np.outer(10.**np.arange(2, 6), np.arange(1, 10)).ravel(), 1e6]
    yvalues = np.r_[2., 1., np.outer([0.1, 0.01], np.arange(9, 0, -1)).ravel()]
    if x.size != xvalues.size or y.size != yvalues.size:
        raise ValueError('Tick counts changed. Check Poppler output and scan lines.')
    axes, residuals, major_axes = [], [], []
    for pos, vals, start in [(x, xvalues, 4), (y, yvalues, 1)]:
        logs = np.log10(vals)
        axis = np.polyfit(logs[1:], pos[1:], 1)
        axes.append(axis)
        residuals.append(np.max(abs(pos[1:] - np.polyval(axis, logs[1:]))))
        major_axes.append(np.polyfit(logs[start::9], pos[start::9], 1))
    if max(residuals) > 1.0:
        raise ValueError('Axis residual above one pixel')
    return np.array(axes), residuals, np.array(major_axes)


def units(pixels, axis):
    return 10.**((pixels - axis[1]) / axis[0])


def box_counts(mask, width):
    """Orange pixel count in each square window, via an integral image."""
    table = np.zeros((mask.shape[0] + 1, mask.shape[1] + 1), dtype=np.int32)
    table[1:, 1:] = mask.cumsum(1, dtype=np.int32).cumsum(0, dtype=np.int32)
    return (table[width:, width:] + table[:-width, :-width]
            - table[:-width, width:] - table[width:, :-width])


def orange_squares(rgb, supplement):
    width, edge, stop = (80, 10, 920) if supplement else (36, 4, 412)
    orange = np.all(rgb[:stop] == np.array([255, 127, 14], dtype=np.uint8), axis=2)
    inside = width - 2 * edge
    scores = box_counts(orange, width) - box_counts(orange, inside)[edge:-edge, edge:-edge]
    area = width**2 - inside**2
    radius = (width - 1) / 2
    points = []
    while scores.max() >= 0.65 * area:
        y, x = np.unravel_index(scores.argmax(), scores.shape)
        points.append([x + radius, y + radius, scores[y, x] / area])
        half = width // 2
        scores[max(0, y-half):y+half, max(0, x-half):x+half] = 0
    if supplement:
        # Other curves cover most of the first square in S19. Inspect the
        # isolated leftmost marker region separately (top-left pixel indices).
        region = scores[510:553, 62:103]
        y, x = np.unravel_index(region.argmax(), region.shape)
        points.append([x + 62 + radius, y + 510 + radius, region[y, x] / area])
    points = np.array(sorted(points))
    if len(points) != 11 or points[:, 2].min() < 0.35 or np.any(np.diff(points[:, 0]) < 10):
        raise ValueError('Square template mismatch. Inspect rendered images.')
    return points, orange


def dashed_id(rgb, knots, axes, supplement, min_width=5, short=False):
    """Fit the visible dashed centerline at the H abscissae in log-log space."""
    scale = abs(axes[1, 0]) / 360.7 if supplement else 1.0
    y, x = np.where(rgb.max(axis=2) < 60)
    # A broad diagonal band excludes the frame and legend. The first S19
    # segment has no usable full-width columns due to overlapping curves.
    model_knots = np.delete(knots, [8, 9]) if short else knots.copy()
    if supplement:
        model_knots = model_knots[1:]
    endpoints = np.polyval(axes[1], np.log10([0.47, 0.020]))
    guide = np.interp(x, knots[[0, -1]], endpoints)
    keep = (x >= model_knots[0]) & (x <= model_knots[-1]) & (abs(y - guide) < 42 * scale)
    columns, index, width = np.unique(x[keep], return_inverse=True, return_counts=True)
    mean_y = np.bincount(index, weights=y[keep]) / width
    use = width >= min_width * scale
    columns, mean_y = columns[use], mean_y[use]
    basis = np.column_stack([np.interp(columns, model_knots, v) for v in np.eye(len(model_knots))])
    # Iteratively reweighted least squares with a Huber cutoff of 0.35
    # native pixels limits the influence of clipped dashes and error bars.
    weight = np.ones_like(mean_y)
    for _ in range(8):
        fit, _, rank, _ = np.linalg.lstsq(weight[:, None] * basis, weight * mean_y, rcond=None)
        if rank < len(model_knots):
            raise ValueError('The dashed curve has insufficient visible support')
        residual = abs(mean_y - basis @ fit)
        weight = np.sqrt(np.minimum(1., 0.35 * scale / np.maximum(1e-6, residual)))
    values = units(np.interp(knots, model_knots, fit, left=np.nan), axes[1])
    diagnostics = dict(columns=len(columns), first_column=int(columns[0]),
                       abs_residual_px=np.percentile(residual, [50, 95, 100]).tolist())
    return values, diagnostics


def protrusions(orange, markers, yaxis):
    """Only exposed segments outside each 36-pixel outline, in native pixels."""
    visible = []
    for index, (x, y, _) in enumerate(markers, 1):
        lo, hi = int(y) - 36, int(y) + 37
        covered = orange[lo:hi, int(x)-1:int(x)+3].sum(axis=1) >= 2
        for side, step in [('upper', -1), ('lower', 1)]:
            cursor = int(y + step * 18.5) - lo
            count = 0
            while 0 <= cursor < len(covered) and covered[cursor]:
                count += 1
                cursor += step
            if count:
                last = lo + cursor - step
                visible.append(dict(row=index, side=side, outside_px=count, last_px=last,
                                    endpoint=float(units(last, yaxis))))
    return visible


def measure(path, supplement):
    with Image.open(path) as image:
        rgb = np.asarray(image.convert('RGB'))
    axes, residuals, major_axes = calibration(rgb, supplement)
    points, orange = orange_squares(rgb, supplement)
    x, y = points[:, 0], points[:, 1]
    n, h = units(x, axes[0]), units(y, axes[1])
    identifier, diag = dashed_id(rgb, x, axes, supplement)
    variants = [dashed_id(rgb, x, axes, supplement, w, short)[0]
                for w, short in [(4, False), (6, False), (5, True)]]
    tbody = []
    for i in range(len(n)):
        id_value = None if np.isnan(identifier[i]) else float(identifier[i])
        tbody.append([*points[i].tolist(), float(n[i]), float(h[i]), id_value])
    result = dict(axes=axes.tolist(), max_tick_residual_px=residuals,
                  major_only_max_relative_change=[float(max(abs(units(p, a) / v - 1)))
                                                  for p, a, v in zip([x, y], major_axes, [n, h])],
                  columns=['x_px', 'y_px', 'orange_coverage', 'n', 'H_MAE', 'ID_at_H_n'], rows=tbody,
                  trough_row=int(np.argmin(h)) + 1, H_last_over_min=float(h[-1] / h.min()),
                  ID_diagnostics=diag,
                  ID_variant_max_relative_changes=[float(np.nanmax(abs(v / identifier - 1))) for v in variants])
    if not supplement:
        result['exposed_orange_stems'] = protrusions(orange, points, axes[1])
        result['reading_factors'] = {label: float(10.**(delta / abs(axes[axis, 0])))
                                     for label, delta, axis in [('n', 1.5, 0), ('H', 1.5, 1),
                                                               ('H_ratio', 3, 1), ('ID', 4, 1), ('ID_first', 9, 1)]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', type=Path, default=ROOT / 'local/web/2406.06489.pdf')
    parser.add_argument('--run', default='audit', help='Subfolder name inside local/raster_check')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.run):
        parser.error('Invalid run name')
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest() != PDF_SHA256:
        parser.error('Expected the inspected 31-page PDF. See evidence/raster-check.md.')
    work = ROOT / 'local/raster_check' / args.run
    work.mkdir(parents=True, exist_ok=True)
    os.environ.update(TMPDIR=str(work), XDG_CACHE_HOME=str(work))
    render(args.pdf, work)
    result = dict(pdf_sha256=PDF_SHA256, figure_5e=measure(work / 'panel.png', False),
                  S19=measure(work / 'supplement.png', True))
    p, s = [np.array(item['rows'], dtype=float) for item in (result['figure_5e'], result['S19'])]
    result['max_abs_relative_difference_S19_over_5e'] = np.nanmax(abs(s[:, 3:] / p[:, 3:] - 1), axis=0).tolist()
    report = json.dumps(result, indent=2, allow_nan=False) + '\n'
    (work / 'result.json').write_text(report)
    print(report, end='')


if __name__ == '__main__':
    main()
