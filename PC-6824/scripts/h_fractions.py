"""Empirical H atomic fractions from structure arrays only."""
from collections import Counter
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np

from splits import digest


def main():
    cache = Path('local/oqmd')
    ptr, z, has_h, ids = [np.load(cache / (name + '.npy'), mmap_mode='r')
                          for name in ('ptr', 'z', 'has_h', 'ids')]
    ordered = np.flatnonzero(has_h)
    splits = json.loads(Path('results/splits.json').read_text())
    assert digest(ids[ordered]) == splits['h_ids_sha256']
    counts = Counter()
    for i in ordered:
        sites = z[ptr[i]:ptr[i + 1]]
        fraction = Q(int(np.count_nonzero(sites == 1)), len(sites))
        assert 0 < fraction <= 1
        counts[fraction] += 1
    n = sum(counts.values())
    assert n == splits['h']
    mean = sum(v * k for k, v in counts.items()) / n
    variance = sum(v * (k - mean)**2 for k, v in counts.items()) / n
    result = dict(n=n, ids_sha256=splits['h_ids_sha256'], distinct=len(counts),
                  mean=str(mean), mean_decimal=float(mean), sd=float(variance)**0.5,
                  frequencies={str(k): v for k, v in sorted(counts.items())})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
