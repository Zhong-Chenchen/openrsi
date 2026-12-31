"""Recover the face-integrated dual identity directly from edge directions."""
from pathlib import Path
import json

import numpy as np

from union_modes import check_contacts, wrap, witness


def check(label, x, edge):
    L = np.sqrt(len(x))
    neighbors = [[] for _ in x]
    for i, j in edge:
        neighbors[i].append(j)
        neighbors[j].append(i)
    nb = np.array(neighbors)
    vectors = wrap(x[nb]-x[:, None, :], L)
    theta = np.arctan2(vectors[:, :, 1], vectors[:, :, 0])
    order = np.argsort(theta, axis=1)
    around = np.take_along_axis(nb, order, axis=1)
    angle = np.take_along_axis(theta, order, axis=1)
    sectors = (np.roll(angle, -1, axis=1)-angle) % (2*np.pi)
    z = 51*(sectors/np.pi - 2/3)
    assert abs(z.sum(axis=1)).max() < 1e-12
    # Each corner is the region to the left of its outgoing edge.
    next_slot = {(i, int(j)): a for i, neighbors in enumerate(around)
                 for a, j in enumerate(neighbors)}
    sizes = np.zeros_like(around)
    areas, rings, centers = [], [], []
    face_index = np.full_like(around, -1)
    for i in range(len(x)):
        for a in range(3):
            if sizes[i, a]:
                continue
            v, slot = i, a
            ring = []
            while True:
                ring.append((v, slot))
                u = around[v, slot]
                slot = (next_slot[u, v]-1) % 3
                v = u
                if (v, slot) == (i, a):
                    break
                assert len(ring) <= len(x)
            vs, slots = np.array(ring).T
            assert len(set(vs)) == len(vs) and len(vs) >= 3
            sizes[vs, slots] = len(vs)
            face_index[vs, slots] = len(rings)
            assert abs(z[vs, slots].sum()-17*(len(vs)-6)) < 1e-10
            steps = wrap(x[np.roll(vs, -1)]-x[vs], L)
            assert np.linalg.norm(steps.sum(axis=0)) < 1e-10
            poly = np.cumsum(steps, axis=0)
            cross = poly[:, 0]*np.roll(poly[:, 1], -1)-poly[:, 1]*np.roll(poly[:, 0], -1)
            areas.append(cross.sum()/2)
            centers.append((x[vs[0]] + poly.mean(axis=0)) % L)
            rings.append((vs, slots))
    assert len(rings)*2 == len(x) and min(areas) > 0 and abs(sum(areas)-len(x)) < 1e-7
    assert sizes.min() >= 3
    p = np.mean([len(vs) != 6 for vs, _ in rings])
    sigma = np.sign(sizes-6)
    d = sigma.sum(axis=1)
    h = (41*np.maximum(5-sizes, 0)+29*np.maximum(sizes-7, 0))/sizes
    slack = d*(d-1) + h.sum(axis=1)
    error = z-3*sigma+d[:, None]
    lhs = np.mean(z*z) - 8.5*p
    rhs = slack.mean() + np.mean(error**2)
    assert abs(lhs-rhs) < 1e-10
    for vs, slots in rings:
        if len(vs) != 6 and np.all(slack[vs] == 0):
            assert abs(sum(error[vs, slots])) > 1-1e-10
    b = np.sqrt(np.mean(z*z))*180/51
    small_z = 51*(np.minimum(sectors, 2*np.pi-sectors)/np.pi - 2/3)
    small_b = np.sqrt(np.mean(small_z*small_z))*180/51
    penalty = (z*z-small_z*small_z).sum(axis=1)
    reflex = sectors.max(axis=1) > np.pi
    reserve = (error**2).sum(axis=1) - penalty
    assert np.all(reserve[reflex] >= 340/3-1e-9)
    assert abs(np.mean(small_z**2)-8.5*p - slack.mean()-reserve.mean()/3) < 1e-10
    assert min((b/180)**2, (small_b/180)**2) + 1e-13 >= p*199/60690
    # Sixth-order mark using vertex means and shared-edge neighbors.
    a, other = edge.T
    left = face_index[a, [next_slot[u, v] for u, v in edge]]
    right = face_index[other, [next_slot[v, u] for u, v in edge]]
    assert np.all(left != right)
    centers = np.array(centers)
    delta = wrap(centers[left]-centers[right], L)
    marks = np.exp(6j*np.arctan2(delta[:, 1], delta[:, 0]))
    psi = np.zeros(len(rings), complex)
    for ids in (left, right):
        np.add.at(psi, ids, marks)
    psi /= [len(vs) for vs, _ in rings]
    i, j = np.triu_indices(len(psi), 1)
    distance = np.linalg.norm(wrap(centers[i]-centers[j], L), axis=1)
    tail = (distance >= L/4) & (distance < L/2)
    lengths = np.linalg.norm(wrap(x[a]-x[other], L), axis=1)
    return {"label": label, "p": float(p), "b_deg": float(b),
            "smaller_b_deg": float(small_b), "reflex_vertices": int(sum(reflex)),
            "a": float(lengths.std()/lengths.mean()), "c": float(np.mean(np.array(areas) < 1)),
            "min_area": float(min(areas)), "identity_error": float(abs(lhs-rhs)),
            "max_sector_deg": float(np.degrees(sectors.max())), "psi6": float(abs(psi.mean())),
            "pair_weighted_tail": float(np.mean(np.real(psi[i[tail]]*psi[j[tail]].conj()))),
            "tail_pairs": int(tail.sum())}


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    rows = json.loads((here / "geometry_output.json").read_text())
    for row in rows:
        name = row["name"]
        points, edges = witness(name)
        report = check(name, points, edges)
        assert abs(report["b_deg"]-row["b_deg"]) < 1e-9
        assert abs(report["p"]-row["p_non6"]) < 1e-12
        print(json.dumps(report))
    for name in ["repaired"] + [f"repaired_{i}" for i in range(101, 107)]:
        data = np.load(here / (name+".npz"), allow_pickle=False)
        check_contacts(data["points"], data["edges"])
        print(json.dumps(check(name, data["points"], data["edges"])))
