"""Independent aggregation from raw targets, sparse graphs and saved weights.

No score, contrast, coverage or model code is called. The MP input decoder is shared.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from statistics import fmean
import zipfile

import numpy as np
from scipy.special import expit
from scipy.sparse import csr_matrix

from structures import mp_records


ROOT = Path('evidence')
LOCAL = Path('.cache/features')
MODEL = Path('.cache/models')


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def raw(task, table):
    indexed = {int(r['row']): r for r in table}
    values = {}
    formulas = {}
    if task[0] in ('J', 'U'):
        if task[0] == 'U':
            unary = json.loads(Path('.cache/data/unary.json').read_text(), parse_float=Decimal)
        path = Path('.cache/data/38521619.zip')
        with zipfile.ZipFile(path) as z:
            data = json.loads(z.read(z.namelist()[0]))
        for i, r in indexed.items():
            item = data[i]
            assert item['jid'] == r['id'] and item['func'] == 'OptB88vdW'
            formulas[i] = item['atoms']['elements']
            if task[0] == 'U':
                total = sum(count * Decimal(unary[symbol]['energy'])
                            for symbol, count in Counter(formulas[i]).items())
                energy = Decimal(str(item['optb88vdw_total_energy']))
                values[i] = float(energy - total / len(formulas[i]))
            else:
                values[i] = float(item['formation_energy_peratom'])
    else:
        for i, (structure, label) in enumerate(mp_records()):
            if i in indexed:
                assert f'MProw-{i}' == indexed[i]['id']
                values[i] = float(label)
                formulas[i] = [s['species'][0]['element'] for s in structure['sites']]
    keys = {}
    for i, row in indexed.items():
        n = int(row['sites'])
        assert n == len(formulas[i])
        keys[i] = frozenset((e, Fraction(q, n)) for e, q in Counter(formulas[i]).items())
    assert len(set(keys.values())) == len({r['formula'] for r in table})
    assert all(len(f) >= 5 if task[1] == '5' else len(f) == 4 for f in keys.values())
    return values, keys


def replay_weights(task, n, model, table, test_matrix, ptr, rows):
    """Direct float64 inference, full site expansion and no PyTorch."""
    result = {}
    seeds = (1910, 1911, 1912)
    nets = []
    for seed in seeds:
        path = MODEL / f'{task}-{n}-{model}-{seed}.npz'
        with np.load(path) as files:
            nets.append([(files[f'{i}.weight'].T.astype(float), files[f'{i}.bias'].astype(float))
                         for i in (0, 2, 4)])
    for first in range(0, len(table), 128):
        last = min(first + 128, len(table))
        a, b = ptr[first], ptr[last]
        block = test_matrix[a:b].toarray().astype(np.float32).astype(float)
        dim = block.shape[1] // 3
        if model == 'composition':
            for k in range(first, last):
                crystal = block[ptr[k]-a:ptr[k+1]-a]
                crystal[:, dim:2*dim] = crystal[:, :dim].mean(axis=0)
                crystal[:, 2*dim:] = 0.
        computed = []
        for net in nets:
            x = block
            for weight, bias in net[:-1]:
                u = x @ weight + bias
                x = u * expit(u)
            site = (x @ net[-1][0] + net[-1][1]).ravel()
            computed.append(np.add.reduceat(site, ptr[first:last]-a) / np.diff(ptr[first:last+1]))
        for j, seed in enumerate(seeds):
            original = [float(r[f'seed{seed}']) for r in rows[first:last]]
            result[seed] = max(result.get(seed, 0.), float(np.max(np.abs(computed[j]-original))))
        result['ensemble'] = max(result.get('ensemble', 0.), float(np.max(np.abs(
            np.mean(computed, axis=0) - [float(r['ensemble']) for r in rows[first:last]]))))
    print('float64 expanded replay max absolute differences', n, model, result)
    assert max(result.values()) < 2.e-5


def test_graphs(task, ids, counts):
    with np.load(LOCAL / f'{task[0]}.npz') as f:
        ptr = f['offsets']
        x = csr_matrix((f['data'], f['indices'], f['indptr']),
                       shape=(ptr[-1], 3 * len(f['alphabet'])))
    sites = np.concatenate([np.arange(ptr[i], ptr[i+1]) for i in ids])
    assert np.array_equal(np.diff(ptr)[ids], counts)
    return x[sites]


def run(task, weights):
    locks = json.loads((ROOT / 'estimates' / f'{task}-lock.json').read_text())
    assert len(locks) == 7
    for path, digest in locks.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    geometry = task.replace('U', 'J')
    records = read(ROOT / 'coverage' / f'{geometry}.csv')
    ids = [int(r['row']) for r in records]
    assert len(ids) == len(set(ids))
    target, key = raw(task, records)
    counts = [int(r['sites']) for r in records]
    offsets = np.r_[0, np.cumsum(counts)]
    if weights:
        matrix = test_graphs(geometry, ids, counts)
    formula_ids = defaultdict(list)
    for i in ids:
        formula_ids[key[i]].append(i)
    assert min(map(len, formula_ids.values())) >= 2
    print(task, 'crystals', len(ids), 'unique formulas', len(formula_ids))
    sizes = (20000, 55000)
    p = {}
    error = {}
    max_comp = 0.
    min_comp_margin = np.inf
    for n in sizes:
        with np.load(LOCAL / f'{geometry}_sites.npz') as f:
            assert list(f['te']) == ids
            distances = f[f'd{n}']
            tau = float(f['threshold'])
            assert abs(tau - np.percentile(f['ddev'], 75)) < 1e-14
        p[n] = {}
        for j, i in enumerate(ids):
            poor = int((distances[offsets[j]:offsets[j+1]] > tau).sum())
            assert poor == int(records[j][f'poor{n}'])
            p[n][i] = Fraction(poor, counts[j])
        for model in ('graph', 'composition', 'frozen'):
            path = ROOT / 'estimates' / f'{task}-{n}-{model}.csv'
            rows = read(path)
            assert [int(r['row']) for r in rows] == ids
            if weights and model != 'frozen':
                replay_weights(task, n, model, records, matrix, offsets, rows)
            columns = [col for col in rows[0] if col != 'row']
            for column in columns:
                name = f'{model}_{column[4:]}' if column.startswith('seed') else model
                pred = {i: float(r[column]) for i, r in zip(ids, rows)}
                # Multiply each side back to a cell quantity before normalizing.
                err = {i: float(abs(Decimal(str(pred[i])) * c - Decimal(str(target[i])) * c) / c)
                       for i, c in zip(ids, counts)}
                error[n, name] = err
                if model == 'composition':
                    for group in formula_ids.values():
                        span = max(pred[i] for i in group) - min(pred[i] for i in group)
                        max_comp = max(max_comp, span)
                        min_comp_margin = min(min_comp_margin,
                                              min(abs(err[i]-v) for i in group for v in (.05, .1)))
    print('max composition spread', max_comp, 'minimum composition hit margin', min_comp_margin)
    assert all(p[20000][i] >= p[55000][i] for i in ids)
    contrasts = {}
    for n in sizes:
        for tag in ['binary', 'common', 'fixed', 'q01', 'q02', 'q03', 'q12', 'q13', 'q23']:
            lo, hi = [], []
            formulas = 0
            for group in formula_ids.values():
                early = [i for i in group if p[20000][i] < Fraction(1, 2)]
                late = [i for i in group if p[55000][i] >= Fraction(1, 2)]
                if tag in ('common', 'fixed') and not (early and late):
                    continue
                if tag == 'fixed':
                    left, right = early, late
                elif tag.startswith('q'):
                    q = {i: min(3, int(4 * p[n][i])) for i in group}
                    left, right = [[i for i in group if q[i] == int(s)] for s in tag[1:]]
                else:
                    left = [i for i in group if 2 * p[n][i] < 1]
                    right = [i for i in group if 2 * p[n][i] >= 1]
                if left and right:
                    formulas += 1
                    lo.extend(left)
                    hi.extend(right)
            if formulas:
                contrasts[n, tag] = formulas, lo, hi
    data = read(ROOT / 'results' / task / 'bins.csv')
    assert {(int(r['size']), r['scope'], r['model']) for r in data} == {
        (n, tag, model) for n, tag in contrasts for k, model in error if k == n}
    max_delta = 0.
    for row in data:
        n, tag, model = int(row['size']), row['scope'], row['model']
        nf, lo, hi = contrasts[n, tag]
        err = error[n, model]
        assert int(row['formulas']) == nf
        for side, idx in [('low', lo), ('high', hi)]:
            assert len(idx) == int(row[f'{side}_n'])
            for tol, metric in [(.1, 'hit100'), (.05, 'hit050')]:
                assert sum(err[i] < tol for i in idx) == int(row[f'{side}_{metric}_count'])
            delta = abs(float(row[f'{side}_mae']) - fmean(err[i] for i in idx))
            max_delta = max(max_delta, delta)
        if model in ('composition', 'graph', 'frozen') and tag == 'binary':
            print(n, model, 'support', nf, 'high hits', sum(err[i] < .1 for i in hi),
                  '/', len(hi), 'MAE', fmean(err[i] for i in hi))
    assert max_delta < 1e-12
    print('checked bin table rows', len(data), 'max MAE difference', max_delta)
    ll, hh = contrasts[20000, 'fixed'][1:]
    hl = sorted(set(contrasts[20000, 'common'][2]) - set(hh))
    groups = {'HH': hh, 'HL': hl, 'LL': ll}
    pers = read(ROOT / 'results' / task / 'persistence.csv')
    for row in pers:
        group, name = row['group'], row['model']
        idx = groups[group]
        assert len(idx) == int(row['count'])
        for tol, keyname in [(.1, 'hit100_both'), (.05, 'hit050_both')]:
            actual = {i for i in idx if all(error[n, name][i] < tol for n in sizes)}
            assert len(actual) == int(row[keyname])
    for group, idx in groups.items():
        g, c, f = [{i for i in idx if all(error[n, name][i] < .1 for n in sizes)}
                   for name in ('graph', 'composition', 'frozen')]
        print(group, 'rows', len(idx), 'persistent graph', len(g), 'formulas', len({key[i] for i in g}),
              'composition', len(c), 'intersection', len(g & c), 'frozen', len(f))
        if group == 'HH' and task == 'J5':
            print('HH persistent graph IDs', [r['id'] for r in records if int(r['row']) in g])
    if task == 'J5':
        formulas = []
        for n in sizes:
            high = contrasts[n, 'binary'][2]
            wins = [i for i in high if error[n, 'frozen'][i] < .1]
            assert len(wins) == 2 and all(2 <= p[n][i] * 4 < 3 for i in wins)
            formulas.append({key[i] for i in wins})
        assert formulas[0].isdisjoint(formulas[1])
        assert [len(ll), len(hl), len(hh)] == [11, 3, 9]
        print('verified original successes have disjoint formulas and fall in Q2')
    print('PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=['J5', 'J4', 'M5', 'M4', 'U5', 'U4'])
    parser.add_argument('--weights', action='store_true')
    args = parser.parse_args()
    run(args.task, args.weights)
