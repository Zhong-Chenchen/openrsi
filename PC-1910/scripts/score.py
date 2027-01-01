"""Evaluate immutable, row-aligned predictions using same-record formation energies."""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np

from contrasts import (SIZES, bins, bin_results, by_formula, decomposition, integrated,
                       longitudinal, outcomes)
from gaps import certificates, oracle
from structures import formula, formula_text, jarvis_records, mp_records
from uniform import formation, geometry_key, unary_energies


EVIDENCE = Path('evidence')
COVERAGE = EVIDENCE / 'coverage'
PREDICTIONS = EVIDENCE / 'estimates'
RESULTS = EVIDENCE / 'results'
VERSIONS = ('graph', 'composition', 'frozen')
TASKS = ('J5', 'J4', 'M5', 'M4', 'U5', 'U4')


def read_csv(path):
    with path.open(newline='') as src:
        return list(csv.DictReader(src))


def write_csv(path, rows):
    records = list(rows)
    if not records:
        print(path, 'no eligible contrasts')
        return
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='') as src:
        writer = csv.DictWriter(src, fieldnames=list(records[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    tmp.replace(path)
    print(path, len(records), flush=True)


def manifest(task, versions=VERSIONS):
    paths = [COVERAGE / f'{geometry_key(task)}.csv']
    paths.extend(PREDICTIONS / f'{task}-{size}-{model}.csv' for size in SIZES
                 for model in versions)
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


@dataclass
class Panel:
    task: str
    rows: np.ndarray
    ids: list
    formulas: list
    sites: np.ndarray
    poor: np.ndarray
    models: list
    pred: np.ndarray

    @classmethod
    def load(cls, task, versions=VERSIONS):
        raw = read_csv(COVERAGE / f'{geometry_key(task)}.csv')
        ids = [r['id'] for r in raw]
        f = [r['formula'] for r in raw]
        idx = np.array([int(r['row']) for r in raw])
        if len(ids) != len(set(ids)) or not np.all(np.diff(idx) > 0):
            raise ValueError('Duplicate identifiers or wrong row order')
        n = np.array([int(r['sites']) for r in raw])
        poor = np.array([[int(r[f'poor{s}']) for r in raw] for s in SIZES])
        all_splits = []
        models = []
        for size in SIZES:
            table = {}
            for model in versions:
                data = read_csv(PREDICTIONS / f'{task}-{size}-{model}.csv')
                if not np.array_equal([int(r['row']) for r in data], idx):
                    raise ValueError('Prediction order mismatch')
                if model == 'frozen':
                    table[model] = np.array([float(r[model]) for r in data])
                else:
                    table[model] = np.array([float(r['ensemble']) for r in data])
                    members = []
                    for seed in (1910, 1911, 1912):
                        y = np.array([float(r[f'seed{seed}']) for r in data])
                        members.append(y)
                        table[f'{model}_{seed}'] = y
                    np.testing.assert_array_equal(table[model], np.mean(members, axis=0))
            if models and models != list(table):
                raise ValueError('Different model order across sizes')
            models = list(table)
            all_splits.append(np.column_stack(list(table.values())))
        pred = np.stack(all_splits)
        if not np.isfinite(pred).all():
            raise ValueError('Nonfinite prediction')
        return cls(task, idx, ids, f, n, poor, models, pred)

    def labels(self):
        """Extract only the requested cohort after checking every joined ID and formula."""
        values = np.full(len(self.rows), np.nan)
        if self.task[0] in ('J', 'U'):
            refs = unary_energies() if self.task[0] == 'U' else None
            records = jarvis_records()
            for k, i in enumerate(self.rows):
                row = records[i]
                elements = row['atoms']['elements']
                self.check_record(k, row['jid'], elements)
                values[k] = (formation(row, refs) if refs is not None
                             else row['formation_energy_peratom'])
        elif self.task[0] == 'M':
            at = {idx: k for k, idx in enumerate(self.rows)}
            for i, (structure, value) in enumerate(mp_records()):
                if i in at:
                    k = at[i]
                    elements = [s['species'][0]['element'] for s in structure['sites']]
                    self.check_record(k, f'MProw-{i}', elements)
                    values[k] = value
        else:
            raise ValueError(self.task)
        if not np.isfinite(values).all():
            raise ValueError('Missing test reference')
        return values

    def check_record(self, k, identifier, elements):
        if (identifier != self.ids[k] or len(elements) != self.sites[k]
                or formula_text(formula(elements)) != self.formulas[k]):
            raise ValueError(f'Invalid record join {k}')


def checked_panel(task):
    lock = PREDICTIONS / f'{task}-lock.json'
    if json.loads(lock.read_text()) != manifest(task):
        raise ValueError('Coverage or predictions changed after lock')
    return Panel.load(task)


def controls(panel, groups):
    for j, name in enumerate(panel.models):
        if name.startswith('composition'):
            span = max(np.ptp(panel.pred[:, ids, j], axis=1).max() for ids in groups.values())
            print(name, 'max same-formula variation', span)
            if span > 1.e-5:
                raise ValueError('Composition model has structural information')


def score(panel):
    dest = RESULTS / panel.task
    dest.mkdir(parents=True, exist_ok=True)
    groups = by_formula(panel.formulas)
    controls(panel, groups)
    supports = {(t, scope): pair for t, scope, pair in bins(groups, panel.poor, panel.sites)}
    labels = panel.labels()
    pred, models = panel.pred, panel.models
    z = outcomes(pred, labels)
    totals = np.abs(pred * panel.sites[None, :, None] - (labels * panel.sites)[None, :, None])
    np.testing.assert_allclose(totals / panel.sites[None, :, None], z[..., 0], atol=1.e-13)
    write_csv(dest / 'bins.csv', bin_results(supports, models, z))
    write_csv(dest / 'persistence.csv', longitudinal(supports, models, z))
    write_csv(dest / 'change.csv', decomposition(supports, models, z))
    write_csv(dest / 'exposure.csv', integrated(groups, panel.poor, panel.sites, models, z))
    write_csv(dest / 'oracles.csv', oracle(supports, models, pred, labels))
    write_csv(dest / 'gaps.csv', certificates(supports, models, pred, labels))
    print('all joins and independent interval checks passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=TASKS)
    parser.add_argument('--lock', action='store_true', help='validate and hash predictions only')
    args = parser.parse_args()
    if args.lock:
        path = PREDICTIONS / f'{args.task}-lock.json'
        check = manifest(args.task)
        panel = Panel.load(args.task)
        controls(panel, by_formula(panel.formulas))
        if path.exists() and json.loads(path.read_text()) != check:
            raise ValueError('Original lock disagrees with the files')
        path.write_text(json.dumps(check, indent=2) + '\n')
        print('locked', path, 'rows', len(panel.rows))
    else:
        score(checked_panel(args.task))
