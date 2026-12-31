"""Rebuild the true union spectrum without running the upstream solver.

The only disk intersections permitted here are isolated pairs at bond ends.
Check all other types of contact before using the disjoint partition.
"""
from pathlib import Path
import csv
import hashlib
import json
import math

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import j1, roots_legendre

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / ".cache/issue14842/submission/witnesses.npz"
DIGEST = "fd47dd65f363ec9d6a722f68b37dbdc6390e2f96fcb8c1c7cea11b662842bc51"
RADIUS, HALF = 0.24, 0.04


def witness(key="N2000_s201_unreg_src_cell"):
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == DIGEST
    with np.load(ARCHIVE, allow_pickle=False) as data:
        edge_key = "_".join(key.split("_")[:2]) + "_edges"
        return data[key], data[edge_key]


def wrap(x, length):
    return x - length * np.rint(x / length)


def geometry(points, edges):
    size = math.sqrt(len(points))
    delta = wrap(points[edges[:, 1]] - points[edges[:, 0]], size)
    distance = np.linalg.norm(delta, axis=1)
    tangent = delta / distance[:, None]
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    mid = (points[edges[:, 0]] + delta/2) % size
    return mid, tangent, normal, distance


def check_contacts(points, edges):
    L = math.sqrt(len(points))
    mid, u, normal, length = geometry(points, edges)
    assert min(length) > RADIUS and max(length) < L/6
    vertices = cKDTree(points % L, boxsize=L)
    segments = cKDTree(mid, boxsize=L)
    pairs = sorted(vertices.query_pairs(2*RADIUS))
    bonds = {tuple(sorted(edge)) for edge in edges}
    assert len(bonds) == len(edges) and set(pairs) <= bonds
    assert len(set(i for pair in pairs for i in pair)) == 2*len(pairs)

    # Two rays have disjoint strips outside the common disk if their
    # angle exceeds 2 asin(HALF/RADIUS). The finite rectangles are subsets.
    directions = [[] for _ in points]
    for (i, j), unit in zip(edges, u):
        directions[i].append(math.atan2(unit[1], unit[0]))
        directions[j].append(math.atan2(-unit[1], -unit[0]))
    angles = np.sort(directions, axis=1)
    assert angles.shape == (len(points), 3)
    minimum = np.diff(np.column_stack((angles, angles[:, 0]+2*math.pi)), axis=1).min()
    assert minimum > 2*math.asin(HALF/RADIUS)

    # If a disk hits a nonincident rectangle then the vertex lies within
    # half a bond length plus RADIUS+HALF of its midpoint. Test this superset.
    candidates = segments.sparse_distance_matrix(
        vertices, max(length)/2 + RADIUS + HALF + 1e-8, output_type="ndarray")
    e, v = candidates["i"], candidates["j"]
    keep = (edges[e, 0] != v) & (edges[e, 1] != v)
    e, v = e[keep], v[keep]
    d = wrap(points[v]-mid[e], L)
    axial = np.maximum(0, np.abs(np.sum(d*u[e], axis=1)) - length[e]/2)
    transverse = np.sum(d*normal[e], axis=1)
    assert np.all(np.hypot(axial, transverse) > RADIUS+HALF+1e-10)

    # Separating axes of both rectangles test crossings as well as endpoints.
    extent = np.column_stack((length/2, np.full(len(edges), HALF)))
    axes = np.stack((u, normal), axis=1)
    i, j = segments.query_pairs(2*np.hypot(max(length)/2, HALF)+1e-8,
                                output_type="ndarray").T
    separate = np.all(edges[i, :, None] != edges[j, None, :], axis=(1, 2))
    i, j = i[separate], j[separate]
    axes4 = np.concatenate([axes[i], axes[j]], axis=1)
    displacement = wrap(mid[j]-mid[i], L)
    gaps = np.abs(np.einsum("nda,na->nd", axes4, displacement))
    for ids in (i, j):
        projections = np.abs(np.einsum("nda,nka->ndk", axes4, axes[ids]))
        gaps -= np.einsum("ndk,nk->nd", projections, extent[ids])
    assert np.all(gaps.max(axis=1) > 1e-10)
    return {"disk_pairs": pairs, "nonincident_vertex_candidates": len(e),
            "nonincident_rectangle_candidates": len(i),
            "min_angle_deg": math.degrees(minimum), "min_bond": float(min(length))}


def target_modes(n):
    # K^2 = pi^3 / 2 and L^2 = n. The squared integer radius is pi*n/8.
    bound = math.pi*n/8
    limit = math.floor(math.sqrt(bound))
    modes = [(i, j) for i in range(limit+1) for j in range(-limit, limit+1)
             if (i > 0 or j > 0) and i*i + j*j < bound]
    return np.asarray(modes)


def integral(kx, ky, half_length, start, stop, order):
    """Indicator of a variable symmetric x interval on +/-[start,stop]."""
    nodes, weights = roots_legendre(order)
    value = np.zeros_like(kx)
    for node, weight in zip(nodes, weights):
        y = start + (stop-start)*(node+1)/2
        width = half_length - np.sqrt(RADIUS**2 - y*y)
        value += (2*(stop-start)*weight * np.cos(ky*y) * width
                  * np.sinc(kx*width/np.pi))
    return value


def spectrum(points, edges, modes, order):
    """Calculate signed sum and disjoint union via full lenses and exposed walls."""
    L = np.sqrt(len(points))
    mid, u, normal, length = geometry(points, edges)
    overlapping = length < 2*RADIUS
    half = length[overlapping]/2
    lens_height = np.sqrt(RADIUS**2 - half**2)
    signed, union = [], []
    for first in range(0, len(modes), 80):
        k = modes[first:first+80] * (2*np.pi/L)
        magnitude = np.linalg.norm(k, axis=1)
        disk = 2*np.pi*RADIUS*j1(magnitude*RADIUS)/magnitude
        ball_sum = disk * np.exp(-1j*(k @ points.T)).sum(axis=1)
        phase = np.exp(-1j*(k @ mid.T))
        kx, ky = k @ u.T, k @ normal.T
        wall = integral(kx, ky, length/2, 0., HALF, order)
        signed.append(ball_sum + (phase * wall).sum(axis=1))
        if len(half):
            px, py = kx[:, overlapping], ky[:, overlapping]
            # integral uses half_length - sqrt(...), negative inside the lens.
            minus_lens = integral(px, py, half, 0., lens_height, order)
            exposed = integral(px, py, half, np.minimum(HALF, lens_height), HALF, order)
            wall[:, overlapping] = minus_lens + exposed
        union.append(ball_sum + (phase * wall).sum(axis=1))
    return np.concatenate(signed), np.concatenate(union)


def main():
    points, edges = witness()
    contacts = check_contacts(points, edges)
    assert len(contacts["disk_pairs"]) == 6
    n = len(points)
    modes = target_modes(n)
    low = spectrum(points, edges, modes, 8)
    high = spectrum(points, edges, modes, 12)
    errors = [float(max(abs(x-y))) for x, y in zip(low, high)]
    assert max(errors) < 1e-11
    out = {"sample": "N2000_s201_unreg_src_cell", "contacts": contacts,
           "independent_modes": len(modes), "amplitude_discrepancy_Q8_Q12": errors}
    first = np.flatnonzero(np.all(modes == [1, 0], axis=1)).item()
    for label, amplitudes in zip(("additive", "union"), high):
        power = abs(amplitudes)**2/n
        out[label] = {"max_chi": float(max(power)), "argmax": modes[power.argmax()].tolist(),
                      "chi_1_0": float(power[first]), "min_chi": float(min(power)),
                      "median_chi": float(np.median(power)), "count_gt_1e-12": int(sum(power > 1e-12))}
    for line in (HERE / "lens_output.jsonl").read_text().splitlines():
        check = json.loads(line)
        if "n" in check:
            at = np.flatnonzero(np.all(modes == check["n"], axis=1)).item()
            assert abs(abs(high[1][at])**2/n - check["corrected_chi"]) < 1e-15
    with (HERE / "union_modes.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["nx", "ny", "signed_real", "signed_imag", "union_real", "union_imag"])
        for (x, y), raw, actual in zip(modes, *high):
            writer.writerow([x, y, raw.real, raw.imag, actual.real, actual.imag])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
