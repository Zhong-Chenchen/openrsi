"""Window-resolved motion, local deformation, and additive near/far decompositions."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from assess import write_csv
from history import directed, load_history
from mc import DIAM, periodic


SCALE = (DIAM/2)**2


def windows(folder, lag):
    spec = json.loads((folder.parent/'spec.json').read_text())
    stage = int(folder.name[1:])
    record = json.loads((folder/'complete.json').read_text())
    assert spec['gamma'][stage] == record['gamma']
    pos = np.load(folder/'positions.npy', mmap_mode='r')
    pins = spec['pins']
    box = np.sqrt(pos.shape[1])
    if 36 % spec['stride']:
        raise ValueError('Samples must divide a Brownian time')
    one = 36 // spec['stride']
    t = np.arange(one-1, len(pos)-lag*one, one)
    f = t + lag*one
    tree = cKDTree(pos[0, :pins] % box, boxsize=box)
    r = tree.query(pos[t] % box)[0]
    groups = dict(near=r < 8*DIAM, far=r > 24*DIAM)
    for mask in groups.values():
        mask[:, :pins] = False
        if not mask.any():
            raise ValueError('Empty distance band')
    meta = dict(start=spec['start'], seed=spec['seed'], stage=stage,
                gamma=record['gamma'], tau=lag)
    return pos, t, f, groups, meta


def local_motion(x, delta, edges):
    """Initial-neighbour cage and best affine fit to relative displacements."""
    n = len(x)
    u, v = directed(edges, n)
    degree = np.bincount(u, minlength=n)

    def average(a):
        return np.bincount(u, a, minlength=n)/degree

    bond = periodic(x[v] - x[u], np.sqrt(n))
    rel = delta[v] - delta[u]
    cage = np.column_stack([average(rel[:, i]) for i in range(2)])
    collective = delta + cage
    # Gradient G minimizes sum_j |rel_ij - G_i bond_ij|^2.
    a = average(bond[:, 0]**2)
    b = average(bond[:, 0]*bond[:, 1])
    c = average(bond[:, 1]**2)
    det = a*c - b*b
    if np.min(det) < 1e-10:
        raise ValueError('Singular local neighbour cloud')
    cross_x = np.column_stack([average(bond[:, 0]*rel[:, i]) for i in range(2)])
    cross_y = np.column_stack([average(bond[:, 1]*rel[:, i]) for i in range(2)])
    gx = (c[:, None]*cross_x - b[:, None]*cross_y)/det[:, None]
    gy = (a[:, None]*cross_y - b[:, None]*cross_x)/det[:, None]
    residual = rel - gx[u]*bond[:, :1] - gy[u]*bond[:, 1:]
    return dict(cage2=(cage**2).sum(axis=1)/SCALE,
                collective2=(collective**2).sum(axis=1)/SCALE,
                cross=-2*(cage*collective).sum(axis=1)/SCALE,
                D2min=average((residual**2).sum(axis=1))/SCALE,
                shear2=(gx[:, 0]-gy[:, 1])**2 + (gy[:, 0]+gx[:, 1])**2,
                dilation2=(gx[:, 0]+gy[:, 1])**2)


def hits(marked, t, f, *, include_start=True):
    """Any marked sample in [t,f], or any transition arriving in (t,f]."""
    acc = np.zeros((len(marked)+1, marked.shape[1]), dtype=np.int32)
    np.cumsum(marked, axis=0, dtype=np.int32, out=acc[1:])
    return acc[f+1] > acc[t+int(not include_start)]


def partition(records, meta, partition_name, masks, groups, z, quantities):
    """Mutually exclusive masks, always normalized by the entire regional cohort."""
    if not np.all(sum(mask.astype(np.int8) for mask in masks.values()) == 1):
        raise ValueError('Overlapping or missing category')
    reference = z[groups['far']].mean()
    totals = {region: int(group.sum()) for region, group in groups.items()}
    for label, subset in masks.items():
        row = dict(meta, partition=partition_name, subset=label)
        for region, group in groups.items():
            selected = group & subset
            count = int(selected.sum())
            total = totals[region]
            row['n_'+region] = count
            row['total_'+region] = total
            row['p_'+region] = count/total
            row['msd_'+region] = z[selected].sum()/total
            row['centered_'+region] = (z[selected]-reference).sum()/total
            for name, array in quantities.items():
                row[name+'_'+region] = array[selected].sum()/total
        for name in ['p', 'msd', 'centered', *quantities]:
            row[name+'_diff'] = row[name+'_near'] - row[name+'_far']
        records.append(row)
    for label in ['msd', 'centered']:
        expected = z[groups['near']].mean() - reference
        observed = sum(row[label+'_diff'] for row in records[-len(masks):])
        np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-11)


def decompose(folder, lag):
    pos, t, f, groups, meta = windows(folder, lag)
    edges, degrees, labels, _ = load_history(folder)
    delta = pos[f] - pos[t]
    z = np.sum(delta**2, axis=2)/SCALE
    samples = [local_motion(pos[i], jump, edges[i]) for i, jump in zip(t, delta)]
    quantities = {key: np.stack([row[key] for row in samples]) for key in samples[0]}
    np.testing.assert_allclose(z, quantities['cage2'] + quantities['collective2']
                               + quantities['cross'], atol=1e-12, rtol=1e-12)
    records = []
    partition(records, meta, 'total', {'all': np.ones_like(z, bool)}, groups, z, quantities)
    for step in (1, int(t[1]-t[0])):
        lo = (t % step)[0]
        a, b = t//step, f//step
        seen = hits(degrees[lo::step] != 6, a, b)
        isolated = hits(labels[lo::step] == 2, a, b)
        matched = hits(labels[lo::step] == 4, a, b)
        parts = dict(isolated=isolated, four=matched & ~isolated,
                     other=seen & ~matched & ~isolated, regular=~seen)
        partition(records, meta, 'occupancy_step_'+str(step), parts, groups, z, quantities)
    # A loss or gain of a neighbour between endpoints can survive even when
    # the final local coordination has returned to the original value.
    changed = np.zeros_like(z, bool)
    for k, (start, end) in enumerate(zip(t, f)):
        flips = np.setxor1d(edges[start], edges[end], assume_unique=True)
        i, j = np.divmod(flips, z.shape[1])
        changed[k, i] = True
        changed[k, j] = True
    partition(records, meta, 'net_exchange', dict(changed=changed, same=~changed),
              groups, z, quantities)
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    records = []
    for folder in args.folders:
        gamma = json.loads((folder/'complete.json').read_text())['gamma']
        lag = 64 if gamma == 70 else 16
        rows = decompose(folder, lag)
        records.extend(rows)
        print(folder, lag, 'near - far', round(rows[0]['msd_diff'], 6),
              'by exposure', [round(row['centered_diff'], 6) for row in rows[1:5]],
              'by net exchange', [round(row['centered_diff'], 6) for row in rows[-2:]], flush=True)
    write_csv(args.out, records)
