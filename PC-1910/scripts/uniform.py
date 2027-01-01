"""JARVIS targets with one elemental reference table (protocol U)."""
import hashlib
import json
from math import fsum
from pathlib import Path

import numpy as np

from baseline import ARCHIVE_HASH, check_file
from coverage_sites import SIZES, split
from graphs import Graphs
from structures import CACHE, jarvis_records

UNARY = Path('.cache/data/unary.json')
UNARY_HASH = 'c1072ce55297a814774e8d151cf5160b38eb88f13930be29917d2e95f1ecc583'


def geometry_key(task):
    return 'J' + task[1:] if task.startswith('U') else task


def unary_energies():
    check_file(UNARY, UNARY_HASH)
    return {z: float(item['energy']) for z, item in json.loads(UNARY.read_text()).items()}


def formation(item, energies):
    elements = item['atoms']['elements']
    reference = fsum(energies[e] for e in elements) / len(elements)
    return float(item['optb88vdw_total_energy']) - reference


def build(graphs, records, order, energies):
    task = f'U{order}'
    tr, dev, te = split(graphs, order)
    with np.load(CACHE / f'J{order}_sites.npz') as audit:
        for key, ids in [('tr', tr), ('dev', dev), ('te', te)]:
            np.testing.assert_array_equal(ids, audit[key])
    revised = np.empty(len(tr))
    native = np.empty(len(tr))
    for i, row in enumerate(tr):
        item = records[row]
        if graphs.ids[row] != item['jid']:
            raise ValueError(f'Row mismatch {row}')
        revised[i] = formation(item, energies)
        native[i] = float(item['formation_energy_peratom'])
    if not np.isfinite(revised).all():
        raise ValueError('Invalid standardized training reference')
    for size in SIZES:
        difference = np.abs(revised[:size] - native[:size])
        print(task, size, 'training rows, absolute shift mean and max',
              difference.mean(), difference.max(), 'counts above 1e-3/1e-2/1e-1',
              [(difference > tol).sum().item() for tol in (.001, .01, .1)])
        print('prefix target SHA-256', hashlib.sha256(revised[:size].tobytes()).hexdigest())
    path = CACHE / f'{task}_train.npz'
    tmp = path.with_suffix('.part.npz')
    np.savez(tmp, rows=tr, target=revised, source=ARCHIVE_HASH, unary=UNARY_HASH)
    tmp.replace(path)


if __name__ == '__main__':
    graph = Graphs.load('J')
    rows = jarvis_records()
    refs = unary_energies()
    for order in (5, 4):
        build(graph, rows, order, refs)
