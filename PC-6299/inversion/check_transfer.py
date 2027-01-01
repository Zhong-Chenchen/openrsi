"""Independent scoring on raw Ewald blocks using exact integration of linear splines."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean, stdev

import numpy as np


def reference_bins(filename, radial):
    blocks = defaultdict(lambda: defaultdict(list))
    with filename.open() as stream:
        for row in csv.DictReader(stream):
            key = ((float(row['r_low']), float(row['r_high'])) if radial
                   else round(float(row['k']), 8))
            blocks[int(row['block'])][key].append(float(row['g' if radial else 'S']))
    keys = sorted(blocks[0])
    keep = ([x for x in keys if .8 <= fmean(x) <= 5.5] if radial
            else [x for x in keys if .5 <= x <= 7])
    assert sorted(blocks) == list(range(len(blocks)))
    assert all(sorted(block) == keys for block in blocks.values())
    return keep, [[fmean(blocks[i][x]) for x in keep] for i in range(len(blocks))]


def integrate(radii, function, lo, hi):
    # Split at every grid knot. Simpson's rule is exact for r times a linear function.
    knots = [lo, *radii[(lo < radii) & (radii < hi)], hi]
    integral = 0.
    for a, b in zip(knots, knots[1:]):
        points = np.array([a, (a + b) / 2, b])
        first, middle, last = points * np.interp(points, radii, function)
        integral += (b - a) * (first + 4 * middle + last) / 6.
    return 2 * integral / (hi**2 - lo**2)


def check(folder, predictions_name="blind_predictions.json"):
    rows = json.loads((folder / predictions_name).read_text())['blind']
    assert [(r['gamma'], r['blocks']) for r in rows] == [(20, 10), (60, 6)]
    for row in rows:
        coupling = row['gamma']
        arrays = np.genfromtxt(folder / f'prediction_{coupling}.csv', delimiter=',', names=True)
        assert len(arrays) == 768
        for key, suffix in [('g', '_g.csv'), ('S', '_sk.csv')]:
            coordinates, obs = reference_bins(Path(row['data'] + suffix), key == 'g')
            assert len(obs) == row['blocks']
            target = [fmean(column) for column in zip(*obs, strict=True)]
            def projected(label):
                values = arrays[key + '_' + label]
                if key == 'S':
                    return np.interp(coordinates, arrays['k'], values)
                return [integrate(arrays['r'], values, *bounds) for bounds in coordinates]
            def mse(curve, block):
                return fmean((x - y)**2 for x, y in zip(curve, block, strict=True))
            hnc, bridge = projected('hnc'), projected('bridge')
            gains = [mse(hnc, block) - mse(bridge, block) for block in obs]
            assert min(gains) > 0
            assert math.isclose(fmean(gains), mse(hnc, target) - mse(bridge, target), abs_tol=1e-14)
            original = row['annular'][key]
            differences = np.abs(np.array(gains) - original['block_mse_gains'])
            assert differences.max() < (5e-5 if key == 'g' else 1e-12)
            print('Gamma', coupling, key, 'bins', len(target), 'blocks', len(obs),
                  'exact-spline RMSE', math.sqrt(mse(hnc, target)), math.sqrt(mse(bridge, target)),
                  'min gain', min(gains), 'mean', fmean(gains),
                  'descriptive SEM', stdev(gains)/math.sqrt(len(gains)),
                  'max gain difference vs quadrature', differences.max())
    print('PASS all 32 paired block improvements, also for arbitrary convex block means')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--predictions', default='blind_predictions.json')
    assert __debug__
    args = parser.parse_args()
    check(args.folder, args.predictions)
