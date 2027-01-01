"""Recompute the two Matbench pairs and their same-species nearest sites."""

import argparse
import csv
from collections import Counter
from itertools import product

import numpy as np
from graphs import Graphs
from scipy.spatial.distance import cdist
from structures import CACHE, mp_records

ROWS = (54101, 67036, 120535, 117233)
EXPECTED_COUNTS = {20000: (11, 17, 22, 9), 55000: (7, 17, 22, 9)}
STOICHIOMETRY = {
    54101: Counter(H=4, Na=2, Ni=1, O=10, Se=2),
    67036: Counter(H=4, Na=2, Ni=1, O=10, Se=2),
    120535: Counter(Ca=3, Fe=3, La=3, O=18, V=3),
    117233: Counter(Ca=1, Fe=1, La=1, O=6, V=1),
}


def direct_descriptor(structure, vectors):
    """Explicit lattice-image enumeration, independent of the graph neighbor tree."""
    sites = structure["sites"]
    elements = [s["species"][0]["element"] for s in sites]
    assert all(len(s["species"]) == 1 and s["species"][0]["occu"] == 1 for s in sites)
    lattice = np.asarray(structure["lattice"]["matrix"])
    fractions = np.asarray([s["abc"] for s in sites]) % 1
    # Two reduced fractional coordinates can differ by less than one per axis.
    # Padding by one more image also covers nearly integral cutoff ratios.
    limits = 1 + np.ceil(4 * np.linalg.norm(np.linalg.inv(lattice), axis=0)).astype(int)
    grid = np.array(list(product(*(range(-k, k + 1) for k in limits))))
    vectors_by_site = np.array([vectors[s] for s in elements])
    result = []
    for point in fractions:
        displacement = (fractions[None, :, :] - point + grid[:, None, :]) @ lattice
        radius = np.linalg.norm(displacement, axis=2)
        taper = np.clip(2 * (4 - radius), 0, 1) / 3
        taper[radius <= 1e-6] = 0
        blocks = []
        for center in (1.9, 3.0):
            weights = taper * np.exp(-((radius - center) ** 2) / (2 * 0.46**2))
            blocks.extend(weights.sum(axis=0) @ vectors_by_site)
        result.append(blocks)
    return elements, np.array(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-inputs", help="Export the four expanded site feature matrices")
    args = parser.parse_args()
    graphs = Graphs.load("M")
    with np.load(CACHE / "M5_sites.npz") as data:
        threshold = float(np.quantile(data["ddev"], 0.75))
        assert abs(threshold - 0.3334180525505748) < 1e-12
        training = data["tr"]
        tests = data["te"]
        starts = np.r_[0, np.cumsum(data["n"])]
        saved = {size: data[f"d{size}"] for size in EXPECTED_COUNTS}

    assert set(ROWS).issubset(tests) and set(ROWS).isdisjoint(training)
    assert all(len(graphs.keys[i]) <= 4 for i in training)
    with open("evidence/pairwise/labels-M5.csv", newline="") as stream:
        targets = {int(r["row"]): float(r["native"]) for r in csv.DictReader(stream)}
    symbols = graphs.alphabet
    embedding = np.random.default_rng(5963).normal(size=(len(symbols), 7))
    embedding /= np.linalg.norm(embedding, axis=1, keepdims=True)
    vectors = dict(zip(symbols, embedding))
    identity = dict(zip(symbols, np.eye(len(symbols))))
    site_features = {}
    queries = {}
    # mp_records verifies the complete compressed archive before streaming.
    for i, (structure, target) in enumerate(mp_records()):
        if i in ROWS:
            assert target == targets[i]
            elements, direct = direct_descriptor(structure, vectors)
            assert Counter(elements) == STOICHIOMETRY[i]
            if args.site_inputs:
                _, radial = direct_descriptor(structure, identity)
                expanded = np.column_stack(([identity[e] for e in elements], radial))
                original = graphs.x[graphs.sites(np.array([i]))].toarray()
                np.testing.assert_allclose(expanded, original, rtol=0, atol=1e-10)
                site_features[str(i)] = expanded
            queries[i] = (elements, direct)
            print("Matbench", i, "e_form", target, "volume", structure["lattice"]["volume"])
    assert set(queries) == set(ROWS)
    if args.site_inputs:
        np.savez_compressed(args.site_inputs, **site_features)

    print("development threshold", threshold)
    for size in EXPECTED_COUNTS:
        # Reproject the actual prefix, using separate radial blocks. Search
        # all training sites of each matching central element by brute force.
        training_sites = graphs.sites(training[:size])
        features = graphs.x[training_sites]
        width = len(symbols)
        projected = np.hstack(
            [features[:, j * width : (j + 1) * width] @ embedding for j in (1, 2)]
        )
        centers = symbols[graphs.central[training_sites]]
        counts = []
        for row in ROWS:
            elements, direct = queries[row]
            distances = np.empty(len(elements))
            for element in sorted(set(elements)):
                selected = np.array(elements) == element
                distances[selected] = cdist(direct[selected], projected[centers == element]).min(1)
            index = int(np.flatnonzero(tests == row).item())
            original = saved[size][starts[index] : starts[index + 1]]
            np.testing.assert_allclose(distances, original, rtol=0, atol=1e-10)
            counts.append(int(np.count_nonzero(distances > threshold)))
            print(
                size,
                row,
                "poor",
                counts[-1],
                "/",
                len(elements),
                "smallest threshold margin",
                f"{min(abs(distances - threshold)):.9f}",
            )
            print("distances", *(f"{d:.9f}" for d in distances))
        assert tuple(counts) == EXPECTED_COUNTS[size]
    print("PASS original archive, direct periodic descriptors and exhaustive nearest neighbors")


if __name__ == "__main__":
    main()
