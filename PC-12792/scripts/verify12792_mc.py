"""Cross-check the two late-window scans via independent Poisson point sampling."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.special import gammainc


def statistic(width, k, b):
    p = np.where(k > 0, gammainc(k, .187*width), 1.)
    q = np.where(b > 0, gammainc(b, .0345*width), 1.)
    return p*q


def counts(rng, n):
    # Seed the shortest (9 to 13 s) interval directly. Then lengthen it by
    # simulating the superimposed Poisson processes with exponential waits.
    k = rng.poisson(4*.187, n)
    b = rng.poisson(4*.0345, n)
    current = statistic(4., k, b)
    continuous = current.copy()
    total = .187 + .0345
    nxt = 4. + rng.exponential(1/total, n)
    for stop in (5., 6., 7.):
        while True:
            i = np.flatnonzero(nxt <= stop)
            if not len(i):
                break
            is_k = rng.random(len(i)) < .187/total
            k[i] += is_k
            b[i] += ~is_k
            continuous[i] = np.minimum(continuous[i], statistic(nxt[i], k[i], b[i]))
            nxt[i] += rng.exponential(1/total, len(i))
        current = np.minimum(current, statistic(stop, k, b))
    return np.array([np.sum(current <= statistic(6., 3, 2)),
                     np.sum(continuous <= statistic(13.-7.687, 3, 2))])


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    ref = json.loads(args.reference.read_text())
    seed, batches, size = 127920101, 40, 50000
    rng = np.random.default_rng(seed)
    hits = sum(counts(rng, size) for _ in range(batches))
    n = size*batches
    results = dict(seed=seed, replicates=n, batch_size=size)
    for label, h in zip(("discrete_min_product", "continuous_min_product"), hits):
        expected = ref[label]["probability"]
        z = (h-n*expected)/np.sqrt(n*expected*(1-expected))
        results[label] = dict(hits=int(h), probability=h/n, expected=expected, z=z)
        assert abs(z) < 5
    print(json.dumps(results, indent=2))
    args.output.write_text(json.dumps(results, indent=2)+"\n")
