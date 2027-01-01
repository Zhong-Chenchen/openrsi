"""Read-only Terra audit for the reference-standardized JARVIS U route.

This script does not fit a model, write a prediction, or alter a lock.  It
checks the pinned archive and wheel, recomputes the U targets with Decimal and
the production float path, verifies U4/U5 row artifacts, and audits the lock
write path statically.
"""

from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from baseline import ARCHIVE, ARCHIVE_HASH, check_file
from coverage_sites import SIZES, random_matrices, split
from graphs import Graphs
from uniform import UNARY, UNARY_HASH, formation, unary_energies

WHEEL = ROOT / '.cache/ref/jarvis_tools-2022.12.11.whl'
WHEEL_HASH = 'a72c44d1754b66fe3d7131c06ecd44a5a14e89125403cfa429611fad2570eec4'
EXPECTED_TARGET_HASHES = {
    ('U5', 20000): '0f2fabba0ffcfe7d7864da6cb604a65ab6081295921f0dcf4903c151ada9d746',
    ('U5', 55000): '2047bcea0d1f350393bc9769f2e234e8538a928f50ee82c3ca82adb30e5b0fb7',
    ('U4', 20000): 'fbd99b5f43250de8883fc290ae6d7d51b849581beaa1dc342876c6daeafb802c',
    ('U4', 55000): '2bcb8272f4503682abf7b16683ef1c87f63f28c143d0727ef49bde0949140099',
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def quantiles(values):
    values = np.asarray(values, dtype=float)
    return tuple(float(x) for x in np.quantile(values, [0.5, 0.9, 0.99, 1.0]))


def load_archive():
    check_file(ARCHIVE, ARCHIVE_HASH)
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = archive.namelist()
        if names != ['jdft_3d-12-12-2022.json']:
            raise AssertionError(f'unexpected archive members: {names}')
        # Decimal parsing preserves decimal values published in JSON tokens.
        rows = json.loads(archive.read(names[0]), parse_float=Decimal)
    if len(rows) != 75993:
        raise AssertionError(f'archive row count {len(rows)}')
    if any(row.get('func') != 'OptB88vdW' for row in rows):
        raise AssertionError('archive contains a non-OptB88vdW row')
    return rows


def load_unary():
    check_file(UNARY, UNARY_HASH)
    raw = json.loads(UNARY.read_text(), parse_float=Decimal)
    if len(raw) != 89:
        raise AssertionError(f'unary row count {len(raw)}')
    floats = unary_energies()
    if set(raw) != set(floats):
        raise AssertionError('unary symbols differ between Decimal and float loaders')
    return raw, floats


def wheel_audit():
    if sha256(WHEEL) != WHEEL_HASH:
        raise AssertionError('JARVIS wheel hash mismatch')
    with zipfile.ZipFile(WHEEL) as archive:
        wheel_unary = archive.read('jarvis/analysis/thermodynamics/unary.json')
        energetics = archive.read(
            'jarvis/analysis/thermodynamics/energetics.py').decode()
        exporter = archive.read('jarvis/db/vasp_to_xml.py').decode()
    if hashlib.sha256(wheel_unary).hexdigest() != UNARY_HASH:
        raise AssertionError('wheel unary.json differs from the pinned unary file')
    if 'form_en = round(float(form_en) / float(atoms.num_atoms), 5)' not in energetics:
        raise AssertionError('wheel form_enp implementation changed')
    if not all(needle in exporter for needle in (
            'rel_en = final_energy / num_atoms',
            'info["relaxed_energy"] = round(rel_en, 5)')):
        raise AssertionError('wheel relaxed-energy exporter changed')
    print('WHEEL', WHEEL_HASH, 'unary_bytes_match', True,
          'form_enp_divides_cell_total', True,
          'relaxed_energy_divides_by_atoms_and_rounds_5', True)


def audit_archive_units(rows, unary_decimal, refs):
    finite = []
    field_places = Counter()
    native_places = Counter()
    per_atom_error = []
    cell_error = []
    decimal_float_error = []
    native = []
    standardized = []
    for row in rows:
        elements = row['atoms']['elements']
        count = len(elements)
        field = row['optb88vdw_total_energy']
        if field in (None, 'na', 'NaN'):
            continue
        if not isinstance(field, Decimal):
            field = Decimal(str(field))
        finite.append(field)
        field_places[-field.as_tuple().exponent] += 1
        native_value = row['formation_energy_peratom']
        if isinstance(native_value, Decimal):
            native_places[-native_value.as_tuple().exponent] += 1
        reference_decimal = (
            sum((unary_decimal[element]['energy'] for element in elements), Decimal(0))
            / Decimal(count))
        target_decimal = field - reference_decimal
        target_float = formation(row, refs)
        decimal_float_error.append(abs(Decimal.from_float(target_float) - target_decimal))
        standardized.append(target_float)
        native_float = float(native_value)
        native.append(native_float)
        per_atom_error.append(float(target_decimal - Decimal(str(native_float))))
        cell_error.append(float(field / Decimal(count) - reference_decimal
                                - Decimal(str(native_float))))
    per_atom_abs = np.abs(np.asarray(per_atom_error, dtype=float))
    cell_abs = np.abs(np.asarray(cell_error, dtype=float))
    print('ARCHIVE', 'rows', len(rows), 'finite_optb88vdw_total_energy', len(finite),
          'field_decimal_places', dict(sorted(field_places.items())),
          'native_decimal_places', dict(sorted(native_places.items())))
    print('UNIT_TEST per_atom_abs_quantiles', quantiles(per_atom_abs),
          'cell_energy_abs_quantiles', quantiles(cell_abs),
          'per_atom_below_1e-3', int((per_atom_abs < 1e-3).sum()),
          'cell_below_1e-3', int((cell_abs < 1e-3).sum()))
    decimal_float_error = np.asarray([float(value) for value in decimal_float_error])
    print('ARITHMETIC decimal_vs_production_float_abs_max',
          float(decimal_float_error.max()), 'above_1e-14',
          int((decimal_float_error > 1e-14).sum()),
          'above_1e-12', int((decimal_float_error > 1e-12).sum()))
    if len(finite) != len(rows):
        raise AssertionError('U route silently accepts missing relaxed energies')
    if int((per_atom_abs < 1e-3).sum()) <= int((cell_abs < 1e-3).sum()):
        raise AssertionError('per-atom interpretation did not beat cell-energy interpretation')
    return np.asarray(standardized), np.asarray(native), per_atom_abs


def audit_targets(rows, refs, unary_decimal):
    graph = Graphs.load('J')
    by_row = {}
    for task, order in (('U5', 5), ('U4', 4)):
        train, development, test = split(graph, order)
        sites_path = ROOT / f'.cache/features/J{order}_sites.npz'
        with np.load(sites_path) as sites:
            for key, expected in (('tr', train), ('dev', development), ('te', test)):
                if not np.array_equal(sites[key], expected):
                    raise AssertionError(f'{task} J site split mismatch in {key}')
        path = ROOT / f'.cache/features/{task}_train.npz'
        with np.load(path, allow_pickle=False) as saved:
            if not np.array_equal(saved['rows'], train):
                raise AssertionError(f'{task} cached rows mismatch')
            if str(saved['source']) != ARCHIVE_HASH or str(saved['unary']) != UNARY_HASH:
                raise AssertionError(f'{task} stale source metadata')
            target = saved['target'].copy()
            if target.shape != train.shape or target.dtype != np.float64:
                raise AssertionError(f'{task} target shape or dtype mismatch')
            expected = np.asarray([formation(rows[index], refs) for index in train], dtype=float)
            decimal_expected = np.asarray([
                float(rows[index]['optb88vdw_total_energy'] -
                      sum((unary_decimal[element]['energy']
                           for element in rows[index]['atoms']['elements']), Decimal(0)) /
                      Decimal(len(rows[index]['atoms']['elements'])))
                for index in train], dtype=float)
            if not np.array_equal(target, expected):
                raise AssertionError(f'{task} target differs from production formation()')
            decimal_delta = np.abs(target - decimal_expected)
            if float(decimal_delta.max()) > 1e-14:
                raise AssertionError(f'{task} target differs from Decimal-to-float result')
            digest = hashlib.sha256(target.tobytes()).hexdigest()
            expected_digest = EXPECTED_TARGET_HASHES[(task, 55000)]
            if digest != expected_digest:
                raise AssertionError(f'{task} target digest {digest} != {expected_digest}')
            prefix_digest = hashlib.sha256(target[:20000].tobytes()).hexdigest()
            if prefix_digest != EXPECTED_TARGET_HASHES[(task, 20000)]:
                raise AssertionError(f'{task} prefix target digest mismatch')
            print('TARGET', task, 'rows', len(train), 'hash', digest,
                  'prefix_hash', prefix_digest, 'production_equal', True,
                  'decimal_float_max_abs_delta', float(decimal_delta.max()))
            for row, value in zip(train, target):
                by_row.setdefault(int(row), []).append((task, float(value)))
        overlap = set(map(int, train)) & set(map(int, test))
        if overlap:
            raise AssertionError(f'{task} train/test overlap')
        print('SPLIT', task, 'train', len(train), 'development', len(development),
              'test', len(test), 'disjoint', True)
    common = [values for values in by_row.values() if len(values) == 2]
    if common:
        deltas = np.asarray([abs(values[0][1] - values[1][1]) for values in common])
        print('CROSS_ORDER', 'shared_training_rows', len(common),
              'max_target_delta', float(deltas.max()),
              'exact_equal_rows', int((deltas == 0).sum()))
        if np.any(deltas != 0):
            raise AssertionError('same JARVIS row has different U4/U5 target values')


def audit_static_flow():
    fit = (ROOT / 'scripts/fit_inputs.py').read_text()
    learn = (ROOT / 'scripts/learn.py').read_text()
    score = (ROOT / 'scripts/score.py').read_text()
    if 'from score import' in fit or 'from score import' in learn:
        raise AssertionError('training code imports score labels')
    checks = {
        'training_uses_prefix': 'y = torch.tensor(target, dtype=torch.float32)' in learn
        and 'fit(pack, y[:n], n, testing, seed)' in learn,
        'test_labels_loaded_only_in_score': 'def labels(self):' in score
        and 'formation(row, refs)' in score,
        'source_hash_checked': "saved['source']" in fit and "saved['unary']" in fit,
        'deterministic_algorithms': 'torch.use_deterministic_algorithms(True)' in learn,
        'fixed_seed_tuple': 'SEEDS = (1910, 1911, 1912)' in learn,
        'task_size_seed_digest': "tag = f'{task}-{n}-{kind}-{seed}'" in learn,
        'prediction_write_replaces_path': 'tmp.replace(path)' in fit,
        'score_rechecks_manifest': 'json.loads(lock.read_text()) != manifest(task)' in score,
    }
    if not all(checks.values()):
        raise AssertionError(f'static flow check failed: {checks}')
    print('STATIC_FLOW', ' '.join(f'{name}={value}' for name, value in checks.items()))


def audit_locks():
    estimates = ROOT / 'evidence/estimates'
    present = []
    for task in ('U5', 'U4'):
        for size in (20000, 55000):
            for model in ('graph', 'composition', 'frozen'):
                path = estimates / f'{task}-{size}-{model}.csv'
                if path.exists():
                    present.append(path.name)
    locks = [name for name in ('U5-lock.json', 'U4-lock.json')
             if (estimates / name).exists()]
    print('LOCK_STATE', 'U_prediction_files', present, 'U_lock_files', locks,
          'prediction_artifacts_present', bool(present),
          'locks_present', bool(locks))
    if not present and not locks:
        print('LOCK_STATE interpretation=U_targets_are_reproducible_but_U_predictions_are_not_locked')


def audit_prediction_rows():
    estimates = ROOT / 'evidence/estimates'
    graph = Graphs.load('J')
    found = []
    for task, order in (('U5', 5), ('U4', 4)):
        _, _, test = split(graph, order)
        for size in (20000, 55000):
            path = estimates / f'{task}-{size}-frozen.csv'
            if not path.exists():
                continue
            with path.open(newline='') as source:
                rows = list(csv.DictReader(source))
            identifiers = np.asarray([int(row['row']) for row in rows], dtype=np.int64)
            values = np.asarray([float(row['frozen']) for row in rows], dtype=float)
            if not np.array_equal(identifiers, test) or not np.isfinite(values).all():
                raise AssertionError(f'{path.name} has invalid row order or values')
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            found.append(path.name)
            print('PREDICTION_ROWS', path.name, 'rows', len(rows),
                  'test_alignment', True, 'finite', True, 'sha256', digest)
    print('PREDICTION_STATE', 'frozen_files', found,
          'U_prediction_rows_checked', bool(found))


def independent_frozen_features(graph, rows):
    """Rebuild the frozen readout inputs without calling fit_inputs.frozen_features."""
    _, weights, bias = random_matrices(len(graph.alphabet))
    counts = np.diff(graph.offsets)
    output = np.empty((len(rows), graph.x.shape[1] + len(bias)))
    for first in range(0, len(rows), 256):
        block_rows = rows[first:first + 256]
        sites = graph.x[graph.sites(block_rows)]
        response = np.tanh(sites @ weights + bias) / 16.0
        starts = np.r_[0, np.cumsum(counts[block_rows])[:-1]]
        block = output[first:first + len(block_rows)]
        block[:, :graph.x.shape[1]] = np.add.reduceat(sites.toarray(), starts, axis=0)
        block[:, graph.x.shape[1]:] = np.add.reduceat(response, starts, axis=0)
        block /= counts[block_rows, None]
    return output


def audit_frozen_values():
    graph = Graphs.load('J')
    estimates = ROOT / 'evidence/estimates'
    for task, order in (('U5', 5), ('U4', 4)):
        train, _, test = split(graph, order)
        with np.load(ROOT / f'.cache/features/{task}_train.npz') as saved:
            target = saved['target'].copy()
        features = independent_frozen_features(graph, np.r_[train, test])
        for size in SIZES:
            path = estimates / f'{task}-{size}-frozen.csv'
            if not path.exists():
                continue
            mean = features[:size].mean(axis=0)
            centered = features[:size] - mean
            normal = centered.T @ centered + .015 * np.eye(features.shape[1])
            rhs = centered.T @ (target[:size] - target[:size].mean())
            weights = np.linalg.solve(normal, rhs)
            expected = target[:size].mean() + (features[len(train):] - mean) @ weights
            with path.open(newline='') as source:
                saved = np.asarray([float(row['frozen']) for row in csv.DictReader(source)])
            delta = np.abs(saved - expected)
            if not np.isfinite(delta).all() or float(delta.max()) > 1e-12:
                raise AssertionError(f'{path.name} differs from independent frozen replay')
            print('PREDICTION_REPLAY', path.name, 'max_abs_delta', float(delta.max()),
                  'exact_float_rows', int((delta == 0).sum()))


def main():
    print('AUDIT', 'GPT-6.1 Terra ultra', 'root', ROOT)
    wheel_audit()
    rows = load_archive()
    unary_decimal, refs = load_unary()
    standardized, native, shift = audit_archive_units(rows, unary_decimal, refs)
    print('TARGET_SHIFT all_archive_rows_abs_quantiles', quantiles(shift),
          'above_1e-3', int((shift > 1e-3).sum()),
          'above_1e-2', int((shift > 1e-2).sum()),
          'above_1e-1', int((shift > 1e-1).sum()))
    audit_targets(rows, refs, unary_decimal)
    audit_prediction_rows()
    del rows, unary_decimal, standardized, native, shift, refs
    audit_frozen_values()
    audit_static_flow()
    audit_locks()
    print('RESULT', 'PASS read-only U target and provenance audit')


if __name__ == '__main__':
    main()
