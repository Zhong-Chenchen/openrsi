"""Direct and extended footprint of sampled topological transitions in MSD windows."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from assess import write_csv
from events import BOND, extract
from history import load_history
from joint import SCALE, hits, windows
from mc import DIAM, periodic


def event_masks(events, exchanged, pos, one):
    """Mark participants by identity on the frame at which a transition is seen."""
    names = ('birth', 'death', 'split', 'join', 'glide', 'split_short', 'split_tau',
             'split_wide', 'split_halo', 'wide_halo', 'unbinding_or_birth')
    mask = {name: np.zeros_like(exchanged) for name in names}
    mask['any_change'] = exchanged
    after = {name: 0 for name in mask}
    after['split_short'] = one//3
    for key in ('split_tau', 'split_wide', 'wide_halo'):
        after[key] = one
    box = np.sqrt(pos.shape[1])
    for event in events:
        t, ids = event.frame, list(event.ids)
        mask[event.name][t, ids] = True
        if event.name in ('birth', 'split'):
            mask['unbinding_or_birth'][t, ids] = True
        if event.name != 'split':
            continue
        if event.span >= one//3:
            mask['split_short'][t, ids] = True
        delta = periodic(pos[t, :, None] - pos[t, ids][None, :], box)
        halo = np.min(np.einsum('ijk,ijk->ij', delta, delta), axis=1) < (2*BOND)**2
        mask['split_halo'][t] |= halo
        if event.span >= one:
            mask['split_tau'][t, ids] = True
            if event.max_gap >= 3:
                mask['split_wide'][t, ids] = True
                mask['wide_halo'][t] |= halo
    return mask, after


def transitions(events, one):
    deaths = {(event.frame, event.ids) for event in events if event.name == 'death'}
    extra = dict(birth_undo_next=sum(e.name == 'birth' and (e.frame+1, e.ids) in deaths
                                     for e in events))
    for name in ('split', 'join'):
        family = [e for e in events if e.name == name]
        extra[name+'_short'] = sum(e.span >= one//3 for e in family)
        extra[name+'_tau'] = sum(e.span >= one for e in family)
        extra[name+'_wide'] = sum(e.span >= one and e.max_gap >= 3 for e in family)
        extra[name+'_edge'] = sum(e.censored and e.span < one for e in family)
    return extra


def write_events(folder, events):
    dest = folder/'events.csv'
    pending = dest.with_suffix('.part')
    with pending.open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['frame', 'event', 'participants', 'cores', 'span_steps',
                         'max_gap_b', 'censored'])
        for e in events:
            writer.writerow([e.frame, e.name, ' '.join(map(str, e.ids)), e.daughters,
                             e.span, f'{e.max_gap:.10g}', int(e.censored)])
    pending.replace(dest)


def analyze(folder, lag):
    pos, t, f, groups, meta = windows(folder, lag)
    one = int(t[1]-t[0])
    if len(pos) % 2 or one % 3:
        raise ValueError('Expected half-record shift and one-third-time persistence grid')
    counts, events, exchanged = extract(pos, load_history(folder), limit=one)
    write_events(folder, events)
    census = dict(meta, **counts, **transitions(events, one))
    mask, after = event_masks(events, exchanged, pos, one)
    z = np.sum((pos[f] - pos[t])**2, axis=2)/SCALE
    ref = z[groups['far']].mean()
    excess = z[groups['near']].mean() - ref
    # Incidence denominator covers all recorded intervals with known previous frame.
    pins = json.loads((folder.parent/'spec.json').read_text())['pins']
    from scipy.spatial import cKDTree
    box = np.sqrt(pos.shape[1])
    tree = cKDTree(pos[0, :pins] % box, boxsize=box)
    dist = tree.query(pos[:-1, pins:] % box)[0]
    risk = {'near': dist < 8*DIAM, 'far': dist > 24*DIAM}
    rows = []
    for name, marked in mask.items():
        real = hits(marked, t, f-after[name], include_start=False)
        shifted = hits(np.roll(marked, len(marked)//2, axis=0), t, f-after[name],
                       include_start=False)
        row = dict(meta, event=name, excess=excess)
        for region, band in groups.items():
            total = int(band.sum())
            selected = band & real
            row['risk_'+region] = int(risk[region].sum())
            row['incidence_'+region] = int((risk[region] & marked[1:, pins:]).sum())
            row['per_tau_'+region] = one*row['incidence_'+region]/row['risk_'+region]
            row['n_'+region] = int(selected.sum())
            row['total_'+region] = total
            row['fraction_'+region] = selected.sum()/total
            row['raw_'+region] = z[selected].sum()/total
            row['centered_'+region] = (z[selected]-ref).sum()/total
            row['shifted_'+region] = (z[band & shifted]-ref).sum()/total
            row['other_'+region] = (z[band & ~real]-ref).sum()/total
        for col in ('per_tau', 'fraction', 'raw', 'centered', 'shifted', 'other'):
            row[col+'_diff'] = row[col+'_near'] - row[col+'_far']
        row['synchronous_diff'] = row['centered_diff'] - row['shifted_diff']
        if abs(row['centered_diff']+row['other_diff']-excess) > 1e-11:
            raise ArithmeticError('Event and complement do not close')
        rows.append(row)
    return census, rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    censuses, budgets = [], []
    for folder in args.folders:
        gamma = json.loads((folder/'complete.json').read_text())['gamma']
        census, rows = analyze(folder, 64 if gamma == 70 else 16)
        censuses.append(census)
        budgets.extend(rows)
        print(folder, 'births', census['birth'], 'splits', census['split'],
              'sustained', census['split_tau'], 'wide', census['split_wide'], flush=True)
    write_csv(args.out/'events.csv', censuses)
    write_csv(args.out/'footprints.csv', budgets)
