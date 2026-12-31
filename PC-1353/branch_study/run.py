"""Reproduce the pilot and evaluate fixed-topology branches on sparse time blocks."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from ctypes import CDLL, c_char_p, c_double, c_int, c_uint64, create_string_buffer
from hashlib import sha256
import csv
import json
from pathlib import Path
import sys
import time

import numpy as np
from numpy.ctypeslib import ndpointer
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'src'))
from branch import MODES, graph_audit, initial_mesh, region_msds
from disorder import check_segment
from history import load_history
from joint import SCALE
from mc import DIAM, potential


FRAMES = 144
BLOCKS = np.array([0, 5, 10, 15], dtype=np.int32)
SKIPS = np.r_[0, (np.diff(BLOCKS) - 1) * FRAMES].astype(np.int32)
SEEDS = range(135320, 135335)


def digest(path):
    h = sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def rows_from_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def dump_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def baseline_check(start, seed):
    run = ROOT / '.private/runs/series' / f'{start}-{seed}'
    spec = json.loads((run / 'spec.json').read_text())
    folder = run / 'T0'
    record = json.loads((folder / 'complete.json').read_text())
    if (spec['seed'], spec['start'], spec['pins'], record['gamma'], record['stride']) != (
            seed, start, 7, 85.47008547008546, 4):
        raise ValueError(f'Unexpected baseline specification for {run}')
    measured = check_segment(folder, 16, record, spec['pins'])
    table = rows_from_csv(ROOT / 'results/series' / f'{start}-{seed}' / 'mobility.csv')
    chosen = [r for r in table if r['stage'] == '0' and r['bins'] == 'PRL'
              and r['label'] == 'origin' and r['tau'] == '16']
    if len(chosen) != 1:
        raise ValueError(f'Missing baseline mobility row for {run}')
    for name in ('near', 'far', 'excess'):
        np.testing.assert_allclose(measured[name], float(chosen[0][name]), rtol=0, atol=1e-8)
    return {'start': start, 'seed': seed, 'near': measured['near'],
            'far': measured['far'], 'excess': measured['excess'],
            'source_sha256': record['frame_data_sha256']}


def sparse_kernel(starts, spec, record, mode):
    meshes, edges = zip(*(initial_mesh(state) for state in starts))
    initial = np.ascontiguousarray(meshes, dtype=np.int32)
    blocks, n, _ = starts.shape
    saved = np.empty((blocks, FRAMES, n, 2), dtype=np.float64)
    events = np.empty((600000, 10), dtype=np.int32)
    stats = np.empty((blocks, 10), dtype=np.float64)
    error = create_string_buffer(256)
    native = CDLL(str(HERE / 'branch_sparse.so')).branch
    f64 = ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    i32 = ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    native.argtypes = [c_int, c_int, c_double, c_double, c_double, c_double, c_uint64,
                       c_int, c_int, c_int, c_int, i32, f64, i32, f64, i32, c_int,
                       f64, c_char_p]
    native.restype = c_int
    rows = native(n, spec['pins'], np.sqrt(n), record['gamma'], spec['width'],
                  spec['cutoff'], record['seed'], blocks, FRAMES, record['stride'],
                  MODES.index(mode), SKIPS, starts, initial, saved, events, len(events),
                  stats, error)
    if rows < 0:
        raise RuntimeError(error.value.decode())
    return saved, events[:rows].copy(), stats, edges


def block_measures(starts, ends, pins):
    n = starts.shape[1]
    box = np.sqrt(n)
    distance = cKDTree(starts[0, :pins] % box, boxsize=box).query(
        starts[:, pins:] % box)[0]
    displacement = np.sum((ends[:, pins:] - starts[:, pins:]) ** 2, axis=2) / SCALE
    metrics = {}
    for name, mask in [('near', distance < 8 * DIAM), ('far', distance > 24 * DIAM)]:
        counts = mask.sum(axis=1)
        sums = np.where(mask, displacement, 0).sum(axis=1)
        if np.any(counts == 0):
            raise ValueError(f'Empty {name} band in a selected block')
        metrics[name] = float(sums.sum() / counts.sum())
        metrics[name + '_block_counts'] = counts.tolist()
        metrics[name + '_block_sums'] = sums.tolist()
    metrics['excess'] = metrics['near'] - metrics['far']
    return metrics


def task(folder, modes, pilot=False, remaining=False):
    started = time.monotonic()
    folder = Path(folder)
    spec = json.loads((folder.parent / 'spec.json').read_text())
    record = json.loads((folder / 'complete.json').read_text())
    if record['gamma'] != 85.47008547008546 or record['stride'] != 4:
        raise ValueError(f'Unexpected coupling or stride in {folder}')
    positions = np.load(folder / 'positions.npy', mmap_mode='r')
    if sha256(memoryview(positions).cast('B')).hexdigest() != record['frame_data_sha256']:
        raise ValueError(f'Trajectory digest mismatch in {folder}')
    first = np.load(folder / 'equilibrated.npy')
    starts = np.stack([first if b == 0 else positions[b * FRAMES - 1] for b in BLOCKS])
    reference = np.stack([positions[b * FRAMES:(b + 1) * FRAMES] for b in BLOCKS])
    pins = spec['pins']
    np.testing.assert_array_equal(reference[:, :, :pins],
                                  np.broadcast_to(first[:pins], reference[:, :, :pins].shape))
    expected = region_msds(starts, reference[:, -1], pins)
    open_measures = block_measures(starts, reference[:, -1], pins)
    for name in ('near', 'far'):
        np.testing.assert_allclose(expected[name], open_measures[name], atol=1e-12, rtol=0)

    if pilot:
        full_starts = np.concatenate([first[None], positions[FRAMES - 1:15 * FRAMES:FRAMES]])
        full_reference = positions.reshape(16, FRAMES, *positions.shape[1:])
        full_open = region_msds(full_starts, full_reference[:, -1], pins)
        pilot_rows = rows_from_csv(ROOT / 'results/branch-pilot-filtered.csv')

    name = f"{spec['start']}-{spec['seed']}"
    directory = 'pilot' if pilot else 'series'
    if remaining:
        directory += '_remaining'
    base = HERE / directory / name
    for mode in modes:
        out = base / mode
        done = out / 'complete.json'
        if done.exists():
            stored = json.loads(done.read_text())
            if (stored['source_sha256'] != record['frame_data_sha256']
                    or stored['binary_sha256'] != digest(HERE / 'branch_sparse.so')):
                raise ValueError(f'Stale cached branch in {out}')
            continue
        mode_started = time.monotonic()
        saved, event_log, stats, edges = sparse_kernel(starts, spec, record, mode)
        if mode == 'open':
            np.testing.assert_array_equal(saved, reference)
        np.testing.assert_array_equal(saved[:, :, :pins],
                                      np.broadcast_to(first[:pins], saved[:, :, :pins].shape))
        energies = [potential(y, record['gamma']) - potential(x, record['gamma'])
                    for x, y in zip(starts, saved[:, -1])]
        residual = float(np.max(np.abs(np.asarray(energies) - stats[:, 6])))
        if residual > 1e-6:
            raise ArithmeticError(f'Energy audit failed for {out}: {residual}')
        if mode == 'open':
            all_edges = load_history(folder)[0]
            graph_reference = np.concatenate(
                [all_edges[b * FRAMES:(b + 1) * FRAMES] for b in BLOCKS])
        else:
            graph_reference = None
        checks, swaps = graph_audit(edges, saved, event_log, stats, spec, record,
                                    mode, graph_reference, False)
        actual = block_measures(starts, saved[:, -1], pins)
        if pilot and mode != 'open':
            pilot_path = folder / 'branches' / f'{mode}-16x144'
            cached = np.load(pilot_path / 'positions.npy', mmap_mode='r')
            np.testing.assert_array_equal(saved, cached[BLOCKS])
            full_filtered = region_msds(full_starts, cached[:, -1], pins)
            previous = [r for r in pilot_rows if r['start'] == spec['start']
                        and r['stage'] == '1' and r['mode'] == mode]
            if len(previous) != 1:
                raise ValueError(f'Missing pilot row for {out}')
            for band in ('near', 'far'):
                np.testing.assert_allclose(full_filtered[band], float(previous[0][band]),
                                           atol=1e-9, rtol=0)
                np.testing.assert_allclose(full_open[band], float(previous[0]['open_' + band]),
                                           atol=1e-9, rtol=0)

        out.mkdir(parents=True, exist_ok=True)
        np.save(out / 'events.npy', event_log, allow_pickle=False)
        np.save(out / 'stats.npy', stats, allow_pickle=False)
        np.save(out / 'endpoints.npy', saved[:, -1], allow_pickle=False)
        result = {'start': spec['start'], 'seed': spec['seed'], 'stage': int(folder.name[1:]),
                  'gamma': record['gamma'], 'mode': mode, 'tau': 16, 'blocks': BLOCKS.tolist(),
                  'skipped_frames': SKIPS.tolist(), 'source_sha256': record['frame_data_sha256'],
                  'binary_sha256': digest(HERE / 'branch_sparse.so'), 'measure': actual,
                  'open_measure': open_measures, 'attempts': int((len(starts) * FRAMES *
                      record['stride'] * (positions.shape[1] - pins))),
                  'graph_proposals': int(stats[:, 2].sum()), 'vetoes': int(stats[:, 4].sum()),
                  'accepted': int(stats[:, 5].sum()), 'accepted_swaps': swaps,
                  'graph_checks': checks, 'energy_error': residual,
                  'pilot_full_trace_matches': bool(pilot and mode != 'open'),
                  'open_source_matches': bool(mode == 'open'),
                  'events_sha256': digest(out / 'events.npy'),
                  'stats_sha256': digest(out / 'stats.npy'),
                  'endpoints_sha256': digest(out / 'endpoints.npy'),
                  'elapsed_s': time.monotonic() - mode_started}
        dump_json(done, result)
        print(name, mode, 'near', round(actual['near'], 6), 'far', round(actual['far'], 6),
              'vetoes', result['vetoes'], 'checks', checks,
              'seconds', round(result['elapsed_s'], 1), flush=True)
    return {'name': name, 'elapsed_s': time.monotonic() - started}


def main():
    global BLOCKS, SKIPS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['baseline', 'pilot', 'series'])
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--modes', nargs='+', choices=MODES,
                        default=['open', 'isolated', 'frozen'])
    parser.add_argument('--remaining', action='store_true',
                        help='Use the 12 blocks omitted by the initial four-block grid')
    args = parser.parse_args()
    if args.remaining:
        BLOCKS = np.array([i for i in range(16) if i not in (0, 5, 10, 15)], dtype=np.int32)
        SKIPS = np.r_[BLOCKS[0] * FRAMES, (np.diff(BLOCKS) - 1) * FRAMES].astype(np.int32)
    if args.action == 'baseline':
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs = [pool.submit(baseline_check, start, seed)
                    for seed in SEEDS for start in ('offsite', 'lattice')]
            results = [future.result() for future in as_completed(jobs)]
        results.sort(key=lambda x: (x['seed'], x['start']))
        dump_json(HERE / 'baseline_check.json', results)
        for start in ('offsite', 'lattice'):
            subset = [r for r in results if r['start'] == start]
            print(start, 'baseline mean near, far, excess',
                  *(round(np.mean([r[k] for r in subset]), 9)
                    for k in ('near', 'far', 'excess')), flush=True)
        return
    if args.action == 'pilot':
        folders = [ROOT / f'.private/runs/pilot-{start}/T1' for start in ('off', 'lat')]
    else:
        folders = [ROOT / f'.private/runs/series/{start}-{seed}/T0'
                   for seed in SEEDS for start in ('offsite', 'lattice')]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(task, folder, args.modes, args.action == 'pilot', args.remaining)
                for folder in folders]
        for future in as_completed(jobs):
            print('completed', future.result(), flush=True)


if __name__ == '__main__':
    main()
