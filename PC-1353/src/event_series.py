"""Reproduce circuit-validated event budgets for matched disorder layouts."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np

from assess import write_csv
from disorder import LAGS, SEEDS, grouped, read_rows
import event_motion
from mc import ROOT
from simulate import write_json


SOURCES = ('event_series.py', 'event_motion.py', 'events.py', 'history.py',
           'circuits.py', 'topology.py', 'joint.py', 'mc.py', 'assess.py',
           'disorder.py', 'simulate.py')
FIELDS = ('per_tau_near', 'per_tau_far', 'per_tau_diff', 'fraction_near',
          'fraction_far', 'fraction_diff', 'raw_near', 'raw_far', 'raw_diff',
          'centered_near', 'centered_far', 'centered_diff', 'other_diff',
          'shifted_diff', 'synchronous_diff')


def digest(path):
    hasher = sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def sample(run, stage, out):
    started = time.monotonic()
    folder = run / f'T{stage}'
    destination = out / 'layouts' / f'{run.name}-T{stage}'
    destination.mkdir(parents=True, exist_ok=True)
    record = json.loads((folder / 'complete.json').read_text())
    pos = np.load(folder / 'positions.npy', mmap_mode='r')
    trajectory = sha256(memoryview(pos).cast('B')).hexdigest()
    if trajectory != record['frame_data_sha256']:
        raise ValueError(f'Trajectory digest mismatch for {folder}')
    signature = dict(trajectory=trajectory,
                     triangulation=digest(folder / 'triangulation.npz'),
                     analysis={name: digest(ROOT / 'src' / name) for name in SOURCES})
    marker = destination / 'signature.json'
    if marker.exists():
        if json.loads(marker.read_text()) != signature:
            raise ValueError(f'Stale analysis in {destination}')
    else:
        # The original writer receives the trajectory directory. Route the
        # detailed event table to the analysis directory without changing input.
        original_write = event_motion.write_events
        event_motion.write_events = lambda _folder, events: original_write(destination, events)
        try:
            counts, footprints = event_motion.analyze(folder, LAGS[stage])
        finally:
            event_motion.write_events = original_write
        write_csv(destination / 'counts.csv', [counts])
        write_csv(destination / 'footprints.csv', footprints)
        write_json(marker, signature)
    counts = read_rows(destination / 'counts.csv')
    footprints = read_rows(destination / 'footprints.csv')
    return counts, footprints, time.monotonic() - started


def report(counts, footprints, out, seeds):
    keys = ('stage', 'gamma', 'tau')
    count_fields = list(counts[0])[5:]
    write_csv(out / 'counts.csv', counts)
    write_csv(out / 'footprints.csv', footprints)
    write_csv(out / 'counts_summary.csv', grouped(counts, keys, count_fields, expected=seeds))
    write_csv(out / 'footprints_summary.csv',
              grouped(footprints, keys + ('event',), FIELDS, expected=seeds))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=Path, default=ROOT / '.private/runs/series')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--start', choices=('offsite', 'lattice'), nargs='+',
                        default=('offsite', 'lattice'))
    parser.add_argument('--stage', choices=tuple(LAGS), type=int, nargs='+', default=(0, 1))
    parser.add_argument('--first', type=int, default=SEEDS[0])
    parser.add_argument('--count', type=int, default=len(SEEDS))
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    seeds = tuple(range(args.first, args.first + args.count))
    if args.workers < 1 or args.count < 2:
        parser.error('Require at least one worker and two layouts')
    args.out.mkdir(parents=True, exist_ok=True)
    tasks = [(args.runs / f'{start}-{seed}', stage, args.out)
             for stage in args.stage for seed in seeds for start in args.start]
    counts, footprints = [], []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        jobs = {executor.submit(sample, *task): task for task in tasks}
        for future in as_completed(jobs):
            run, stage, _ = jobs[future]
            c, f, seconds = future.result()
            counts.extend(c)
            footprints.extend(f)
            print(f'{run.name} T{stage} {seconds:.1f}s birth={c[0]["birth"]} '
                  f'split={c[0]["split"]} wide={c[0]["split_wide"]} '
                  f'excess={f[0]["excess"]}', flush=True)
    report(counts, footprints, args.out, seeds)


if __name__ == '__main__':
    main()
