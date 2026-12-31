#!/usr/bin/env python3
"""Post-hoc leave-cluster-out and geographic block-size sensitivities."""
import csv
import json
import math
import re
import numpy as np
from pyproj import Transformer
from gdp_bounds import METHODS, boot, coeff, state_split


def main():
    rows = list(csv.DictReader(open('.private/inputs/metro_2013.csv', newline='')))
    rows = [r for r in rows if state_split(re.search(r',_?([A-Z]{2})(?:-|$)', r['city']).group(1)) == 'holdout']
    x = np.log(np.array([float(r['pop']) for r in rows])/1e6)
    y = np.array([float(r['gdp_musd']) for r in rows])
    states = np.array([re.search(r',_?([A-Z]{2})(?:-|$)', r['city']).group(1) for r in rows])
    lon = np.array([float(r['lon']) for r in rows])
    lat = np.array([float(r['lat']) for r in rows])
    px, py = Transformer.from_crs(4326, 2163, always_xy=True).transform(lon, lat)
    rng = np.random.default_rng(1598606)
    out = {'scope': 'post-hoc held-out GDP geographic sensitivity', 'seed': 1598606,
           'leave_one_cluster_out': {}, 'block_bootstrap': {}}
    for width in (250, 500, 1000):
        labels = np.array([f'{math.floor(a/(1000*width))}:{math.floor(b/(1000*width))}'
                           for a, b in zip(px, py)])
        sets = [('state', states)] if width == 500 else []
        sets.append((f'block_{width}km', labels))
        for name, grouping in sets:
            vals = {m: [] for m in METHODS}
            for cluster in np.unique(grouping):
                keep = grouping != cluster
                for method in METHODS:
                    vals[method].append(coeff(method, x[keep], y[keep], np.ones(keep.sum()))[1])
            out['leave_one_cluster_out'][name] = {'clusters': len(set(grouping)),
                'slope_min_max': {m: [float(min(v)), float(max(v))] for m, v in vals.items()}}
        if width != 500:
            out['block_bootstrap'][str(width)] = {'clusters': len(set(labels)), 'models': boot(
                x, y, labels, rng, f'results/gdp_bootstrap_holdout_blocks_{width}km.csv')}
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
