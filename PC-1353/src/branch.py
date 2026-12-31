"""Paired topology-filtered continuations. All counterfactuals restart at the same states."""
import argparse
from ctypes import CDLL, c_char_p, c_double, c_int, c_uint64, create_string_buffer
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np
from numpy.ctypeslib import ndpointer
from scipy.spatial import cKDTree

from assess import write_csv
from history import canonical_edges, load_history
from joint import SCALE
from mc import ROOT, DIAM, periodic, potential
from simulate import save_array, stamp, write_json
from topology import defect_labels, torus_bonds


MODES = ('open', 'frozen', 'charge', 'isolated')


def initial_mesh(x):
    n = len(x)
    box = np.sqrt(n)
    u, v, degree = torus_bonds(x, box)
    diff = periodic(x[v]-x[u], box)
    order = np.lexsort((np.arctan2(diff[:, 1], diff[:, 0]), u))
    packed = np.empty(7*n, dtype=np.int32)
    offsets = np.arange(n, dtype=np.int32) + np.cumsum(np.r_[0, degree[:-1]])
    packed[offsets] = degree
    cursor = np.zeros(n, dtype=np.int32)
    for owner, neighbour in zip(u[order], v[order]):
        packed[offsets[owner] + 1 + cursor[owner]] = neighbour
        cursor[owner] += 1
    if not np.array_equal(cursor, degree):
        raise ValueError('Incomplete initial neighbour rings')
    return packed, canonical_edges(u, v, n)


def run_kernel(starts, spec, record, frames, mode, *, max_rows=600000):
    blocks, n, _ = starts.shape
    stride, pins = record['stride'], spec['pins']
    if (n-pins)*blocks*frames*stride >= 2**31:
        raise ValueError('Trial indices require a larger counter type')
    meshes, edges = zip(*(initial_mesh(state) for state in starts))
    initial = np.ascontiguousarray(meshes, dtype=np.int32)
    saved = np.empty((blocks, frames, n, 2), dtype=np.float64)
    stats = np.empty((blocks, 10), dtype=np.float64)
    events = np.empty((max_rows, 10), dtype=np.int32)
    error = create_string_buffer(256)
    native = CDLL(str(ROOT/'.cache/branch.so')).branch
    f64 = ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    i32 = ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    native.argtypes = [c_int, c_int, c_double, c_double, c_double, c_double, c_uint64,
                       c_int, c_int, c_int, c_int, f64, i32, f64, i32, c_int, f64, c_char_p]
    native.restype = c_int
    rows = native(n, pins, np.sqrt(n), record['gamma'], spec['width'], spec['cutoff'],
                  record['seed'], blocks, frames, stride, MODES.index(mode), starts,
                  initial, saved, events, max_rows, stats, error)
    if rows < 0:
        raise RuntimeError(error.value.decode())
    return saved, events[:rows].copy(), stats, edges


def graph_audit(initial, saved, log, stats, spec, record, mode, reference, dense):
    """Reconstruct accepted graphs by ID, compare independently with Qhull."""
    blocks, frames, n = saved.shape[:3]
    attempts = (n-spec['pins'])*record['stride']
    checks = 0
    movement = 0
    seen = 0
    for block in range(blocks):
        graph = set(initial[block].tolist())
        charge, isolated = stats[block, :2].astype(int)
        for f in range(frames):
            index = block*frames+f
            while seen < len(log) and log[seen, 0] <= (index+1)*attempts:
                first = log[seen]
                number = int(first[3])
                group = log[seen:seen+number]
                if number < 1 or len(group) != number or not np.all(group[:, :6] == first[:6]):
                    raise ValueError('Broken atomic flip record')
                seen += number
                if first[2]:
                    if mode == 'open':
                        raise ArithmeticError('Rejected an open proposal')
                    continue
                charge += int(first[4])
                isolated += int(first[5])
                if mode == 'charge' and charge != stats[block, 0]:
                    raise ArithmeticError('Coordination charge changed')
                if mode == 'isolated' and isolated != stats[block, 1]:
                    raise ArithmeticError('Isolated count changed')
                if mode == 'frozen':
                    raise ArithmeticError('Frozen graph changed')
                for a, b, c, d in group[:, 6:].tolist():
                    graph.remove(n*min(a,b)+max(a,b))
                    graph.add(n*min(c,d)+max(c,d))
                    movement += 1
            if mode == 'open':
                expected = reference[index]
            elif dense or f == frames-1 or f % 72 == 0:
                u, v, degree = torus_bonds(saved[block, f], np.sqrt(n))
                expected = canonical_edges(u, v, n)
                labels, _ = defect_labels(u, v, degree)
                assert charge == np.abs(6-degree).sum() and isolated == (labels == 2).sum()//2
            else:
                continue
            if len(graph) != len(expected) or graph != set(expected.tolist()):
                raise ArithmeticError(('Triangulation', block, f))
            checks += 1
        np.testing.assert_array_equal([charge, isolated], stats[block, 8:])
    if seen != len(log):
        raise ValueError('Trailing event rows')
    return checks, movement


def region_msds(starts, ends, pins):
    box = np.sqrt(starts.shape[1])
    tree = cKDTree(starts[0, :pins] % box, boxsize=box)
    r = tree.query(starts[:, pins:] % box)[0]
    z = np.sum((ends[:, pins:] - starts[:, pins:])**2, axis=2)/SCALE
    return {name: z[mask].mean() for name, mask in [('near', r < 8*DIAM), ('far', r > 24*DIAM)]}


def execute(folder, mode, blocks=None, frames=None, dense=False):
    spec = json.loads((folder.parent/'spec.json').read_text())
    record = json.loads((folder/'complete.json').read_text())
    positions = np.load(folder/'positions.npy', mmap_mode='r')
    if sha256(memoryview(positions).cast('B')).hexdigest() != record['frame_data_sha256']:
        raise ValueError('Trajectory digest mismatch')
    if frames is None:
        frames = (64 if record['gamma'] == 70 else 16)*36//record['stride']
    if blocks is None:
        blocks = len(positions)//frames
    if blocks < 1 or frames < 1 or blocks*frames > len(positions):
        raise ValueError('Invalid trace slice')
    starts = np.concatenate([np.load(folder/'equilibrated.npy')[None],
                             positions[frames-1:(blocks-1)*frames:frames]])
    assert len(starts) == blocks
    reference = positions[:blocks*frames].reshape(blocks, frames, *positions.shape[1:])
    label = f'{mode}-{blocks}x{frames}'
    out = folder/'branches'/label
    out.mkdir(exist_ok=True, parents=True)
    versions = {source: sha256((ROOT/'src'/source).read_bytes()).hexdigest()
                for source in ['mc.cpp', 'mesh.hpp', 'branch.cpp', 'branch.py']}
    done = out/'complete.json'
    if done.exists():
        cached = json.loads(done.read_text())
        if (cached['versions'] != versions or cached['source'] != record['frame_data_sha256']
                or (dense and not cached['dense'])):
            raise ValueError('Separate directory required for this new audit')
        return cached['row']
    started = time.monotonic()
    saved, log, stats, initial = run_kernel(starts, spec, record, frames, mode)
    if mode == 'open':
        np.testing.assert_array_equal(saved, reference)
    pins = spec['pins']
    assert np.all(saved[:, :, :pins] == starts[0, :pins])
    computed = [potential(y, record['gamma'])-potential(x, record['gamma'])
                for x, y in zip(starts, saved[:, -1])]
    residual = float(np.max(np.abs(np.asarray(computed)-stats[:, 6])))
    if residual > 1e-6:
        raise ArithmeticError(('Energy mismatch', residual))
    graph = load_history(folder)[0] if mode == 'open' else None
    checks, movement = graph_audit(initial, saved, log, stats, spec, record, mode, graph, dense)
    msd = region_msds(starts, saved[:, -1], pins)
    control = region_msds(starts, reference[:, -1], pins)
    attempts = (positions.shape[1]-pins)*frames*blocks*record['stride']
    delta = msd['near']-msd['far']
    unfiltered = control['near']-control['far']
    row = dict(start=spec['start'], seed=spec['seed'], stage=int(folder.name[1:]),
               gamma=record['gamma'], mode=mode, blocks=blocks, frames=frames,
               tau=frames*record['stride']/36, near=float(msd['near']), far=float(msd['far']),
               excess=float(delta), open_near=float(control['near']), open_far=float(control['far']),
               open_excess=float(unfiltered), removed=float(unfiltered-delta),
               attempts=attempts, accepted=int(stats[:, 5].sum()),
               graph_proposals=int(stats[:, 2].sum()), vetoes=int(stats[:, 4].sum()),
               accepted_swaps=movement, graph_checks=checks, energy_error=residual)
    save_array(out/'events.npy', log)
    save_array(out/'stats.npy', stats)
    if mode != 'open':
        save_array(out/'positions.npy', saved)
    meta = dict(row=row, versions=versions, source=record['frame_data_sha256'],
                dense=dense, elapsed=time.monotonic()-started, end_utc=stamp(),
                position_sha256=sha256(memoryview(saved).cast('B')).hexdigest(),
                event_sha256=sha256(log.tobytes()).hexdigest())
    write_json(done, meta)
    print(stamp(), folder, row, 'wall %.1fs' % meta['elapsed'], flush=True)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', type=Path, nargs='+')
    parser.add_argument('--modes', choices=MODES, nargs='+', default=MODES)
    parser.add_argument('--frames', type=int)
    parser.add_argument('--blocks', type=int)
    parser.add_argument('--dense', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    results = []
    for folder in args.folders:
        for mode in args.modes:
            results.append(execute(folder, mode, args.blocks, args.frames, args.dense))
    write_csv(args.out, results)
