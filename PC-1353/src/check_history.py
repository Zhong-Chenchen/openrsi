"""Independent full-tile Voronoi, adjacency, local fit, and reversal audits."""
import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.spatial import Voronoi

from circuits import blocks_at
from events import changes, extract
from history import load_history
from joint import SCALE, local_motion
from mc import periodic


def voronoi_graph(x):
    n = len(x)
    box = np.sqrt(n)
    tiles = [[0, 0]] + [k for k in product((-1, 0, 1), repeat=2) if any(k)]
    points = (x[None, :, :] % box + np.asarray(tiles)[:, None, :]*box).reshape(-1, 2)
    mesh = Voronoi(points)
    pairs = mesh.ridge_points
    pairs = pairs[pairs.min(axis=1) < n] % n
    adj = [set() for _ in range(n)]
    for a, b in pairs.tolist():
        adj[a].add(b)
        adj[b].add(a)
    return adj


def check_labels(adj):
    """Breadth-first connected sets and explicit two-way opposite-sign matchings."""
    degrees = np.array(list(map(len, adj)))
    waiting = set(np.flatnonzero(degrees != 6))
    labels = np.zeros(len(adj), dtype=np.uint8)
    while waiting:
        component = {waiting.pop()}
        fringe = set(component)
        while fringe:
            new = adj[fringe.pop()] & waiting
            component.update(new)
            waiting.difference_update(new)
            fringe.update(new)
        core = sorted(component)
        five = [i for i in core if degrees[i] == 5]
        seven = [i for i in core if degrees[i] == 7]
        label = 3
        if len(core) == 1 and (five or seven):
            label = 1
        if len(core) == 2 and len(five) == len(seven) == 1:
            label = 2
        if len(core) == 4 and len(five) == len(seven) == 2:
            if any(x in adj[five[0]] and y in adj[five[1]] for x, y in (seven, seven[::-1])):
                label = 4
        labels[core] = label
    return degrees, labels


def fit_check(x, delta, edges, adj):
    summary = local_motion(x, delta, edges)
    err = 0.
    for i in range(0, len(x), 17):
        js = sorted(adj[i])
        x0 = periodic(x[js]-x[i], np.sqrt(len(x)))
        change = delta[js]-delta[i]
        grad = np.linalg.lstsq(x0, change, rcond=None)[0]
        residual = change - x0 @ grad
        average = delta[js].mean(axis=0)
        relative = delta[i]-average
        check = dict(D2min=np.mean(np.linalg.norm(residual, axis=1)**2)/SCALE,
                     cage2=relative@relative/SCALE, collective2=average@average/SCALE,
                     cross=2*(average@relative)/SCALE, dilation2=np.trace(grad)**2,
                     shear2=(grad[0, 0]-grad[1, 1])**2+(grad[0, 1]+grad[1, 0])**2)
        for key, value in check.items():
            err = max(err, abs(summary[key][i] - value))
    return err


def flip_check(edges, n):
    """Reference uses Python sets on both old and new triangulations."""
    total = 0
    for t, (count, touched, swaps) in enumerate(changes(edges, n), 1):
        before = set(edges[t-1].tolist())
        after = set(edges[t].tolist())
        gained = {divmod(e, n) for e in after-before}
        lost = {divmod(e, n) for e in before-after}
        changed = [i for e in gained | lost for i in e]
        assert count == len(gained) == len(lost)
        np.testing.assert_array_equal(np.bincount(changed, minlength=n), touched)
        retained = before & after
        ref = set()
        for a, b in lost:
            if changed.count(a) != 1 or changed.count(b) != 1:
                continue
            for i, j in gained:
                if changed.count(i) != 1 or changed.count(j) != 1:
                    continue
                if not all(min(u,v)*n+max(u,v) in retained for u in (a,b) for v in (i,j)):
                    continue
                def common(s, q):
                    return {k for k in range(n) if min(s,k)*n+max(s,k) in before and
                            min(q,k)*n+max(q,k) in before}
                if common(a,b) == {i,j} and common(i,j) == {a,b}:
                    ref.add((a,b,i,j))
        if set(swaps) != ref:
            raise AssertionError(('diagonal swap', t))
        total += len(ref)
    return total


def reversed_events(pos, history, frames):
    sliced = tuple(h[:frames] for h in history)
    counts, forward, touch = extract(pos[:frames], sliced, limit=9)
    _, backward, undo = extract(pos[:frames][::-1], tuple(h[::-1] for h in sliced), limit=9)
    np.testing.assert_array_equal(touch[1:], undo[:0:-1])
    inverse = dict(birth='death', death='birth', split='join', join='split', glide='glide')
    def record(e, reverse):
        name = inverse[e.name] if reverse else e.name
        arrival = frames-e.frame if reverse else e.frame
        cores = e.daughters[::-1] if reverse and name == 'glide' else e.daughters
        return (arrival, name, e.ids, cores, e.span, round(e.max_gap, 12), e.censored)
    if sorted(record(e, False) for e in forward) != sorted(record(e, True) for e in backward):
        raise AssertionError('Time reversal changed an event or lifetime')
    return dict(reversal_frames=frames, matched_events=len(forward),
                forward={name: counts[name] for name in inverse})


def rotation_check(x, edges, degrees, labels, components):
    basis = blocks_at(x, edges, degrees, labels, components)
    box = np.sqrt(len(x))
    transformed = (x[:, ::-1]*[-1, 1] + [.358*box, .649*box]) % box
    rotated = blocks_at(transformed, edges, degrees, labels, components)
    assert len(basis) == len(rotated)
    error = 0.
    for (ids, a), (other, b) in zip(basis, rotated):
        assert ids == other and (a is None) == (b is None)
        if a is not None:
            assert a[0] == b[0]
            error = max(error, abs(1j*a[1] - b[1]), abs(a[2]-b[2]))
    return error


def check(folder, frames):
    history = load_history(folder)
    edges, degrees, labels, _ = history
    pos = np.load(folder/'positions.npy', mmap_mode='r')
    n = pos.shape[1]
    result = reversed_events(pos, history, frames)
    result['matched_swaps'] = flip_check(edges[:80], n)
    result['voronoi_frames'] = [0, 67, 100, 576, 1151, 2090]
    err = 0.
    rotation_error = 0.
    for t in result['voronoi_frames']:
        adj = voronoi_graph(pos[t])
        ref = sorted(i*n+j for i, neighbors in enumerate(adj) for j in neighbors if i < j)
        np.testing.assert_array_equal(ref, edges[t])
        d, code = check_labels(adj)
        np.testing.assert_array_equal(d, degrees[t])
        np.testing.assert_array_equal(code, labels[t])
        err = max(err, fit_check(pos[t], pos[t+144]-pos[t], edges[t], adj))
        rotation_error = max(rotation_error, rotation_check(pos[t], edges[t], degrees[t],
                                                          labels[t], history[3][t]))
    assert rotation_error < 1e-10
    result['circuit_rotation_error'] = float(rotation_error)
    assert err < 1e-10
    result['fit_max_error'] = float(err)
    result['tested_sites_per_frame'] = len(range(0, n, 17))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', nargs='+', type=Path)
    parser.add_argument('--frames', type=int, default=384)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    all_results = {}
    for folder in args.folders:
        key = folder.parent.name + '/' + folder.name
        all_results[key] = check(folder, args.frames)
        print(key, all_results[key], flush=True)
    args.out.write_text(json.dumps(all_results, indent=2)+'\n')
