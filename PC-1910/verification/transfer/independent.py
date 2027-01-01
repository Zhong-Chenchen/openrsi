"""Second implementation using all unmerged sites and declarative group-by-formula checks.

Use --sites with regenerated features for an offline weight replay, omit it to
operate only on the compact forecasts and coverage/label tables.
"""
import argparse
import collections
import csv
from hashlib import sha256
import itertools
import json
from pathlib import Path
import statistics as stats
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SIZES = [20000, 55000]


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def replay(network, graph, start, rows, composition):
    counts = np.diff(graph.offsets)[rows]
    data = graph.x[graph.sites(rows)].astype(np.float64)
    first = np.cumsum(counts) - counts
    if composition:
        d = graph.alphabet.size
        onehot = data[:, :d].toarray()
        averages = np.add.reduceat(onehot, first, axis=0) / counts[:, None]
        data = np.hstack([onehot, np.repeat(averages, counts, axis=0), np.zeros_like(onehot)])
    # No compressed/reweighted site representation or PyTorch call.
    for key in ('0', '2', '4'):
        data = data @ network[key+'.weight'].astype(float).T + network[key+'.bias']
        if key != '4':
            data /= 1 + np.exp(-data)
    pred = np.add.reduceat(data[:, 0], first) / counts
    error = abs(pred - network['pred']).max()
    assert error < 1e-5, (start, error)
    print(start, 'max abs', format(error, '.12g'), 'n', len(rows))
    return error


def check_data(ds, sites):
    oq = ds == 'OQ'
    seeds = range(1910, 1916) if oq else range(1913, 1919)
    cover = table(Path('evidence/oqmd/coverage-full.csv' if oq else 'evidence/coverage/M5.csv'))
    labels = table(HERE / 'outcomes.csv' if oq else Path('evidence/pairwise/labels-M5.csv'))
    ref = {int(r['row']): float(r['e_form' if oq else 'native']) for r in labels}
    ix = [int(r['row']) for r in cover]
    assert set(ix) == set(ref) and len(ix) == len(ref)
    if sites:
        sys.path.insert(0, str(Path.cwd() / 'scripts'))
        from graphs import Graphs
        graph = Graphs.load('transfer-O5' if oq else 'M')
        index = np.arange(57500, 57500 + len(ix)) if oq else np.array(ix)
        np.testing.assert_array_equal(graph.ids[index].astype(str), [r['id'] for r in cover])
        if oq:
            a = np.load('../PC-6824/local/oqmd/source_y.npy', mmap_mode='r')
            np.testing.assert_array_equal(a[ix], [ref[i] for i in ix])
    for j, r in enumerate(cover):
        r['key'] = r['formula_key' if oq else 'formula']
        r['target'] = ref[ix[j]]
        r['entry'] = int(r['id'].split('-')[-1])
        r['p'] = {n: int(r[f'poor{n}']) / int(r['sites']) for n in SIZES}
    for kind in (['graph', 'composition'] if oq else ['graph']):
        for n in SIZES:
            values = []
            for s in seeds:
                path = (HERE / 'fits' / f'{kind}-{n}-{s}.npz' if oq else
                        Path(f'evidence/fresh-seeds/M5-{n}-{s}.npz'))
                with np.load(path, allow_pickle=False) as network:
                    np.testing.assert_array_equal(network['rows'], ix)
                    if sites:
                        replay(network, graph, path.stem, index, kind == 'composition')
                    values.append(network['pred'].tolist())
            for r, preds in zip(cover, zip(*values)):
                r[n] = preds
        validate(cover, ds, kind)


def almost(value, expected):
    assert abs(float(expected) - value) < 1e-10, (value, expected)


def paired(rows, sizes):
    low = collections.defaultdict(list)
    high = collections.defaultdict(list)
    for r in rows:
        if all(r['p'][n] < .5 for n in sizes):
            low[r['key']].append(r)
        if all(r['p'][n] >= .5 for n in sizes):
            high[r['key']].append(r)
    support = sorted(low.keys() & high.keys())
    return support, low, high


def validate(rows, name, model):
    checked = 0
    for sizes in ([20000], [55000], SIZES):
        keys, low, high = paired(rows, sizes)
        for n in sizes:
            for which, members in [('low', low), ('high', high)]:
                loss = [abs(stats.mean(r[n])-r['target']) for k in keys for r in members[k]]
                match, = [x for x in bins if x['dataset'] == name and x['model'] == model
                           and x['fit'] == 'ensemble' and x['cohort'] == ('fixed' if len(sizes)==2 else 'matched')
                           and x['size'] == str(n) and x['side'] == which]
                assert len(loss) == int(match['count']) and len(keys) == int(match['formulas'])
                almost(stats.mean(loss), match['mae'])
                for tol, col in [(.1, 'hits10'), (.05, 'hits05')]:
                    assert sum(x < tol for x in loss) == int(match[col])
                checked += 1
        if model != 'graph':
            continue
        for selected in diag:
            if (selected['dataset'] != name or selected['exclude_shared'] != 'False'
                    or selected['size'] != (str(sizes[0]) if len(sizes)==1 else 'both')):
                continue
            split = selected['split_seeds'] == 'True'
            tol = float(selected['tolerance'])
            panel = [r for k in keys for r in high[k]]
            for method in ('p', 'sd'):
                def rank(r):
                    if method == 'p':
                        return max(r['p'][n] for n in sizes), r['entry']
                    value = max(stats.pstdev(r[n][:3] if split else r[n]) for n in sizes)
                    return value, r['entry']
                ordered = sorted(panel, key=rank)
                ok = [all(abs(stats.mean(r[n][3:] if split else r[n])-r['target']) < tol for n in sizes)
                      for r in ordered]
                k = len(ok)//2
                assert sum(ok[:k]) == int(selected['kept_'+method+'_hits'])
                # Sum of weighted mistakes with harmonic weights equals mean prefix risk.
                risks = [0.0]
                for j in range(len(ok), 0, -1):
                    risks.append(risks[-1] + 1/j)
                auc = sum(w for w, hit in zip(risks[:0:-1], ok) if not hit)/len(ok)
                almost(auc, selected[method+'_aurc'])
                checked += 1
    match, = [x for x in summary if x['dataset'] == name and x['model'] == model]
    values = []
    witnesses = []
    for key in keys:
        gains = []
        for a, b in itertools.product(low[key], high[key]):
            d = a['target'] - b['target']
            gains.append([abs(d)-abs(stats.mean(a[n])-stats.mean(b[n])-d) for n in SIZES])
            witnesses.append(abs(d) >= .2 and all(abs(stats.mean(r[n])-r['target']) < .1
                                                   for n in SIZES for r in (a,b)))
        values.append([stats.mean(v) for v in zip(*gains)])
    assert sum(witnesses) == int(match['hits10']) and len(witnesses) == int(match['pairs'])
    for n, v in zip(SIZES, zip(*values)):
        almost(stats.mean(v), match['adv'+str(n)])
    print('PASS', name, model, 'checks', checked, 'pair count', len(witnesses))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sites', action='store_true')
    args = parser.parse_args()
    for name, expected in json.loads((HERE/'lock.json').read_text())['files'].items():
        path = Path(name) if name.startswith('evidence/') else HERE / name
        assert sha256(path.read_bytes()).hexdigest() == expected
    bins = table(HERE/'bins.csv')
    diag = table(HERE/'diagnostic.csv')
    summary = table(HERE/'gap_summary.csv')
    for ds in ('OQ', 'MP'):
        check_data(ds, args.sites)
    print('PASS all central contrasts, primary ranks, tolerances and harmonic prefix risks')
