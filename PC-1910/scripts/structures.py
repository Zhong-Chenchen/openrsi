"""Geometry and immutable row indices only. No energies enter these routines."""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import zipfile

import numpy as np

from baseline import ARCHIVE, ARCHIVE_HASH, check_file


CACHE = Path('.cache/features')


def jarvis_records():
    check_file(ARCHIVE, ARCHIVE_HASH)
    with zipfile.ZipFile(ARCHIVE) as zf:
        rows = json.loads(zf.read('jdft_3d-12-12-2022.json'))
    if len(rows) != 75993 or any(row['func'] != 'OptB88vdW' for row in rows):
        raise ValueError('Unexpected JARVIS snapshot or functional')
    return rows


def jarvis_geometry():
    for row in jarvis_records():
        atoms = row['atoms']
        if not atoms['cartesian']:
            raise ValueError('Cartesian JARVIS coordinates required')
        yield row['jid'], atoms['elements'], atoms['lattice_mat'], atoms['coords']


MP = Path('.cache/data/matbench_mp_e_form.json.gz')
MP_HASH = 'dedcb1d4ba2e3e50dbdd45ba5bc647a00e9c2bcf8f8bf556dc8e92caa39eb21f'


def mp_records():
    """Stream the rows of a split-oriented JSON file to bound the working set."""
    check_file(MP, MP_HASH)
    decoder = json.JSONDecoder()
    with gzip.open(MP, 'rt', encoding='utf-8') as src:
        buf = src.read(2 ** 20)
        prefix, buf = buf.split('"data": [', 1)
        meta = json.loads(prefix + '"data": []}')
        if meta['columns'] != ['structure', 'e_form'] or meta['index'] != list(range(132752)):
            raise ValueError('Unexpected MP schema')
        pos = 0
        for index in meta['index']:
            if len(buf) - pos < 65536:
                buf = buf[pos:] + src.read(2 ** 20)
                pos = 0
            if index:
                if buf[pos:pos + 2] != ', ':
                    raise ValueError(f'Unexpected row delimiter at {index}')
                pos += 2
            try:
                row, pos = decoder.raw_decode(buf, pos)
            except json.JSONDecodeError:
                buf = buf[pos:] + src.read(2 ** 20)
                row, pos = decoder.raw_decode(buf)
            yield row
        if (buf[pos:] + src.read()).strip() != ']}':
            raise ValueError('Unexpected MP trailer')


def mp_geometry():
    for i, (struct, _) in enumerate(mp_records()):
        sites = struct['sites']
        if any(len(s['species']) != 1 or s['species'][0]['occu'] != 1 for s in sites):
            raise ValueError(f'Partial occupancy in MP row {i}')
        elements = [s['species'][0]['element'] for s in sites]
        yield f'MProw-{i}', elements, struct['lattice']['matrix'], [s['xyz'] for s in sites]


def formula(elements):
    counts = Counter(elements)
    divisor = math.gcd(*counts.values())
    return tuple((symbol, value // divisor) for symbol, value in sorted(counts.items()))


def formula_text(key):
    return ''.join(symbol + (str(num) if num != 1 else '') for symbol, num in key)


def partition(keys, order, max_size, seed=93254, dev_size=2500):
    """Single 5+ holdout or a strictly quaternary secondary task."""
    multiplicity = Counter(keys)
    pool = [i for i, k in enumerate(keys) if len(k) < order]
    test = [i for i, k in enumerate(keys) if multiplicity[k] > 1 and
            (len(k) == order or (order == 5 and len(k) > 5))]
    perm = np.random.default_rng(seed).permutation(pool)
    if len(pool) < max_size + dev_size:
        raise ValueError(f'cannot draw {max_size} train + {dev_size} dev from {len(pool)}')
    return perm[:max_size], perm[max_size:max_size + dev_size], np.asarray(test)


def survey(rows):
    ids = []
    keys = []
    sites = []
    for identifier, elements, lattice, positions in rows:
        if len(elements) != len(positions):
            raise ValueError(identifier)
        ids.append(identifier)
        keys.append(formula(elements))
        sites.append(len(elements))
    full = set.union(*[{s for s, _ in k} for k in set(keys)])
    print('rows', len(ids), 'unique IDs', len(set(ids)), 'sites', sum(sites),
          'max cell', max(sites), 'species', len(full))
    print('distinct species -> rows', dict(sorted(Counter(map(len, keys)).items())))
    for order in (4, 5):
        for size in (20000, 55000):
            try:
                train, dev, test = partition(keys, order, size)
            except ValueError as exc:
                print(order, exc)
                continue
            formulas = lambda ix: {keys[i] for i in ix}
            tr, dv, te = map(formulas, (train, dev, test))
            species = {s for k in tr for s, _ in k}
            print(order, size, 'train formulas', len(tr), 'next 2500 formulas', len(dv),
                  'shared train/next', len(tr & dv), 'train/test', len(tr & te),
                  'test rows', len(test), 'test formulas', len(te), 'missing from train',
                  sorted(full - species), 'test species missing',
                  sorted({s for k in te for s, _ in k} - species))


if __name__ == '__main__':
    import sys
    survey(mp_geometry() if sys.argv[1:] == ['M'] else jarvis_geometry())
