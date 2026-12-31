"""Periodic Voronoi coordination and a declared grain-boundary proxy."""
import argparse
import csv
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, min_weight_full_bipartite_matching
from scipy.spatial import Delaunay, cKDTree

from simulate import DENSITY

SPACING = np.sqrt(2 / (np.sqrt(3) * DENSITY))


def periodic(delta, box):
    return delta - box * np.rint(delta / box)


def bonds(xy, box, pad=None):
    """Delaunay neighbors of the central tile, with a circumdisk completeness check."""
    xy = xy % box
    n = len(xy)
    pad = 3 * SPACING if pad is None else pad
    points = [xy]
    owners = [np.arange(n)]
    for sx, sy in product((-1, 0, 1), repeat=2):
        if sx == 0 and sy == 0:
            continue
        shifted = xy + box * [sx, sy]
        valid = np.all((shifted > -pad) & (shifted < box + pad), axis=1)
        points.append(shifted[valid])
        owners.append(np.flatnonzero(valid))
    owner = np.concatenate(owners)
    points = np.concatenate(points)
    mesh = Delaunay(points)
    touch = mesh.simplices.min(axis=1) < n
    planes = mesh.equations[touch]
    center = -planes[:, :2] / (2 * mesh.paraboloid_scale * planes[:, 2, None])
    radius = center - points[mesh.simplices[touch, 0]]
    diameter = 2 * np.sqrt(np.max(np.einsum('ij,ij->i', radius, radius)))
    if diameter >= pad or np.min(mesh.convex_hull) < n:
        if pad >= max(box):
            raise ValueError('Delaunay circumdisk completeness check failed')
        return bonds(xy, box, min(max(box), 2 * pad))
    ptr, index = mesh.vertex_neighbor_vertices
    degree = np.diff(ptr[:n+1])
    u = np.repeat(np.arange(n), degree)
    v = owner[index[:ptr[n]]]
    if len(u) != 6*n or np.any(u == v):
        raise ValueError('periodic Delaunay consistency failed')
    # In a triangulated torus every undirected bond must occur in both directions.
    edge = np.sort(u.astype(np.int64)*n+v)
    reverse = np.sort(v.astype(np.int64)*n+u)
    if not np.array_equal(edge, reverse) or len(np.unique(edge)) != len(edge):
        raise ValueError('periodic Delaunay bonds are not unique and reciprocal')
    return u, v, degree


def orientational_order(xy, box, u, v, degree):
    d = periodic(xy[v]-xy[u], box)
    z = d[:, 0] + 1j*d[:, 1]
    z = (z / np.abs(z))**6
    return (np.bincount(u, weights=z.real, minlength=len(xy)) +
            1j*np.bincount(u, weights=z.imag, minlength=len(xy))) / degree


def defect_components(u, v, degree):
    defects = degree != 6
    ids = np.flatnonzero(defects)
    if not len(ids):
        return []
    mapping = np.cumsum(defects)-1
    keep = defects[u] & defects[v]
    graph = coo_matrix((np.ones(keep.sum()), (mapping[u[keep]], mapping[v[keep]])),
                       shape=(len(ids), len(ids))).tocsr()
    count, labels = connected_components(graph, directed=False)
    return [ids[labels == k] for k in range(count)]


def dislocations(xy, box, u, v, degree):
    """Maximum-cardinality, minimum-distance matching of adjacent 5-7 sites."""
    five = np.flatnonzero(degree == 5)
    seven = np.flatnonzero(degree == 7)
    if not len(five) or not len(seven):
        return np.empty((0, 2), dtype=int)
    fi = np.full(len(xy), -1, dtype=int)
    si = np.full(len(xy), -1, dtype=int)
    fi[five] = np.arange(len(five))
    si[seven] = np.arange(len(seven))
    mask = (degree[u] == 5) & (degree[v] == 7)
    a, b = fi[u[mask]], si[v[mask]]
    distance = np.linalg.norm(periodic(xy[u[mask]]-xy[v[mask]], box), axis=1)
    mask = distance <= 1.5*SPACING
    a, b, distance = a[mask], b[mask], distance[mask]
    # Each five has its own expensive dummy so the primary optimization
    # maximizes the number of matched 5-7 bonds before minimizing length.
    row = np.concatenate((a, np.arange(len(five))))
    col = np.concatenate((b, len(seven)+np.arange(len(five))))
    cost = np.concatenate((1 + distance/SPACING, np.full(len(five), 10.0*(len(five)+1))))
    matrix = coo_matrix((cost, (row, col)), shape=(len(five), len(seven)+len(five))).tocsr()
    rr, cc = min_weight_full_bipartite_matching(matrix)
    real = cc < len(seven)
    return np.column_stack((five[rr[real]], seven[cc[real]]))


def array_components(center, direction, box, max_gap=5.6, max_angle=60,
                     max_tangent_error=35):
    """Connected co-signed dislocations aligned along a common tangent."""
    if len(center) == 0:
        return []
    edges = cKDTree(center, boxsize=box).query_pairs(max_gap*SPACING, output_type='ndarray')
    if len(edges):
        d = periodic(center[edges[:,1]]-center[edges[:,0]],box)
        d /= np.linalg.norm(d,axis=1)[:,None]
        same_sign = np.sum(direction[edges[:,0]]*direction[edges[:,1]], axis=1)
        tangent0 = np.abs(np.sum(d*direction[edges[:,0]], axis=1))
        tangent1 = np.abs(np.sum(d*direction[edges[:,1]], axis=1))
        keep = ((same_sign >= np.cos(np.deg2rad(max_angle))) &
                (tangent0 <= np.sin(np.deg2rad(max_tangent_error))) &
                (tangent1 <= np.sin(np.deg2rad(max_tangent_error))))
        edges = edges[keep]
    graph = coo_matrix((np.ones(len(edges)*2),
                        (np.r_[edges[:,0],edges[:,1]], np.r_[edges[:,1],edges[:,0]])),
                       shape=(len(center),len(center))).tocsr()
    count, label = connected_components(graph, directed=False)
    return [np.flatnonzero(label == k) for k in range(count)]


def orientation_jumps(xy, box, degree, psi, center, direction):
    """Circular mean psi6 on both sides of each candidate dislocation."""
    ordered = np.flatnonzero((degree == 6) & (np.abs(psi) >= 0.5))
    result = np.full(len(center), np.nan)
    if not len(ordered) or not len(center):
        return result
    tree = cKDTree(xy[ordered] % box, boxsize=box)
    plus = (center + 2*SPACING*direction) % box
    minus = (center - 2*SPACING*direction) % box
    psites = tree.query_ball_point(plus, 1.8*SPACING)
    msites = tree.query_ball_point(minus, 1.8*SPACING)
    for i, (pa, ma) in enumerate(zip(psites, msites)):
        if min(len(pa), len(ma)) < 4:
            continue
        p = np.mean(psi[ordered[pa]])
        m = np.mean(psi[ordered[ma]])
        if min(abs(p),abs(m)) >= 0.6:
            result[i] = np.angle(p*np.conj(m))/6
    return result


def classify_arrays(center, direction, jump, box, minimum_pairs=3, threshold_deg=3.0,
                    max_gap=5.6):
    components = array_components(center, direction, box, max_gap=max_gap)
    candidates, boundary = [], []
    for component in components:
        if len(component) < minimum_pairs:
            continue
        candidates.extend(component)
        values = jump[component]
        values = values[np.isfinite(values)]
        if len(values) >= 2 and abs(np.median(values)) >= np.deg2rad(threshold_deg):
            boundary.extend(component)
    return np.asarray(candidates,dtype=int), np.asarray(boundary,dtype=int), components


def measure(xy, box, gap=5.6, threshold=3.0):
    u, v, degree = bonds(xy, box)
    psi = orientational_order(xy, box, u, v, degree)
    defect = degree != 6
    components = defect_components(u, v, degree)
    pairs = dislocations(xy, box, u, v, degree)
    if len(pairs):
        dipole = periodic(xy[pairs[:,1]]-xy[pairs[:,0]],box)
        center = (xy[pairs[:,0]]+dipole/2) % box
        direction = np.column_stack((-dipole[:,1],dipole[:,0]))
        direction /= np.linalg.norm(direction,axis=1)[:,None]
        jump = orientation_jumps(xy,box,degree,psi,center,direction)
    else:
        center = np.empty((0,2))
        direction = np.empty((0,2))
        jump = np.empty(0)
    candidates, boundary, array_groups = classify_arrays(center,direction,jump,box,
                                                           threshold_deg=threshold,max_gap=gap)
    defect_count = int(defect.sum())
    large = sum(len(c) for c in components if len(c) >= 6)
    first_shell_g = 4*np.pi/(np.sqrt(3)*SPACING)
    translational = abs(np.mean(np.exp(1j*first_shell_g*xy[:,1])))
    return dict(n=len(xy), defects=defect_count, defect_density=defect_count/len(xy),
                defect5=int((degree==5).sum()), defect7=int((degree==7).sum()),
                dislocation_pairs=len(pairs), largest_defect_cluster=max(map(len,components),default=0),
                cluster_ge6_defects=large, array_pairs=len(candidates), gb_pairs=len(boundary),
                array_fraction=2*len(candidates)/defect_count if defect_count else float('nan'),
                gb_fraction=2*len(boundary)/defect_count if defect_count else float('nan'),
                cluster_ge6_fraction=large/defect_count if defect_count else float('nan'),
                psi6=abs(np.mean(psi)), psiT=translational,
                largest_array=max(map(len,array_groups),default=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--gap', type=float, default=5.6)
    parser.add_argument('--threshold', type=float, default=3.0)
    args = parser.parse_args()
    rows=[]
    for run in args.runs:
        spec = json.loads((run/'spec.json').read_text())
        for stage in ('low','near','high','age'):
            f = run / f'{stage}.npz'
            if not f.exists():
                continue
            if stage in ('high','age'):
                record = run / f'{stage}-record.json'
                if not record.exists():
                    continue
                gamma = json.loads(record.read_text())['gamma_inverse']
            else:
                gamma = spec[stage]
            data = np.load(f)
            for index, xy in enumerate(data['positions']):
                row=dict(run=run.name,protocol=spec['protocol'],seed=spec['seed'],stage=stage,
                         frame=index,gamma_inverse=gamma,gap=args.gap,
                         threshold=args.threshold)
                row.update(measure(xy,data['box'],args.gap,args.threshold))
                rows.append(row)
                print(run.name,stage,index,row['defects'],row['gb_fraction'],flush=True)
    if not rows:
        raise ValueError('no completed snapshots found')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
