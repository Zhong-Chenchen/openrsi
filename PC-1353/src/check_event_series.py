"""Independently recompute event-window budgets from the saved event tables."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from assess import write_csv
from mc import DIAM


def rows(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def check(folder, result, lag):
    spec = json.loads((folder.parent / 'spec.json').read_text())
    pos = np.load(folder / 'positions.npy', mmap_mode='r')
    n = pos.shape[1]
    pins = spec['pins']
    box = np.sqrt(n)
    one = 36 // spec['stride']
    t = np.arange(one - 1, len(pos) - lag * one, one)
    f = t + lag * one
    displacement = pos[f] - pos[t]
    z = np.einsum('ijk,ijk->ij', displacement, displacement) / (DIAM / 2) ** 2
    radius2 = np.full(z.shape, np.inf)
    for pin in pos[0, :pins]:
        delta = pos[t] - pin
        delta -= box * np.rint(delta / box)
        radius2 = np.minimum(radius2, np.einsum('ijk,ijk->ij', delta, delta))
    groups = {'near': radius2 < (8 * DIAM) ** 2, 'far': radius2 > (24 * DIAM) ** 2}
    for group in groups.values():
        group[:, :pins] = False
    ref = z[groups['far']].mean()
    names = ('birth', 'death', 'split', 'join', 'glide', 'split_short', 'split_tau',
             'split_wide', 'split_halo', 'wide_halo', 'unbinding_or_birth')
    masks = {name: np.zeros_like(z, dtype=bool) for name in names}
    shifted = {name: np.zeros_like(z, dtype=bool) for name in names}
    checks = {'split_short': one // 3, 'split_tau': one, 'split_wide': one,
              'wide_halo': one}

    def mark(target, name, frame, ids):
        # Find origins for which frame lies in (origin, endpoint - follow-up].
        left = np.searchsorted(t, frame - lag * one + checks.get(name, 0), side='left')
        right = np.searchsorted(t, frame, side='left')
        target[name][left:right, ids] = True

    for event in rows(result / 'events.csv'):
        frame = int(event['frame'])
        ids = np.array([int(value) for value in event['participants'].split()])
        name = event['event']
        selected = [(name, ids)]
        if name in ('birth', 'split'):
            selected.append(('unbinding_or_birth', ids))
        if name == 'split':
            if int(event['span_steps']) >= one // 3:
                selected.append(('split_short', ids))
            delta = pos[frame, :, None] - pos[frame, ids][None, :]
            delta -= box * np.rint(delta / box)
            distance2 = np.einsum('ijk,ijk->ij', delta, delta)
            halo = np.flatnonzero(np.min(distance2, axis=1) < (2 * np.sqrt(2 / np.sqrt(3))) ** 2)
            selected.append(('split_halo', halo))
            if int(event['span_steps']) >= one:
                selected.append(('split_tau', ids))
                if float(event['max_gap_b']) >= 3:
                    selected.extend((('split_wide', ids), ('wide_halo', halo)))
        for label, participants in selected:
            mark(masks, label, frame, participants)
            mark(shifted, label, (frame + len(pos) // 2) % len(pos), participants)

    reference = {row['event']: row for row in rows(result / 'footprints.csv')}
    output = []
    for name in names:
        measured = {}
        for region, band in groups.items():
            total = band.sum()
            use = band & masks[name]
            measured[f'fraction_{region}'] = use.sum() / total
            measured[f'raw_{region}'] = z[use].sum() / total
            measured[f'centered_{region}'] = (z[use] - ref).sum() / total
            measured[f'shifted_{region}'] = (z[band & shifted[name]] - ref).sum() / total
            measured[f'other_{region}'] = (z[band & ~masks[name]] - ref).sum() / total
        differences = {key: abs(value - float(reference[name][key]))
                       for key, value in measured.items()}
        worst = max(differences.values())
        if worst > 1e-8:
            raise AssertionError((folder, name, differences))
        output.append(dict(start=spec['start'], seed=spec['seed'], stage=int(folder.name[1:]),
                           event=name, maximum_absolute_error=worst,
                           origins=len(t), event_rows=len(rows(result / 'events.csv'))))
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('result', type=Path)
    parser.add_argument('--lag', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    checked = check(args.folder, args.result, args.lag)
    write_csv(args.out, checked)
    print(args.folder, len(checked), 'definitions, max error',
          max(row['maximum_absolute_error'] for row in checked), flush=True)
