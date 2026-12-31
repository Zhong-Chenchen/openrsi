"""Checkpointed joint analysis and whole-disorder contrasts for the independent series."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from assess import write_csv
from disorder import LAGS, SEEDS, grouped, read_rows
from event_motion import analyze
from joint import decompose
from mc import ROOT
from simulate import stamp, write_json


def sample(run, stage, destination):
    source = run/f'T{stage}'
    source_hash = json.loads((source/'complete.json').read_text())['frame_data_sha256']
    inputs = ['series_events.py', 'joint.py', 'events.py', 'event_motion.py', 'history.py',
              'circuits.py', 'topology.py']
    signature = {name: sha256((ROOT/'src'/name).read_bytes()).hexdigest() for name in inputs}
    marker = destination/'signature.json'
    if marker.exists():
        info = json.loads(marker.read_text())
        if info != dict(trajectory=source_hash, analysis=signature):
            raise RuntimeError('Stale joint analysis in ' + str(destination))
    else:
        destination.mkdir(parents=True, exist_ok=True)
        census, footprints = analyze(source, LAGS[stage])
        joint = decompose(source, LAGS[stage])
        for row in footprints:
            row['floor'] = row['excess'] - row['raw_near']
            row['outside'] = row['excess'] - row['raw_diff']
            np.testing.assert_allclose(row['excess'], joint[0]['msd_diff'], rtol=0, atol=1e-11)
        for name, rows in [('counts', [census]), ('footprints', footprints), ('joint', joint)]:
            write_csv(destination/(name+'.csv'), rows)
        write_json(marker, dict(trajectory=source_hash, analysis=signature))
        print(stamp(), run.name, stage, 'splits', census['split'], 'wide', census['split_wide'],
              'excess %.5f' % joint[0]['msd_diff'], flush=True)
    return tuple(read_rows(destination/(name+'.csv')) for name in ('counts', 'footprints', 'joint'))


def report(counts, footprints, joint, out):
    out.mkdir(exist_ok=True, parents=True)
    keys = ('stage', 'gamma', 'tau')
    for name, rows, extra, fields in [
            ('counts', counts, (), list(counts[0])[5:]),
            ('footprints', footprints, ('event',),
             ['per_tau_near', 'per_tau_far', 'per_tau_diff', 'fraction_near', 'fraction_far',
              'raw_near', 'raw_far', 'raw_diff', 'centered_diff', 'other_diff', 'shifted_diff',
              'synchronous_diff', 'floor', 'outside']),
            ('joint', joint, ('partition', 'subset'),
             ['p_near', 'p_far', 'msd_diff', 'centered_diff', 'cage2_diff', 'collective2_diff',
              'cross_diff', 'D2min_diff', 'shear2_diff', 'dilation2_diff'])]:
        write_csv(out/(name+'.csv'), rows)
        write_csv(out/(name+'_summary.csv'), grouped(rows, keys+extra, fields))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=Path, default=ROOT/'.private/runs/series')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--start', choices=('offsite', 'lattice'), nargs='+',
                        default=['offsite', 'lattice'])
    args = parser.parse_args()
    counts, footprints, joint = [], [], []
    for start in args.start:
        for seed in SEEDS:
            run = args.runs/f'{start}-{seed}'
            for stage in LAGS:
                c, f, j = sample(run, stage, run/f'T{stage}'/'analysis')
                counts.extend(c)
                footprints.extend(f)
                joint.extend(j)
    report(counts, footprints, joint, args.out)
