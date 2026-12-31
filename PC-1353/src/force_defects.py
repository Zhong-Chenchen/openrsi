"""Relate pin force, defect occupancy, and primary-lag motion per layout."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from history import load_history
from mc import DIAM, periodic
from assess import write_csv


SCALE = (DIAM / 2) ** 2


def pin_force(xy, pins, gamma, cutoff, box):
    """Return dimensionless force magnitude and pin energy for mobile sites."""
    mobile = xy[pins:]
    delta = periodic(xy[:pins, None, :] - mobile[None, :, :], box)
    r2 = np.einsum('pij,pij->pi', delta, delta)
    active = r2 < cutoff**2
    safe = np.maximum(r2, 1e-30)
    coeff = 3 * gamma / (np.pi * np.sqrt(np.pi))
    vector = coeff * delta / safe[:, :, None]**2.5
    vector *= active[:, :, None]
    force = np.linalg.norm(vector.sum(axis=0), axis=1)
    energy = gamma / (np.pi * np.sqrt(np.pi)) * np.sum(
        (safe**-1.5 - cutoff**-3) * active, axis=0)
    return force, energy


def measure(run, stage, lag_tau):
    spec = json.loads((run / 'spec.json').read_text())
    folder = run / f'T{stage}'
    record = json.loads((folder / 'complete.json').read_text())
    pos = np.load(folder / 'positions.npy', mmap_mode='r')
    edges, degrees, labels, components = load_history(folder)
    del edges, degrees, components
    one = 36 // record['stride']
    lag = lag_tau * one
    origins = np.arange(one - 1, len(pos) - lag, one)
    ends = origins + lag
    box = np.sqrt(pos.shape[1])
    tree = cKDTree(pos[0, :spec['pins']] % box, boxsize=box)
    rows = []
    all_rows = []
    for t, end in zip(origins, ends):
        x = np.asarray(pos[t])
        distances = tree.query(x[spec['pins']:] % box)[0]
        near, far = distances < 8 * DIAM, distances > 24 * DIAM
        force, energy = pin_force(x, spec['pins'], record['gamma'], spec['cutoff'], box)
        displacement = np.sum((pos[end, spec['pins']:] - pos[t, spec['pins']:])**2, axis=1) / SCALE
        site_labels = np.asarray(labels[t, spec['pins']:])
        categories = {
            'all': np.ones(len(site_labels), dtype=bool),
            'regular': site_labels == 0,
            'non6': site_labels != 0,
            'isolated': site_labels == 2,
            'bound': site_labels == 4,
            'other': site_labels == 3,
            'single': site_labels == 1,
        }
        for region, mask in [('near', near), ('far', far)]:
            if not mask.any():
                continue
            force_selected = force[mask]
            displacement_selected = displacement[mask]
            if (len(force_selected) > 1 and force_selected.std() > 0 and
                    displacement_selected.std() > 0):
                correlation = float(np.corrcoef(force_selected, displacement_selected)[0, 1])
            else:
                correlation = np.nan
            base = dict(start=spec['start'], seed=spec['seed'], stage=stage,
                        gamma=record['gamma'], tau=lag_tau, region=region,
                        n=int(mask.sum()), force=float(force[mask].mean()),
                        force2=float((force[mask]**2).mean()),
                        pin_energy=float(energy[mask].mean()),
                        msd=float(displacement_selected.mean()),
                        corr_force_msd=correlation)
            for name, category in categories.items():
                selected = mask & category
                base['fraction_' + name] = float(selected.sum() / mask.sum())
                base['msd_' + name] = float(displacement[selected].mean()) if selected.any() else np.nan
                base['force_' + name] = float(force[selected].mean()) if selected.any() else np.nan
                base['contribution_' + name] = float(displacement[selected].sum() / mask.sum())
            rows.append(base)
        # Entry and exit counts use the same pin map and fixed particle IDs.
        next_dist = tree.query(pos[end, spec['pins']:] % box)[0]
        all_rows.append(dict(start=spec['start'], seed=spec['seed'], stage=stage,
                             gamma=record['gamma'], tau=lag_tau,
                             near_start=int(near.sum()), far_start=int(far.sum()),
                             near_end=int((next_dist < 8 * DIAM).sum()),
                             far_end=int((next_dist > 24 * DIAM).sum()),
                             enter_near=int(((next_dist < 8 * DIAM) & ~near).sum()),
                             leave_near=int((near & ~(next_dist < 8 * DIAM)).sum()),
                             enter_far=int(((next_dist > 24 * DIAM) & ~far).sum()),
                             leave_far=int((far & ~(next_dist > 24 * DIAM)).sum())))
    return rows, all_rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--lag', type=int, nargs='+', default=[16, 64])
    args = parser.parse_args()
    records, crossings = [], []
    for run in args.runs:
        for stage, lag in enumerate(args.lag):
            rows, moved = measure(run, stage, lag)
            records.extend(rows)
            crossings.extend(moved)
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / 'force_defects.csv', records)
    write_csv(args.out / 'selection_crossings.csv', crossings)
