"""Recompute stored endpoint MSDs, event accounting and endpoint energies."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'src'))
from mc import potential
from run import block_measures


def digest(path):
    h = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def check_layout(item):
    placement, seed, modes = item
    folder = ROOT / '.private/runs/series' / f'{placement}-{seed}' / 'T0'
    spec = json.loads((folder.parent / 'spec.json').read_text())
    record = json.loads((folder / 'complete.json').read_text())
    positions = np.load(folder / 'positions.npy', mmap_mode='r')
    first = np.load(folder / 'equilibrated.npy')
    max_energy = 0.0
    checked = 0
    for directory in ('series', 'series_remaining'):
        for mode in modes:
            branch = HERE / directory / f'{placement}-{seed}' / mode
            result = json.loads((branch / 'complete.json').read_text())
            for name in ('events', 'stats', 'endpoints'):
                if digest(branch / f'{name}.npy') != result[f'{name}_sha256']:
                    raise ValueError(f'{name} digest mismatch in {branch}')
            events = np.load(branch / 'events.npy')
            stats = np.load(branch / 'stats.npy')
            ends = np.load(branch / 'endpoints.npy')
            blocks = result['blocks']
            starts = np.stack([first if b == 0 else positions[b * 144 - 1] for b in blocks])
            if mode == 'open':
                expected = np.stack([positions[(b + 1) * 144 - 1] for b in blocks])
                np.testing.assert_array_equal(ends, expected)
            np.testing.assert_array_equal(ends[:, :spec['pins']], starts[:, :spec['pins']])
            measured = block_measures(starts, ends, spec['pins'])
            for name, expected in measured.items():
                np.testing.assert_allclose(expected, result['measure'][name], atol=1e-11, rtol=0)
            proposals = events[np.r_[True, np.diff(events[:, 0]) != 0]] if len(events) else events
            if len(proposals) != result['graph_proposals']:
                raise ValueError(f'Event proposal count mismatch in {branch}')
            if int(proposals[:, 2].sum()) != result['vetoes']:
                raise ValueError(f'Event veto count mismatch in {branch}')
            for column, name in ((2, 'graph_proposals'), (4, 'vetoes'), (5, 'accepted')):
                if int(stats[:, column].sum()) != result[name]:
                    raise ValueError(f'Statistics count mismatch for {name} in {branch}')
            if int((events[:, 2] == 0).sum()) != result['accepted_swaps']:
                raise ValueError(f'Accepted swap count mismatch in {branch}')
            if mode == 'open' and np.any(proposals[:, 2]):
                raise ValueError(f'Unexpected open veto in {branch}')
            if mode == 'isolated':
                np.testing.assert_array_equal(proposals[:, 2] != 0, proposals[:, 5] != 0)
                np.testing.assert_array_equal(stats[:, 1], stats[:, 9])
            if mode == 'charge':
                np.testing.assert_array_equal(proposals[:, 2] != 0, proposals[:, 4] != 0)
                np.testing.assert_array_equal(stats[:, 0], stats[:, 8])
            if mode == 'frozen':
                if np.any(proposals[:, 2] != 1) or result['accepted_swaps'] != 0:
                    raise ValueError(f'Frozen graph changed in {branch}')
            for start, end, energy in zip(starts, ends, stats[:, 6]):
                discrepancy = abs(potential(end, record['gamma']) -
                                  potential(start, record['gamma']) - energy)
                max_energy = max(max_energy, discrepancy)
                if discrepancy > 1e-6:
                    raise ValueError(f'Endpoint energy mismatch in {branch}')
            checked += 1
    return {'placement': placement, 'seed': seed, 'branches': checked,
            'max_energy_error': max_energy}


def check_pilot(modes):
    with (ROOT / 'results/branch-pilot-filtered.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    checks = 0
    max_error = 0.0
    for placement in ('offsite', 'lattice'):
        for mode in modes:
            if mode == 'open':
                continue
            matched = [r for r in rows if r['start'] == placement and r['stage'] == '1'
                       and r['mode'] == mode]
            if len(matched) != 1:
                raise ValueError('Missing full-grid pilot comparison')
            parts = [json.loads((HERE / directory / f'{placement}-135310' / mode /
                                 'complete.json').read_text())
                     for directory in ('pilot', 'pilot_remaining')]
            if sorted(sum((r['blocks'] for r in parts), [])) != list(range(16)):
                raise ValueError('The pilot block sets do not partition the full grid')
            for name, prefix in (('measure', ''), ('open_measure', 'open_')):
                for band in ('near', 'far'):
                    total = sum(sum(r[name][band + '_block_sums']) for r in parts)
                    count = sum(sum(r[name][band + '_block_counts']) for r in parts)
                    error = abs(total / count - float(matched[0][prefix + band]))
                    max_error = max(max_error, error)
                    if error > 1e-9:
                        raise ValueError('Combined pilot MSD differs from full-grid record')
                    checks += 1
    return {'checks': checks, 'max_absolute_error': max_error}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot-only', action='store_true')
    parser.add_argument('--charge-only', action='store_true', help='Audit the additional fixed-Q runs')
    args = parser.parse_args()
    modes = ('charge',) if args.charge_only else ('open', 'isolated', 'frozen')
    prefix = 'charge_' if args.charge_only else ''
    pilot = check_pilot(modes)
    (HERE / (prefix + 'pilot_verification.json')).write_text(json.dumps(pilot, indent=2) + '\n')
    print(f"Verified {pilot['checks']} combined pilot MSDs against the full-grid pilot, "
          f"maximum absolute error {pilot['max_absolute_error']:.3g}", flush=True)
    if args.pilot_only:
        return
    jobs = [(placement, seed, modes) for seed in range(135320, 135335)
            for placement in ('offsite', 'lattice')]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check_layout, jobs))
    output = {'maps': len(results), 'branches': sum(r['branches'] for r in results),
              'max_energy_error': max(r['max_energy_error'] for r in results),
              'per_map': results}
    (HERE / (prefix + 'verification.json')).write_text(json.dumps(output, indent=2) + '\n')
    print(f"Verified {output['branches']} saved branches across {output['maps']} maps, "
          f"maximum independent endpoint energy error {output['max_energy_error']:.3g}")


if __name__ == '__main__':
    main()
