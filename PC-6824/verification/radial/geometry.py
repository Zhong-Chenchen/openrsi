"""Collect fixed source-distance cutoffs and exposure counts, without energy data.

Run from the PC-6824 root. Requires the parent OQMD structure cache.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "scripts"))
from crystal_graph import CrystalGraphs
from splits import digest, partition, subset


def get_summary(graph):
    z, src, dst, offsets = graph
    lengths = torch.linalg.vector_norm(torch.from_numpy(offsets), dim=1).numpy()
    touched = (z[src] == 1) | (z[dst] == 1)
    return lengths, touched


def main():
    torch.set_num_threads(1)
    cache = ROOT / 'local/oqmd'
    graphs = CrystalGraphs(cache)
    ids = np.load(cache / 'ids.npy', mmap_mode='r')
    pool, _, h = partition(cache)
    rows = subset(pool, .01, 0)
    assert digest(ids[rows]) == '637b1594b317c2596371e3b9dad4ddcf67f168286cb99af741f5c3ec2a7006c6'
    shortest = []
    for row in rows:
        lengths, incident = get_summary(graphs[row])
        assert not incident.any()
        shortest.append(lengths.min())
    shortest = np.array(shortest)
    cutoffs = np.quantile(shortest.astype(float), [.01, .05, .10], method='linear')
    with np.load(ROOT / 'verification/weight_edit/inference.npz', allow_pickle=False) as pack:
        public_ids = pack['entry_id'][:len(h)]
    by_id = {ids[idx]: idx for idx in h}
    ordered = [by_id[i] for i in public_ids]
    assert len(set(ordered)) == len(h) == 13863
    counts = []
    for row in ordered:
        lengths, incident = get_summary(graphs[row])
        counts.append([np.count_nonzero(mask & (lengths < t))
                       for t in cutoffs for mask in (incident, ~incident)])
    counts = np.asarray(counts)
    table = HERE / 'source_minima.npz'
    np.savez_compressed(table, entry_id=ids[rows], shortest=shortest)
    np.savez_compressed(HERE / 'exposure.npz', entry_id=public_ids, counts=counts)
    report = dict(source_rows=len(shortest), ordered_train_ids=digest(ids[rows]),
                  held_out_rows=len(ordered), ordered_h_ids=digest(public_ids),
                  units='angstrom', minimum=float(shortest.min()), maximum=float(shortest.max()),
                  source_minima_sha256=sha256(table.read_bytes()).hexdigest(),
                  exposure_sha256=sha256((HERE / 'exposure.npz').read_bytes()).hexdigest(),
                  cutoff=cutoffs.tolist(), float32_floor=cutoffs.astype(np.float32).tolist(),
                  crystals=(counts > 0).sum(axis=0).tolist(),
                  directed_edges=counts.sum(axis=0).tolist())
    data = json.dumps(report, indent=2, allow_nan=False)
    (HERE / 'geometry.json').write_text(data + '\n')
    print(data)


if __name__ == '__main__':
    main()
