"""Evaluate the same fixed-pair diagnostic on the 2026-12-31 accepted #13890 network."""
import ast
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

from pairwise_validation import BOOTSTRAPS, BOOTSTRAP_SEED, SIZES, read_csv

ROOT = Path(__file__).resolve().parents[1] / 'evidence'
HERE = ROOT / 'accepted-13890'
PREDICTION_HASHES = {
    20000: 'f674aff20b58c158f0f54daa3501cfe79e7b46c3fa1362f1d94348c437099c99',
    55000: '354669ebe4eb7f380115d8d32a73ad09bcda061e503676e3beb962b1aa519e16',
}


def training_lines(path):
    out = {}
    for line in path.read_text().splitlines():
        for size in SIZES:
            if line.startswith(f'{size} 59 '):
                out[size] = {'dev_mae': float(line.split()[-1])}
            if line.startswith(f'{size} ') and ' [' in line:
                values = ast.literal_eval(line[line.index('['):line.index(']') + 1])
                assert len(values) == int(line.split()[1])
                out[size]['gap'] = values
    return out


def summary(values):
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = rng.choice(values, size=(BOOTSTRAPS, len(values))).mean(axis=1)
    return dict(mean=float(values.mean()), interval=np.percentile(draws, [2.5, 97.5]).tolist(),
                leave_one_range=[float((values.sum()-values.max()) / (len(values)-1)),
                                 float((values.sum()-values.min()) / (len(values)-1))])


def main():
    assert (HERE / 'train-replay-13890.txt').read_bytes() == (HERE / 'diagnostic-replay-13890.txt').read_bytes()
    assert sha256((HERE / 'published.txt').read_bytes()).hexdigest() == (
        'b161ddf411caee51a3646fc5a473b953ac6e221e6f80e253cee0d197a42fc52c')
    assert sha256((HERE / 'paired-replay-13890.txt').read_bytes()).hexdigest() == (
        '434b368d776ba6fb720d5111b2efbba489787a52dc80bc38998ffc8fdab9dc03')
    published = training_lines(HERE / 'published.txt')
    replay = training_lines(HERE / 'train-replay-13890.txt')
    labels = ROOT / 'pairwise' / 'labels-J5.csv'
    assert sha256(labels.read_bytes()).hexdigest() == (
        '622f97fad7295fd97e62e5119b130e6ffd74d03847a66e51ea9d72d4d0258ed1')
    table = read_csv(ROOT / 'coverage' / 'J5.csv')
    target = read_csv(labels)
    assert len(table) == len(target) == 463
    ids = [r['row'] for r in table]
    assert ids == [r['row'] for r in target] and len(set(ids)) == 463
    y = np.array([float(r['native']) for r in target])
    sites = np.array([int(r['sites']) for r in table])
    by_formula = defaultdict(list)
    for i, row in enumerate(table):
        by_formula[row['formula']].append(i)
    assert len(by_formula) == 157
    results = dict(train_stdout_identical=True, n=len(y), formulas=len(by_formula), per_size={},
                   bootstrap=dict(seed=BOOTSTRAP_SEED, draws=BOOTSTRAPS))
    high, prediction = {}, {}
    for size in SIZES:
        exported = HERE / f'accepted-{size}.csv'
        assert sha256(exported.read_bytes()).hexdigest() == PREDICTION_HASHES[size]
        rows = read_csv(exported)
        assert [r['row'] for r in rows] == ids
        np.testing.assert_array_equal([int(r['sites']) for r in rows], sites)
        poor = np.array([int(r['poor']) for r in rows])
        assert ((0 <= poor) & (poor <= sites)).all()
        high[size] = poor * 2 >= sites
        prediction[size] = np.array([float(r['forecast']) for r in rows])
        assert np.isfinite(prediction[size]).all()
        err32 = abs(prediction[size].astype('f4') - y.astype('f4'))
        deltas = []
        matched_rows = []
        for group in by_formula.values():
            mask = high[size][group]
            if mask.any() and not mask.all():
                matched_rows.extend(group)
                deltas.append(float(err32[group][mask].mean() - err32[group][~mask].mean()))
        np.testing.assert_array_equal(deltas, replay[size]['gap'])
        rng = np.random.default_rng(728)
        interval = np.percentile(rng.choice(deltas, (50000, len(deltas))).mean(1), [2.5, 97.5])
        results['per_size'][size] = dict(supported=len(deltas), dev=replay[size]['dev_mae'],
            published_dev=published[size]['dev_mae'], high_minus_low=float(np.mean(deltas)),
            published_high_minus_low=float(np.mean(published[size]['gap'])),
            interval=interval.tolist(),
            site_count_differences=int(sum(x != int(r[f'poor{size}']) for x, r in zip(poor, table))))
        for side, is_high in [('low', False), ('high', True)]:
            subset = [i for i in matched_rows if high[size][i] == is_high]
            err = abs(prediction[size][subset] - y[subset])
            results['per_size'][size][side] = dict(crystals=len(err), mae=float(err.mean()),
                                                    hits=int(sum(err < .1)))
    low, severe = ~high[20000], high[55000]
    assert not np.any(low & severe)
    supported = {}
    for formula, group in sorted(by_formula.items()):
        a = [i for i in group if low[i]]
        b = [j for j in group if severe[j]]
        if a and b:
            supported[formula] = a, b
    per_formula = {}
    for formula, (a, b) in supported.items():
        pairs = list(product(a, b))
        zero = np.mean([abs(y[i] - y[j]) for i, j in pairs])
        record = dict(pairs=len(pairs), low=len(a), high=len(b), zero=float(zero))
        for size, pred in prediction.items():
            err = abs(pred-y)
            loss = np.mean([abs((pred[j]-pred[i]) - (y[j]-y[i])) for i, j in pairs])
            # Independent broadcast calculation on residuals, in reverse orientation.
            residual = pred-y
            np.testing.assert_allclose(loss, abs(residual[a, None] - residual[b]).mean(),
                                       rtol=0, atol=1.e-14)
            record[str(size)] = dict(loss=float(loss), advantage=float(zero-loss),
                                     high_minus_low=float(err[b].mean()-err[a].mean()))
        per_formula[formula] = record
    fixed = dict(formulas=len(supported), pairs=sum(r['pairs'] for r in per_formula.values()),
                 zero=float(np.mean([r['zero'] for r in per_formula.values()])))
    for size, pred in prediction.items():
        estimates = {k: summary([r[str(size)][k] for r in per_formula.values()])
                     for k in ('loss', 'advantage', 'high_minus_low')}
        for name, index in [('low', 0), ('high', 1)]:
            selected = [i for g in supported.values() for i in g[index]]
            absolute = abs(pred[selected] - y[selected])
            estimates[name] = dict(crystals=len(selected), mae=float(absolute.mean()),
                                   hits=int(sum(absolute < 0.1)))
        fixed[size] = estimates
    fixed['change'] = summary([r['55000']['advantage'] - r['20000']['advantage']
                               for r in per_formula.values()])
    results.update(fixed=fixed, per_formula=per_formula)
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
