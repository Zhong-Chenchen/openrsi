"""Separate topology, force and random-link checks for the revision."""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from check import full_tile_bonds
from tile_bicrystal import defect_components

A = np.sqrt(2 / (np.sqrt(3) * 0.628))
SEED = 135517690


def wrap(delta, box):
    return (delta + box / 2) % box - box / 2


def independent_features(xy, box):
    # Use all nine images, dense assignment with dummy columns, and direct disks.
    edges = full_tile_bonds(xy, box)
    i, j = edges.T
    degree = np.bincount(i, minlength=len(xy))
    dr = wrap(xy[j] - xy[i], box)
    psi = np.zeros(len(xy), dtype=complex)
    np.add.at(psi, i, np.exp(6j * np.arctan2(dr[:, 1], dr[:, 0])))
    psi /= degree
    fives, sevens = np.flatnonzero(degree == 5), np.flatnonzero(degree == 7)
    distance = np.linalg.norm(dr, axis=1)
    allow = (degree[i] == 5) & (degree[j] == 7) & (distance <= 1.5*A)
    cost = np.full((len(fives), len(sevens) + len(fives)), 1e5)
    cost[:, len(sevens):] = 1e4
    cost[np.searchsorted(fives, i[allow]), np.searchsorted(sevens, j[allow])] = distance[allow]
    r, c = linear_sum_assignment(cost)
    good = c < len(sevens)
    x, y = xy[fives[r[good]]], xy[sevens[c[good]]]
    vec = wrap(y - x, box)
    centres = (x + vec / 2) % box
    normals = np.column_stack([-vec[:, 1], vec[:, 0]]) / np.linalg.norm(vec, axis=1)[:, None]
    valid = (degree == 6) & (np.abs(psi) >= .5)
    jumps = np.full(len(centres), np.nan)
    for k, (centre, normal) in enumerate(zip(centres, normals)):
        local = []
        for sign in (-1, 1):
            disp = wrap(xy - centre - sign*2*A*normal, box)
            chosen = psi[valid & (np.sum(disp**2, axis=1) <= (1.8*A)**2)]
            if len(chosen) >= 4 and abs(chosen.mean()) >= .6:
                local.append(chosen.mean())
        if len(local) == 2:
            jumps[k] = np.angle(local[1] / local[0]) / 6
    return degree, psi, edges, centres, normals, jumps


def linked(centres, directions, jumps, box, gap=5.6):
    # Form every unordered pair and traverse the resulting graph by hand.
    i, j = np.triu_indices(len(centres), 1)
    delta = wrap(centres[j] - centres[i], box)
    distance = np.linalg.norm(delta, axis=1)
    tangent_limit = distance * np.sin(np.deg2rad(35))
    good = ((distance <= gap*A) &
            ((directions[i]*directions[j]).sum(axis=1) >= .5) &
            (abs((directions[i]*delta).sum(axis=1)) <= tangent_limit) &
            (abs((directions[j]*delta).sum(axis=1)) <= tangent_limit))
    graph = [set() for _ in centres]
    for s, t in zip(i[good], j[good]):
        graph[s].add(t)
        graph[t].add(s)
    unseen = set(range(len(centres)))
    total = 0
    while unseen:
        pending = {unseen.pop()}
        group = []
        while pending:
            s = pending.pop()
            group.append(s)
            pending.update(graph[s] & unseen)
            unseen.difference_update(pending)
        if len(group) >= 3:
            marks = jumps[group]
            finite = marks[np.isfinite(marks)]
            if len(finite) >= 2 and abs(np.rad2deg(np.median(finite))) >= 3:
                total += len(group)
    return total


def check_relaxations():
    with Path("results/review_relax.csv").open() as f:
        records = [r for r in csv.DictReader(f) if r["state"] == "relaxed"]
    assert len(records) == 5
    with np.load("results/review_relax.npz") as data:
        for k, row in enumerate(records):
            xy, box = data[f"xy{k}"], data[f"box{k}"]
            assert abs(len(xy) / np.prod(box) - .628) < 1e-12
            d = wrap(xy[:, None] - xy[None, :], box)
            r2 = np.sum(d*d, axis=2)
            mask = (r2 < 16) & ~np.eye(len(xy), dtype=bool)
            energy = np.sum(np.exp(-r2[mask]) - np.exp(-16.)) / 2
            force = np.sum((2*mask*np.exp(-r2))[:, :, None] * d, axis=1)
            assert abs(energy - float(row["energy"])) < 1e-10
            maximum = np.max(abs(force))
            assert maximum < 3e-7 and abs(maximum - float(row["max_abs_gradient"])) < 1e-12
            degree, psi, edges, centres, normals, jumps = independent_features(xy, box)
            assert defect_components(edges, degree) == [2]*8
            assert len(centres) == 8
            distance = np.min([abs(xy[:, 0] - x) for x in (0, box[0]/2, box[0])], axis=0)
            far = np.max(distance[degree != 6]) / A
            assert far < 1.05 and abs(far - float(row["max_distance_a"])) < 1e-10
            bulk = distance > 3*A
            phases = [psi[bulk & half].mean() for half in (xy[:, 0] < box[0]/2,
                                                             xy[:, 0] >= box[0]/2)]
            angle = np.rad2deg(np.angle(phases[1]/phases[0]))/6
            assert abs(angle - float(row["angle_deg"])) < 1e-10
            assert min(map(abs, phases)) > .995
            assert linked(centres, normals, jumps, box) == 8
            assert linked(centres, normals, jumps, box, 2.15) == 0
            print(f"offset={row['offset']} E={energy:.9f} max_force_component={maximum:.4e} "
                  f"angle={angle:.6f} max_distance/a={far:.7f} linked_pairs=8/8")


def check_randomizations():
    with Path("results/review_null_draws.csv").open() as f:
        reader = csv.DictReader(f)
        rows = {(int(r["map"]), r["stage"], int(r["frame"]), int(r["draw"])): r for r in reader}
    assert len(rows) == 16000 and reader.line_num == 16001
    columns = ("fixed_centres", "uniform_centres", "fixed_shuffle_all", "uniform_shuffle_all")
    delta = np.zeros((501, 4))
    checked = 0
    for pinmap in (135510, 135511):
        for idx, stage in enumerate(("near", "high")):
            with np.load(f"data/matched-rp-{pinmap}/{stage}.npz") as data:
                frames, box = data["positions"], data["box"]
            counts = np.zeros((501, 4))
            defects = 0
            for frame, xy in enumerate(frames):
                degree, _, _, centres, normals, jumps = independent_features(xy, box)
                nd = np.count_nonzero(degree != 6)
                count = linked(centres, normals, jumps, box)
                defects += nd
                counts[-1] += count
                rng = np.random.default_rng([SEED, pinmap, idx, frame])
                all_rng = np.random.default_rng([SEED, pinmap, idx, frame, 1])
                valid = np.isfinite(jumps)
                for r in range(500):
                    rec = rows[pinmap, stage, frame, r]
                    assert (nd, count, len(centres), valid.sum()) == tuple(int(rec[x]) for x in
                            ("defects", "observed_pairs", "pairs", "finite_jumps"))
                    random_counts = [int(rec[x]) for x in columns]
                    counts[r] += random_counts
                    angles = 2*np.pi*rng.random(len(centres))
                    perm = jumps.copy()
                    perm[valid] = rng.permutation(jumps[valid])
                    uniform = rng.random(centres.shape)*box
                    all_marks = all_rng.permutation(jumps)
                    if r in (0, 1, 99, 249, 499):
                        new = np.stack((np.cos(angles), np.sin(angles)), axis=1)
                        verify = [linked(loc, new, mark, box) for mark in (perm, all_marks)
                                  for loc in (centres, uniform)]
                        assert verify == random_counts, (pinmap, stage, frame, r, verify, random_counts)
                        checked += 4
            scores = 2 * counts / defects
            print(pinmap, stage, "observed", f"{scores[-1, 0]:.7f}", "nulls",
                  *(f"{x:.7f}" for x in scores[:-1].mean(axis=0)))
            delta += (idx - .5) * scores
    tails = (delta[:-1] >= delta[-1]).sum(axis=0)
    assert np.array_equal(tails, [37, 10, 79, 14])
    print("Pooled high-near at least as large as observed in 500 randomizations:", *tails)
    print("Observed frames checked=32, independently recomputed randomized graphs=", checked)
    print("All 16000 rows aggregated. PASS")


def check_sizes():
    with Path("results/review_size_draws.csv").open() as f:
        reader = csv.DictReader(f)
        records = {(r["run"], int(r["frame"]), int(r["draw"])): r for r in reader}
    assert len(records) == 32000 and reader.line_num == 32001
    with Path("results/final-56.csv").open() as f:
        original = {(r["run"], int(r["frame"])): r for r in csv.DictReader(f)
                    if r["stage"] == "near"}
    by_size = {}
    for run in sorted({key[0] for key in records}):
        counts = np.zeros((500, 2))
        n_pairs = nd = 0
        size = int(records[run, 0, 0]["n"])
        for frame in range(8):
            obs = original[run, frame]
            nd += int(obs["defects"])
            n_pairs += int(obs["gb_pairs"])
            for r in range(500):
                row = records[run, frame, r]
                assert (row["defects"], row["observed_pairs"]) == (obs["defects"], obs["gb_pairs"])
                counts[r] += int(row["fixed_centres"]), int(row["fixed_shuffle_all"])
        by_size.setdefault(size, []).append((2*n_pairs/nd, 2*counts/nd))
        if size == 4356:
            continue
        # Check the first and last frame in every outer-size run with a dense graph.
        with np.load(f"data/{run}/near.npz") as data:
            frames, box = data["positions"], data["box"]
        for frame in (0, 7):
            degree, _, _, centres, normals, jumps = independent_features(frames[frame], box)
            ref = records[run, frame, 0]
            assert np.count_nonzero(degree != 6) == int(ref["defects"])
            assert linked(centres, normals, jumps, box) == int(ref["observed_pairs"])
            seed = [SEED, int(run.split("-")[-1]), 0, frame, size]
            rng = np.random.default_rng(seed)
            angles = 2*np.pi*rng.random(len(centres))
            new = np.stack((np.cos(angles), np.sin(angles)), axis=1)
            valid = np.isfinite(jumps)
            perm = jumps.copy()
            perm[valid] = rng.permutation(jumps[valid])
            all_marks = np.random.default_rng(seed + [1]).permutation(jumps)
            assert linked(centres, new, perm, box) == int(ref["fixed_centres"])
            assert linked(centres, new, all_marks, box) == int(ref["fixed_shuffle_all"])
    assert [len(by_size[s]) for s in (1024, 4356, 9216)] == [3, 2, 3]
    means = {}
    for size in sorted(by_size):
        obs, nulls = zip(*by_size[size])
        means[size] = np.mean(obs), np.mean(nulls, axis=0)
        print(size, "observed", f"{np.mean(obs):.7f}", "fixed-centre null means",
              *(f"{v:.7f}" for v in np.mean(nulls, axis=(0, 1))))
    change = means[9216][0] - means[1024][0]
    tails = np.sum(means[9216][1] - means[1024][1] >= change, axis=0)
    assert np.array_equal(tails, [32, 77])
    print("Large-small at least as large as observed in 500 randomizations:", *tails)
    print("All 32000 size rows aggregated, 12 outer-size frames and 24 randomized graphs replayed. PASS")


if __name__ == "__main__":
    check_relaxations()
    check_randomizations()
    check_sizes()
