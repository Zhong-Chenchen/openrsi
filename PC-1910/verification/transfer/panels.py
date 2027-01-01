"""Read the two complete forecast panels and build overlapping supports without losses."""
import itertools
from pathlib import Path
import numpy as np

from freeze import HERE, OQ, MP, SIZES, PRIOR, SEEDS, read, fit

ELEMENT = (". H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn "
           "Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce "
           "Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn "
           "Fr Ra Ac Th Pa U Np Pu").split()


def symbols(code):
    parts = (pair.split('x') for pair in code[1:].split('_'))
    return ''.join(sorted(ELEMENT[int(a)] + (b if b != '1' else '') for a, b in parts))


def index_rows(name):
    table = read(OQ if name == 'OQ' else MP)
    ix = np.array([int(r['row']) for r in table])
    ids = np.array([int(r['id'].split('-')[-1]) for r in table])
    formula = np.array([symbols(r['formula_key']) if name == 'OQ' else r['formula'] for r in table])
    assert len(set(formula)) == (3386 if name == 'OQ' else len(set(r['formula'] for r in table)))
    assert len(set(ids)) == len(ids)
    if name == 'MP':
        np.testing.assert_array_equal(ids, ix)
    p = np.array([[int(r[f'poor{n}']) / int(r['sites']) for r in table] for n in SIZES])
    assert (p[0] >= p[1]).all() and (p >= 0).all() and (p <= 1).all()
    return table, ix, ids, formula, p


def predictions(model):
    seeds = PRIOR if model == 'MP' else SEEDS
    outputs = []
    for n in SIZES:
        columns = []
        for seed in seeds:
            with np.load(fit(model, n, seed), allow_pickle=False) as arch:
                columns.append(arch['pred'])
        outputs.append(columns)
    return np.array(outputs)


def labels(dataset, rows):
    if dataset == 'MP':
        y = {int(r['row']): float(r['native']) for r in read(Path('evidence/pairwise/labels-M5.csv'))}
        assert len(y) == len(rows)
        return np.array([y[row] for row in rows])
    target = HERE / 'outcomes.csv'
    if not target.exists():
        import csv
        cache = Path('../PC-6824/local/oqmd')
        assert not np.load(cache / 'has_h.npy', mmap_mode='r')[rows].any()
        values = np.load(cache / 'source_y.npy', mmap_mode='r')[rows]
        assert np.isfinite(values).all()
        with target.open('x', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(['row', 'e_form'])
            writer.writerows(zip(rows, values.tolist()))
    y = read(target)
    np.testing.assert_array_equal(rows, [int(r['row']) for r in y])
    return np.array([float(r['e_form']) for r in y])


def overlap(formula, left, right):
    common = np.intersect1d(formula[left], formula[right])
    eligible = np.isin(formula, common)
    return np.where(eligible & left)[0], np.where(eligible & right)[0]


def supports(formula, p):
    for i, n in enumerate(SIZES):
        yield 'matched', str(n), i, overlap(formula, p[i] < .5, p[i] >= .5)
        q = np.minimum((p[i] * 4).astype(int), 3)
        for a, b in itertools.combinations(range(4), 2):
            yield f'Q{a+1}-Q{b+1}', str(n), i, overlap(formula, q == a, q == b)
    pair = overlap(formula, p[0] < .5, p[1] >= .5)
    for i, n in enumerate(SIZES):
        yield 'fixed', str(n), i, pair
