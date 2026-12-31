#!/usr/bin/env python3
"""Model route geometry on the publicly served Manhattan TIGER road sample."""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
from numba import njit
from pyproj import Transformer
from shapely.geometry import box, shape
from shapely.ops import transform

SOURCE = Path('.private/inputs/usgs_manhattan_tiger.geojson')
METRICS = Path('.private/road_route_metrics.csv')
COUNTS = Path('.private/road_graph_counts.json')
WINDOW = (-74.03, 40.70, -73.93, 40.82)
LOCAL = {'A41'}
VEHICLE = {'A11', 'A12', 'A15', 'A16', 'A21', 'A25', 'A41', 'A43', 'A45', 'A46', 'A63'}
SCALES = np.array([100., 200., 400., 800.])
PHASES = ((0., 0.), (.5, 0.), (0., .5), (.5, .5))
SEED, BOOT_SEED = 1598610, 1598611
SALT = 'PC15986-road-origin-20261231:'


@njit(cache=False)
def cells_on_path(points, scale, ox, oy):
    covered = set()
    for i in range(len(points)-1):
        x, y = points[i, 0]/scale+ox, points[i, 1]/scale+oy
        X, Y = points[i+1, 0]/scale+ox, points[i+1, 1]/scale+oy
        col, row = math.floor(x), math.floor(y)
        endcol, endrow = math.floor(X), math.floor(Y)
        covered.add((col, row))
        dx, dy = X-x, Y-y
        if dx > 0:
            sx, tx, stepx = 1, (col+1-x)/dx, 1/dx
        elif dx < 0:
            sx, tx, stepx = -1, (col-x)/dx, -1/dx
        else:
            sx, tx, stepx = 0, math.inf, math.inf
        if dy > 0:
            sy, ty, stepy = 1, (row+1-y)/dy, 1/dy
        elif dy < 0:
            sy, ty, stepy = -1, (row-y)/dy, -1/dy
        else:
            sy, ty, stepy = 0, math.inf, math.inf
        while col != endcol or row != endrow:
            if col == endcol:
                tx = math.inf
            if row == endrow:
                ty = math.inf
            if tx < ty:
                col, tx = col+sx, tx+stepx
            elif ty < tx:
                row, ty = row+sy, ty+stepy
            else:
                col, row, tx, ty = col+sx, row+sy, tx+stepx, ty+stepy
            covered.add((col, row))
    return len(covered)


def box_slope(points):
    counts = np.array([[cells_on_path(points, s, ox, oy) for s in SCALES]
                       for ox, oy in PHASES])
    def fit(y, scales):
        x = -np.log(scales)
        return float(np.dot(x-x.mean(), y-y.mean())/np.dot(x-x.mean(), x-x.mean()))
    y = np.log(counts).mean(axis=0)
    return (fit(y, SCALES), fit(y[:3], SCALES[:3]), fit(y[1:], SCALES[1:]),
            fit(np.log(counts[0]), SCALES), fit(np.log(counts[3]), SCALES))


def components(g):
    if g.is_empty:
        return
    if g.geom_type == 'LineString':
        yield g
    elif hasattr(g, 'geoms'):
        for z in g.geoms:
            yield from components(z)


def add_edge(graph, coords):
    u = tuple(int(round(x)) for x in coords[0])
    v = tuple(int(round(x)) for x in coords[-1])
    if u == v:
        return False
    dist = np.diff(coords, axis=0)
    length = float(np.hypot(dist[:, 0], dist[:, 1]).sum())
    if not (length > 0 and np.isfinite(length)):
        return False
    old = graph.get_edge_data(u, v)
    if old is None or length < old['weight']:
        graph.add_edge(u, v, weight=length, coords=coords, start=u)
    return True


def build_graphs():
    data = json.loads(SOURCE.read_text())
    assert data['type'] == 'FeatureCollection'
    assert len(data['features']) == 8333 and data.get('numberMatched') == 8333
    window = box(*WINDOW)
    projection = Transformer.from_crs(4326, 32618, always_xy=True).transform
    local, broad = nx.Graph(), nx.Graph()
    clipped_parts = {'A41': 0, 'vehicle': 0}
    for feature in data['features']:
        kind = feature['properties']['CFCC']
        if kind not in VEHICLE:
            continue
        g = shape(feature['geometry']).intersection(window)
        for line in components(g):
            if len(line.coords) < 2:
                continue
            points = np.asarray(transform(projection, line).coords, dtype=float)
            if add_edge(broad, points):
                clipped_parts['vehicle'] += 1
            if kind in LOCAL and add_edge(local, points):
                clipped_parts['A41'] += 1
    component = max(nx.connected_components(local), key=len)
    common = local.subgraph(component).copy()
    broader_component = broad.subgraph(nx.node_connected_component(broad, next(iter(component)))).copy()
    assert component <= set(broader_component.nodes)
    graph_info = {'source_features': len(data['features']), 'window_lonlat': list(WINDOW),
                  'local_nodes_before_lcc': local.number_of_nodes(),
                  'local_edges_before_lcc': local.number_of_edges(),
                  'local_component_count': nx.number_connected_components(local),
                  'local_largest_component_nodes': common.number_of_nodes(),
                  'local_largest_component_edges': common.number_of_edges(),
                  'broader_component_nodes': broader_component.number_of_nodes(),
                  'broader_component_edges': broader_component.number_of_edges(),
                  'clipped_feature_parts': clipped_parts}
    return common, broader_component, graph_info


def origin_split(node):
    val = int.from_bytes(hashlib.sha256((SALT+str(node[0])+':'+str(node[1])).encode()).digest()[:8], 'big')
    return 'development' if val < 7*2**64//10 else 'holdout'


def path_polyline(graph, nodes):
    pieces = []
    for a, b in zip(nodes[:-1], nodes[1:]):
        edge = graph[a][b]
        part = edge['coords'] if edge['start'] == a else edge['coords'][::-1]
        pieces.append(part)
    return np.concatenate(pieces, axis=0)


def measure():
    local, broad, info = build_graphs()
    nodes = sorted(local.nodes)
    rng = np.random.default_rng(SEED)
    indices = rng.choice(len(nodes), size=400, replace=False)
    selected_origins = [nodes[i] for i in indices]
    with METRICS.open('w', newline='') as f:
        fields = ['origin', 'split', 'direct_m', 'local_m', 'broader_m', 'box_h',
                  'box_short', 'box_long', 'box_phase0', 'box_phasehalf']
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for i, origin in enumerate(selected_origins):
            candidates = rng.choice(len(nodes)-1, size=20, replace=False)
            # Uniform over all nodes other than this origin, without materializing a new list.
            oi = int(indices[i])
            candidates = np.where(candidates >= oi, candidates+1, candidates)
            dlocal, paths = nx.single_source_dijkstra(local, origin, weight='weight')
            dbroad = nx.single_source_dijkstra_path_length(broad, origin, weight='weight')
            for dest_index in candidates:
                dest = nodes[int(dest_index)]
                direct = math.hypot(dest[0]-origin[0], dest[1]-origin[1])
                if not (500 <= direct <= 8000):
                    continue
                a, b = dlocal[dest], dbroad[dest]
                assert b <= a + 1e-8
                h = ('', '', '', '', '')
                if direct >= 3200:
                    points = path_polyline(local, paths[dest])
                    h = box_slope(points)
                w.writerow({'origin': i, 'split': origin_split(origin), 'direct_m': direct,
                            'local_m': a, 'broader_m': b, 'box_h': h[0],
                            'box_short': h[1], 'box_long': h[2], 'box_phase0': h[3],
                            'box_phasehalf': h[4]})
            if (i+1) % 50 == 0:
                print(f'processed {i+1}/400 origins', file=sys.stderr, flush=True)
    COUNTS.write_text(json.dumps(info, indent=2) + '\n')
    return info


def summarize(info):
    rows = list(csv.DictReader(METRICS.open(newline='')))
    rng = np.random.default_rng(BOOT_SEED)
    result = {'sampling_seed': SEED, 'bootstrap_seed': BOOT_SEED, 'bootstrap_replicates': 2000,
              'study_window': WINDOW, 'origin_split_salt': SALT, 'graph': info, 'groups': {}}
    for group in ('development', 'holdout'):
        group_rows = [r for r in rows if r['split'] == group]
        users = sorted({int(r['origin']) for r in group_rows})
        record = {'origins': len(users), 'routes': len(group_rows), 'windows': {}}
        for lo in (500., 2000.):
            moments = []
            for u in users:
                obs = [r for r in group_rows if int(r['origin']) == u and float(r['direct_m']) >= lo]
                if not obs:
                    continue
                x = np.log(np.array([float(r['direct_m'])/1000 for r in obs]))
                v = np.log(np.array([float(r['local_m'])/1000 for r in obs]))
                broad = np.log(np.array([float(r['broader_m'])/1000 for r in obs]))
                moments.append([len(obs), x.sum(), v.sum(), (x*x).sum(), (x*v).sum(),
                                broad.sum(), (x*broad).sum()])
            moments = np.array(moments)
            def slope(m, wider=False):
                n, sx, sy, xx, xy, sy_b, xy_b = np.sum(m, axis=0)
                if wider:
                    sy, xy = sy_b, xy_b
                return (xy-sx*sy/n)/(xx-sx*sx/n)
            draw = rng.integers(0, len(moments), size=(2000, len(moments)))
            estimates = np.array([slope(moments[z]) for z in draw])
            estimates_b = np.array([slope(moments[z], True) for z in draw])
            with open(f'results/roads_bootstrap_{group}_{int(lo)}m.csv', 'w', newline='') as out:
                wr = csv.writer(out)
                wr.writerow(['replicate', 'local_slope', 'broader_slope'])
                wr.writerows((k, a, b) for k, (a, b) in enumerate(zip(estimates, estimates_b)))
            record['windows'][f'{int(lo)}_to_8000_m'] = {
                'routes': int(moments[:, 0].sum()), 'origin_clusters': len(moments),
                'length_vs_chord_log_slope': float(slope(moments)),
                'origin_cluster_bootstrap_95': np.quantile(estimates, [.025, .975]).tolist(),
                'broader_graph_log_slope': float(slope(moments, True)),
                'broader_minus_local_paired_95': np.quantile(estimates_b-estimates, [.025, .975]).tolist()}
        b_origins = []
        for u in users:
            rr = [r for r in group_rows if int(r['origin']) == u and r['box_h']]
            if rr:
                b_origins.append([np.mean([float(r[key]) for r in rr])
                                  for key in ('box_h', 'box_short', 'box_long', 'box_phase0', 'box_phasehalf')])
        vals = np.array(b_origins)
        ix = rng.integers(0, len(vals), size=(2000, len(vals)))
        samples = vals[ix].mean(axis=1)
        selected = [r for r in group_rows if r['box_h']]
        ratios = [float(r['broader_m'])/float(r['local_m']) for r in group_rows]
        with open(f'results/roads_bootstrap_{group}_box.csv', 'w', newline='') as out:
            wr = csv.writer(out)
            wr.writerow(['replicate', 'h', 'short', 'long', 'phase0', 'phasehalf'])
            wr.writerows((k, *v) for k, v in enumerate(samples))
        record['box_proxy'] = {'origin_clusters': len(vals), 'routes': len(selected),
            'mean_equal_origin_h': float(vals[:, 0].mean()),
            'origin_cluster_bootstrap_95': np.quantile(samples[:, 0], [.025, .975]).tolist(),
            'mean_short_scale_h': float(vals[:, 1].mean()), 'mean_long_scale_h': float(vals[:, 2].mean()),
            'short_minus_long_paired_95': np.quantile(samples[:, 1]-samples[:, 2], [.025, .975]).tolist(),
            'mean_phase0_h': float(vals[:, 3].mean()), 'mean_phasehalf_h': float(vals[:, 4].mean()),
            'phase0_minus_half_paired_95': np.quantile(samples[:, 3]-samples[:, 4], [.025, .975]).tolist()}
        record['mean_local_path_km'] = float(np.mean([float(r['local_m']) for r in group_rows])/1000)
        record['median_local_path_km'] = float(np.median([float(r['local_m']) for r in group_rows])/1000)
        record['mean_broader_over_local_length'] = float(np.mean(ratios))
        result['groups'][group] = record
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--reuse', action='store_true')
    args = p.parse_args()
    info = json.loads(COUNTS.read_text()) if args.reuse else measure()
    print(json.dumps(summarize(info), indent=2))


if __name__ == '__main__':
    main()
