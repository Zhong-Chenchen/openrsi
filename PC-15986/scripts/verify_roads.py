#!/usr/bin/env python3
"""Rebuild the sampled road graph with SciPy and independently check grid crossings."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import networkx as nx
import numpy as np
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from shapely.geometry import box, shape
from shapely.ops import transform

import roads_measure as main_measure


def linear_parts(geometry):
    if geometry.geom_type == 'LineString' and not geometry.is_empty:
        return [geometry]
    if hasattr(geometry, 'geoms'):
        return sum((linear_parts(g) for g in geometry.geoms), [])
    return []


def rebuild(classes):
    data = json.loads(Path('.private/inputs/usgs_manhattan_tiger.geojson').read_text())
    projection = Transformer.from_crs(4326, 32618, always_xy=True).transform
    rect = box(-74.03, 40.70, -73.93, 40.82)
    edges = {}
    for feature in data['features']:
        if feature['properties']['CFCC'] not in classes:
            continue
        lines = linear_parts(shape(feature['geometry']).intersection(rect))
        for line in lines:
            points = np.array(transform(projection, line).coords)
            if len(points) < 2:
                continue
            u = tuple(int(round(z)) for z in points[0])
            v = tuple(int(round(z)) for z in points[-1])
            if u == v:
                continue
            length = sum(math.hypot(float(b[0]-a[0]), float(b[1]-a[1]))
                         for a, b in zip(points[:-1], points[1:]))
            if not (math.isfinite(length) and length > 0):
                continue
            key = tuple(sorted((u, v)))
            edges[key] = min(edges.get(key, math.inf), length)
    nodes = sorted({p for edge in edges for p in edge})
    ix = {v: i for i, v in enumerate(nodes)}
    row, col, values = [], [], []
    for (a, b), length in edges.items():
        row.extend([ix[a], ix[b]])
        col.extend([ix[b], ix[a]])
        values.extend([length, length])
    adj = coo_matrix((values, (row, col)), shape=(len(nodes), len(nodes))).tocsr()
    return nodes, adj


def exact_count(points, size, phase):
    cells = set()
    ox, oy = phase
    for a, b in zip(points[:-1], points[1:]):
        x0, y0 = float(a[0])/size+ox, float(a[1])/size+oy
        x1, y1 = float(b[0])/size+ox, float(b[1])/size+oy
        cuts = [0., 1.]
        for z0, z1 in ((x0, x1), (y0, y1)):
            if z0 == z1:
                continue
            for k in range(math.floor(min(z0, z1))+1, math.ceil(max(z0, z1))):
                u = (k-z0)/(z1-z0)
                if 0 < u < 1:
                    cuts.append(u)
        cuts.sort()
        cells.add((math.floor(x0), math.floor(y0)))
        cells.add((math.floor(x1), math.floor(y1)))
        for p, q in zip(cuts[:-1], cuts[1:]):
            s = (p+q)/2
            cells.add((math.floor(x0+(x1-x0)*s), math.floor(y0+(y1-y0)*s)))
    return len(cells)


def independent_box_slope(points):
    count = np.array([[exact_count(points, s, phase) for s in (100., 200., 400., 800.)]
                      for phase in ((0., 0.), (.5, 0.), (0., .5), (.5, .5))])
    x = -np.log([100., 200., 400., 800.])
    y = np.log(count).mean(axis=0)
    return float(np.sum((x-x.mean())*(y-y.mean()))/np.sum((x-x.mean())**2))


def main():
    summary = json.loads(Path('results/roads_summary.json').read_text())
    loc_nodes, loc_all = rebuild({'A41'})
    ncomp, labels = connected_components(loc_all, directed=False)
    largest = np.bincount(labels).argmax()
    indices = np.flatnonzero(labels == largest)
    local_nodes = [loc_nodes[i] for i in indices]
    local = loc_all[indices][:, indices].tocsr()
    broad_nodes, broad = rebuild({'A11', 'A12', 'A15', 'A16', 'A21', 'A25', 'A41', 'A43', 'A45', 'A46', 'A63'})
    broad_index = {n: i for i, n in enumerate(broad_nodes)}
    assert ncomp == summary['graph']['local_component_count']
    assert len(local_nodes) == summary['graph']['local_largest_component_nodes']
    assert local.nnz//2 == summary['graph']['local_largest_component_edges']
    rng = np.random.default_rng(1598610)
    chosen = rng.choice(len(local_nodes), size=400, replace=False)
    destinations = []
    for oi in chosen:
        draw = rng.choice(len(local_nodes)-1, size=20, replace=False)
        destinations.append(np.where(draw >= oi, draw+1, draw))
    by_origin = defaultdict(list)
    with open('.private/road_route_metrics.csv', newline='') as f:
        for r in csv.DictReader(f):
            by_origin[int(r['origin'])].append(r)
    which = []
    groups = {'development': 0, 'holdout': 0}
    for i in range(400):
        if not by_origin[i]:
            continue
        group = by_origin[i][0]['split']
        if groups[group] < 8:
            groups[group] += 1
            which.append(i)
    assert groups == {'development': 8, 'holdout': 8}
    local_dist = dijkstra(local, directed=False, indices=chosen[which])
    broad_chosen = [broad_index[local_nodes[int(chosen[i])]] for i in which]
    broad_dist = dijkstra(broad, directed=False, indices=broad_chosen)
    errors = []
    box_errors = []
    main_local, _, _ = main_measure.build_graphs()
    for j, i in enumerate(which):
        origin = local_nodes[int(chosen[i])]
        observed = by_origin[i]
        k = 0
        box_checked_for_origin = 0
        paths = None
        for d in destinations[i]:
            dest = local_nodes[int(d)]
            euclidean = math.hypot(dest[0]-origin[0], dest[1]-origin[1])
            if not 500 <= euclidean <= 8000:
                continue
            record = observed[k]
            k += 1
            errors.extend([abs(float(record['direct_m'])-euclidean),
                           abs(float(record['local_m'])-local_dist[j, int(d)]),
                           abs(float(record['broader_m'])-broad_dist[j, broad_index[dest]])])
            if record['box_h'] and box_checked_for_origin == 0:
                if paths is None:
                    _, paths = nx.single_source_dijkstra(main_local, origin, weight='weight')
                points = main_measure.path_polyline(main_local, paths[dest])
                box_errors.append(abs(independent_box_slope(points)-float(record['box_h'])))
                box_checked_for_origin += 1
        assert k == len(observed)
    assert max(errors) < 1e-6, max(errors)
    assert len(box_errors) == 16 and max(box_errors) < 1e-10, max(box_errors)
    random = np.random.default_rng(1598612)
    maximum_cell_error = 0
    for _ in range(40):
        points = np.vstack((random.uniform(0, 5000, 2), random.normal(0, 200, (20, 2))))
        points[1:] = points[0]+np.cumsum(points[1:], axis=0)
        for size in (100., 200., 400., 800.):
            for phase in ((0., 0.), (.5, 0.), (0., .5), (.5, .5)):
                c1 = main_measure.cells_on_path(points, size, *phase)
                c2 = exact_count(points, size, phase)
                maximum_cell_error = max(maximum_cell_error, abs(c1-c2))
    assert maximum_cell_error == 0
    q_error = 0.
    for group in ('development', 'holdout'):
        for lo in (500, 2000):
            vals = list(csv.DictReader(open(f'results/roads_bootstrap_{group}_{lo}m.csv', newline='')))
            localvals = np.array([float(r['local_slope']) for r in vals])
            broader = np.array([float(r['broader_slope']) for r in vals])
            rec = summary['groups'][group]['windows'][f'{lo}_to_8000_m']
            q_error = max(q_error, float(np.max(np.abs(np.quantile(localvals, [.025, .975])-
                                                        rec['origin_cluster_bootstrap_95']))))
            q_error = max(q_error, float(np.max(np.abs(np.quantile(broader-localvals, [.025, .975])-
                                                        rec['broader_minus_local_paired_95']))))
        vals = list(csv.DictReader(open(f'results/roads_bootstrap_{group}_box.csv', newline='')))
        hh = np.array([float(r['h']) for r in vals])
        rec = summary['groups'][group]['box_proxy']
        q_error = max(q_error, float(np.max(np.abs(np.quantile(hh, [.025, .975])-
                                                    rec['origin_cluster_bootstrap_95']))))
    assert q_error < 1e-12, q_error
    print(json.dumps({'graph_components': int(ncomp), 'largest_component_nodes': len(local_nodes),
                      'origins_checked_by_split': groups,
                      'path_length_and_chord_comparisons': len(errors),
                      'maximum_distance_difference_m': max(errors),
                      'real_route_box_slopes_checked': len(box_errors),
                      'maximum_box_slope_difference': max(box_errors),
                      'synthetic_polylines': 40, 'synthetic_grid_comparisons': 640,
                      'maximum_synthetic_grid_cell_difference': maximum_cell_error,
                      'max_bootstrap_quantile_difference': q_error}, indent=2))


if __name__ == '__main__':
    main()
