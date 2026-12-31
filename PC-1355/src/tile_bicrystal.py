"""Check whether the isolated-pair false negative persists under area tiling."""
import csv
from pathlib import Path

import numpy as np

from analyze import measure
from bicrystal import bicrystal
from check import full_tile_bonds


def defect_components(edges, degree):
    """Independent union-find on the full nine-tile graph."""
    parent = np.arange(len(degree))

    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    for i, j in edges:
        if degree[i] != 6 and degree[j] != 6:
            a, b = root(i), root(j)
            if a != b:
                parent[a] = b
    groups = {}
    for i in np.flatnonzero(degree != 6):
        k = root(i)
        groups[k] = groups.get(k, 0) + 1
    return sorted(groups.values())


def main():
    unit, box0, angle, removed = bicrystal(0.6)
    # Uniform similarity restores the target number density without altering
    # Delaunay adjacency, defect topology, or the grain misorientation.
    scale = np.sqrt((len(unit)/np.prod(box0))/0.628)
    unit *= scale
    box0 *= scale
    rows = []
    for copies in (1, 2, 3, 4):
        xy = np.concatenate([unit + [i*box0[0], j*box0[1]]
                             for i in range(copies) for j in range(copies)])
        box = copies*box0
        edges = full_tile_bonds(xy, box)
        degree = np.bincount(edges[:, 0], minlength=len(xy))
        sizes = defect_components(edges, degree)
        assert len(edges) == 6*len(xy)
        assert len(xy) == 592*copies**2
        assert sum(sizes) == 16*copies**2
        assert sizes == [2]*(8*copies**2)
        stripe_width = box0[0]/2
        phase = np.mod(xy[degree != 6, 0], stripe_width)
        max_boundary_distance = float(np.max(np.minimum(phase, stripe_width-phase)))
        assert max_boundary_distance < 1.5*np.sqrt(2/(np.sqrt(3)*0.628))
        proxy = measure(xy, box, gap=5.6, threshold=3.0)
        assert proxy["defects"] == sum(sizes)
        assert proxy["cluster_ge6_defects"] == 0
        row = dict(copies_per_direction=copies, n=len(xy), density=len(xy)/np.prod(box),
                   angle_deg=np.degrees(angle), total_defects=sum(sizes),
                   isolated_pair_components=len(sizes), largest_component=max(sizes),
                   max_boundary_distance_over_a=max_boundary_distance/np.sqrt(2/(np.sqrt(3)*0.628)),
                   cluster_ge6_fraction=0.0, proxy_fraction=proxy["gb_fraction"])
        rows.append(row)
        print(row, flush=True)
    with Path("results/tiled-bicrystal.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("Independent full-tiling and union-find checks passed")


if __name__ == "__main__":
    main()
