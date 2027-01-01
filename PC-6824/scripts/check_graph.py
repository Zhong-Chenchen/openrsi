"""Check periodic graph topology and displacements without loading energy labels."""
from __future__ import annotations

import argparse
import hashlib
import json
import resource
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from crystal_graph import CrystalGraphs, _edges


def brute_force(frac, raw, k):
    """Enumerate a symmetric box guaranteed to contain the entire search ball.

    The native code uses JARVIS's asymmetric range. Here a different bound follows
    from projecting displacements onto columns of the raw inverse lattice.
    """
    lattice = np.round(raw, 5)
    sites = frac @ lattice
    inverse = np.linalg.inv(raw)
    spread = np.ptp(sites @ inverse, axis=0)
    longest = max(round(v, 6) for v in np.linalg.norm(lattice, axis=1).tolist())
    radius = 8.0
    while True:
        span = np.ceil(radius * np.linalg.norm(inverse, axis=0) + spread).astype(int)
        images = np.indices(2 * span + 1).reshape(3, -1).T - span
        translations = images.astype(float) @ raw
        translated = (translations[:, None, :] + sites).reshape(-1, 3)
        keys = set()
        relaxed = set()
        stats = Counter()
        closest = np.inf
        smallest_gap = np.inf
        for i, site in enumerate(sites):
            distance = np.sqrt(np.sum((translated - site) ** 2, axis=1))
            allowed = (distance > 0.15) & (distance <= radius)
            order = np.sort(distance[allowed])
            if len(order) < k:
                break
            closest = min(closest, order[0])
            threshold = order[k - 1]
            extra = order[k:] - threshold
            stats['exact_boundary_tie_sites'] += int(np.any(extra == 0))
            gaps = extra[extra > 0]
            if len(gaps):
                smallest_gap = min(smallest_gap, gaps[0])
                stats['near_boundary_8ulp_sites'] += int(gaps[0] <= 8 * np.spacing(threshold))
                stats['near_boundary_1e-10_sites'] += int(gaps[0] <= 1e-10)
            for pos in np.flatnonzero(allowed & (distance <= threshold + 1e-10)):
                image_index, j = divmod(int(pos), len(frac))
                shift = images[image_index]
                if i > j:
                    shift = -shift
                key = (min(i, j), max(i, j), *shift.tolist())
                relaxed.add(key)
                if distance[pos] <= threshold:
                    keys.add(key)
        else:
            stats['relaxed_extra_directed_edges'] = 2 * len(relaxed - keys)
            stats['expanded_radius_crystals'] = int(radius > 8)
            return sorted(keys), stats, float(closest), float(smallest_gap), radius
        radius = longest if longest > radius else radius * 2


def compare(frac, raw, k, edges, name):
    src, dst, r = edges
    assert src.dtype == dst.dtype == np.int64 and r.dtype == np.float32
    assert src.shape == dst.shape == (len(r),) and r.shape == (len(src), 3)
    assert np.all((0 <= src) & (src < len(frac)))
    assert np.all(np.bincount(src, minlength=len(frac)) >= k)
    assert np.array_equal(src[::2], dst[1::2]) and np.array_equal(dst[::2], src[1::2])
    assert np.array_equal(r[::2], -r[1::2])
    assert np.all(src[::2] <= dst[::2])
    lattice = np.round(raw, 5)
    u, v = src[::2], dst[::2]
    shifts = r[::2].astype(float) @ np.linalg.inv(lattice) + frac[u] - frac[v]
    nearest = np.rint(shifts)
    image_error = float(np.max(np.abs(shifts - nearest)))
    assert image_error < 1e-4, (name, image_error)
    actual = [tuple(row) for row in np.column_stack((u, v, nearest.astype(np.int64))).tolist()]
    reference, stats, closest, gap, radius = brute_force(frac, raw, k)
    if reference != actual:
        missing = sorted(set(reference) - set(actual))[:8]
        extra = sorted(set(actual) - set(reference))[:8]
        raise AssertionError((name, len(reference), len(actual), 'missing', missing, 'extra', extra))
    ref = np.array([np.dot((frac[b] + image) - frac[a], lattice)
                    for a, b, *image in reference])
    error = np.abs(r[::2].astype(float) - ref)
    stats['differing_float32_components'] = int(np.count_nonzero(r[::2] != ref.astype(np.float32)))
    assert np.allclose(r[::2], ref, rtol=1e-7, atol=1e-12), name
    stats.update(crystals=1, atoms=len(frac), directed_edges=len(src),
                 directed_self_images=int(np.sum(src == dst)))
    return stats, {'image_error': image_error, 'cartesian_error': float(error.max()),
                   'radius': radius, 'closest': closest, 'positive_gap': gap}


def fixtures():
    origin = np.zeros((1, 3))
    yield 'cubic_tie', origin, np.eye(3) * 4, 12
    yield 'bcc_reciprocal_pair', np.array([[0., 0., 0.], [.5, .5, .5]]), np.eye(3) * 4, 8
    yield 'expand_twice', origin, np.diag([10., 11., 14.]), 12
    yield 'bond_tol', np.array([[0., 0., 0.], [.15, 0., 0.], [.1500000001, 0., 0.]]), np.diag([1., 9., 9.]), 1
    yield 'ulp_split', np.array([[0., 0., 0.], [np.nextafter(.5, 1.), 0., 0.]]), np.eye(3) * 4, 1
    frac = np.array([[.93, .1, .1], [.01, .95, .3], [.71, .7, .99]])
    cell = np.array([[3.200006, 0., 0.], [3.101006, .74, 0.], [3.12, .11, 4.15]])
    yield 'skewed', frac, cell, 12
    yield 'left_handed', frac, cell[[1, 0, 2]], 12


def inspect_rows(graphs, rows, ids, has_h):
    stats = Counter()
    maxima = Counter()
    closest = []
    within_cell = []
    alt_closest = []
    gaps = []
    digest = hashlib.sha256()
    near_examples = []
    for i in rows:
        start, stop = graphs.ptr[i:i + 2]
        frac = graphs.frac[start:stop]
        z, src, dst, r = graphs[i]
        assert z.dtype == np.int64 and np.array_equal(z, graphs.z[start:stop])
        assert (1 in z) == has_h[i]
        result, bounds = compare(frac, graphs.cell[i], graphs.k, (src, dst, r), i)
        stats.update(result)
        stats['with_h'] += int(has_h[i])
        for key in ('image_error', 'cartesian_error', 'radius'):
            maxima[key] = max(maxima[key], bounds[key])
        gaps.append(bounds['positive_gap'])
        if len(near_examples) < 5 and result['near_boundary_8ulp_sites']:
            near_examples.append({'row': int(i), 'entry_id': int(ids[i]),
                                  'min_gap_A': bounds['positive_gap'],
                                  'relaxed_extra_edges': result['relaxed_extra_directed_edges']})
        if len(frac) > 1:
            a, b = np.triu_indices(len(frac), 1)
            pair = frac[a] - frac[b]
            within_cell.append(float(np.min(np.linalg.norm(pair @ graphs.cell[i], axis=1))))
            alt_closest.append(float(np.min(np.linalg.norm(pair, axis=1))))
            closest.append(bounds['closest'])
        for arr in (np.array([i, ids[i], len(z), len(src)], dtype='<i8'), z, src, dst, r):
            digest.update(arr.tobytes())
    return {'totals': dict(stats), 'max': dict(maxima), 'min_positive_gap_A': min(gaps),
            'near_examples': near_examples, 'multi_site_crystals': len(closest),
            'median_closest_eligible_periodic_A': float(np.median(closest)),
            'median_closest_if_fractional_in_cell_A': float(np.median(within_cell)),
            'median_closest_if_cartesian_in_cell_A': float(np.median(alt_closest)),
            'structure_graph_sha256': digest.hexdigest()}


def scan_geometry(graphs):
    """Find extreme rows with bounded memory before selecting oracle test cases."""
    minima = graphs.frac.min(axis=0)
    maxima = graphs.frac.max(axis=0)
    assert np.all(minima >= 0) and np.all(maxima < 1)
    extremes = {}
    for start in range(0, len(graphs), 16_384):
        cell = np.round(graphs.cell[start:start + 16_384], 5)
        n = np.diff(graphs.ptr[start:start + len(cell) + 1])
        lengths = np.linalg.norm(cell, axis=2)
        normals = np.cross(cell[:, [1, 2, 0]], cell[:, [2, 0, 1]])
        volume = np.abs(np.sum(cell[:, 0, :] * normals[:, 0, :], axis=1))
        assert np.all(volume > 0)
        reciprocal = np.round(2 * np.pi * normals / volume[:, None, None], 5)
        extent = np.ceil(8.15 * np.round(np.linalg.norm(reciprocal, axis=2), 6) / (2 * np.pi))
        metrics = {'sites': n, 'volume_per_site': volume / n,
                   'length_ratio': lengths.max(axis=1) / lengths.min(axis=1),
                   'orthogonality_defect': np.prod(lengths, axis=1) / volume,
                   'image_sites_upper': np.prod(2 * extent + 1, axis=1) * n}
        for name, values in metrics.items():
            for side, arg in (('min', np.argmin), ('max', np.argmax)):
                pos = int(arg(values))
                value = float(values[pos])
                key = f'{name}_{side}'
                if key not in extremes or arg([extremes[key]['value'], value]) == 1:
                    extremes[key] = {'row': start + pos, 'value': value}
    return {'crystals': len(graphs), 'sites': len(graphs.frac), 'min': minima.tolist(),
            'max': maxima.tolist(), 'extremes': extremes}


def benchmark(graphs, count, seed):
    rows = np.random.default_rng(seed).choice(len(graphs), count, replace=False)
    wall = time.perf_counter()
    cpu = time.process_time()
    edges = sum(len(graphs[i][1]) for i in rows)
    elapsed = time.perf_counter() - wall
    return {'crystals': count, 'directed_edges': edges, 'wall_s': elapsed,
            'cpu_s': time.process_time() - cpu, 'crystals_per_wall_s': count / elapsed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=Path('local/oqmd'))
    parser.add_argument('--per-group', type=int, default=128)
    parser.add_argument('--benchmark', type=int, default=10000)
    parser.add_argument('--seed', type=int, default=6824)
    parser.add_argument('--scan', action='store_true', help='scan all structural metadata')
    args = parser.parse_args()
    result = {'utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version.split()[0],
              'numpy': np.__version__, 'seed': args.seed, 'per_group': args.per_group}
    graphs = CrystalGraphs(args.cache)
    ids = np.load(args.cache / 'ids.npy', mmap_mode='r')
    has_h = np.load(args.cache / 'has_h.npy', mmap_mode='r')
    result['fixtures'] = {}
    for name, frac, cell, k in fixtures():
        stats, bounds = compare(frac, cell, k, _edges(frac, cell, k), name)
        result['fixtures'][name] = [stats['directed_edges'], bounds['radius'],
                                    stats['relaxed_extra_directed_edges']]
    assert result['fixtures']['cubic_tie'] == [36, 8., 0]
    assert result['fixtures']['bcc_reciprocal_pair'] == [16, 8., 0]
    assert result['fixtures']['expand_twice'][1] == 28.
    assert result['fixtures']['ulp_split'] == [2, 8., 2]
    rng = np.random.default_rng(args.seed)
    random_rows = np.concatenate([rng.choice(np.flatnonzero(has_h == flag), args.per_group,
                                             replace=False) for flag in (False, True)])
    result['stratified'] = inspect_rows(graphs, random_rows, ids, has_h)
    targeted = [0, 1, 99, 291130, 732718, 666451, 261287, 251536, len(graphs) - 1]
    if args.scan:
        result['geometry'] = scan_geometry(graphs)
        targeted += [item['row'] for item in result['geometry']['extremes'].values()]
        targeted = list(dict.fromkeys(targeted))
    result['targeted_rows'] = targeted
    result['targeted'] = inspect_rows(graphs, targeted, ids, has_h)
    result['benchmark'] = benchmark(graphs, args.benchmark, args.seed)
    result['max_rss_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
