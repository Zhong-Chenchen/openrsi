"""Calculate label-preserving deformation, energy and force diagnostics from the raw archives."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

from acquire import HERE, PREV, EVENTS, inventory, raw_path, read_arm

ARMS = {arm: read_arm(arm) for arm in ('default', 'p')}
NAMES = ['atoms', 'cell', 'volume', 'energy', 'forces']
CACHE = Path('sources/raw/paired-cache')


def rolling(v):
    # The previous protocol compares both lag statistics on the last 98 indices.
    if len(v) < 100:
        return None
    def moving(x, w):
        cs = np.r_[0., x.cumsum()]
        return (cs[w:] - cs[:-w]) / w
    a = moving(abs(np.diff(v)[1:]), 98)
    b = moving(abs(v[2:] - v[:-2]), 98)
    hit = np.flatnonzero((a >= .001 * moving(v, 100)) & (b <= .25 * a))
    return int(hit[0]+100) if hit.size else None


def decode(path, key, arm, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    obj = json.loads(raw)
    structure = obj['structure']
    n = int(ARMS[arm][key][8])
    assert n == len(structure) == len(obj['forces']) == len(obj['stress']) == len(obj['e_fr_energy'])
    lattice = np.array([r['lattice']['matrix'] for r in structure], dtype=float)
    v = np.array([r['lattice']['volume'] for r in structure])
    np.testing.assert_allclose(abs(np.linalg.det(lattice)), v, rtol=1e-10)
    x = np.array([[a['abc'] for a in r['sites']] for r in structure], dtype=float)
    species = [s['species'] for s in structure[0]['sites']]
    assert all([s['species'] for s in r['sites']] == species for r in structure)
    energy = np.array(obj['e_fr_energy']) / len(species)
    force = np.array(obj['forces'])
    assert x.shape == force.shape == (n, len(species), 3)
    assert all(np.isfinite(arr).all() for arr in [v, lattice, x, energy, force]) and (v > 0).all()
    return dict(n=n, species=species, x=x, cell=lattice, v=v, energy=energy, f=force)


def norm(x):
    return np.linalg.norm(x, axis=(-2, -1))


def wrapped(x):
    return x - np.rint(x)


def mismatch(a, b, ia, ib):
    cell = a['cell'][0]
    natoms = len(a['species'])
    dx = wrapped(a['x'][ia]-b['x'][ib]) @ cell
    return dict(atoms=norm(dx)/np.sqrt(natoms), cell=norm(a['cell'][ia]-b['cell'][ib])/norm(cell),
                volume=abs(np.log(a['v'][ia]/b['v'][ib])), energy=abs(a['energy'][ia]-b['energy'][ib]),
                forces=norm(a['f'][ia]-b['f'][ib])/np.sqrt(natoms))


def measure(a, b):
    if a['species'] != b['species']:
        return dict(match=0, reason='species')
    r = dict(sites=len(a['species']), first_cell=abs(a['cell'][0]-b['cell'][0]).max(),
             first_fraction=abs(wrapped(a['x'][0]-b['x'][0])).max(),
             first_force=abs(a['f'][0]-b['f'][0]).max(), first_energy=abs(a['energy'][0]-b['energy'][0]))
    r['match'] = int(max(r['first_cell'], r['first_fraction']) <= 1e-6)
    if not r['match']:
        return r
    if min(a['n'], b['n']) > 1:
        for name in ['cell', 'x']:
            ad = a[name][1] - a[name][0]
            bd = b[name][1] - b[name][0]
            if name == 'x':
                ad = wrapped(ad) @ a['cell'][0]
                bd = wrapped(bd) @ a['cell'][0]
            if norm(ad) > 1e-10:
                r['first_ratio_'+name] = norm(bd)/norm(ad)
                r['first_defect_'+name] = norm(bd-2*ad)/norm(ad)
    last = min(b['n']-1, (a['n']-1)//2)
    r['shared_updates'] = last
    if last:
        t = np.arange(1, last+1)
        for mode, ia in (('twice', 2*t), ('equal', t)):
            d = mismatch(a, b, ia, t)
            for k in NAMES:
                r['whole_'+mode+'_'+k] = d[k].mean()
                r['last_'+mode+'_'+k] = d[k][-1]
                if last >= 50:
                    r['early_'+mode+'_'+k] = d[k][:50].mean()
            flag = d['atoms'] > .1
            if last >= 10:
                run = np.convolve(flag.astype(int), np.ones(10, dtype=int), 'valid') == 10
                r['branch_'+mode] = int(np.flatnonzero(run)[0]+1) if run.any() else None
                r['tail_'+mode] = int(run[-1])
    for k, val in mismatch(a, b, -1, -1).items():
        r['end_'+k] = val
    if b['n'] >= 1000:
        for k, val in mismatch(b, b, 999, -1).items():
            r['after1000_'+k] = val
        for k, val in mismatch(a, b, -1, 999).items():
            r['cap1000_'+k] = val
    return r


def work(job):
    r, checksums, algorithm = job
    key = r['identifier']
    where = CACHE / f'{key}.json'
    if where.exists():
        prior = json.loads(where.read_text())
        if prior['signature'] == algorithm and prior['checksums'] == checksums:
            return prior['record']
    result = {k: r[k] for k in ['identifier', 'default', 'p', 'prior', 'paired', 'policy']}
    paths = {}
    for arm in checksums:
        path = raw_path(r, arm)
        series = decode(path, key, arm, checksums[arm])
        paths[arm] = series
        result[arm+'_hash'] = checksums[arm]
        result[arm+'_n'] = series['n']
        result[arm+'_detection'] = rolling(series['v'])
    if len(paths) == 2:
        result.update(measure(paths['default'], paths['p']))
    info = dict(record=result, signature=algorithm, checksums=checksums)
    tmp = where.with_suffix('.tmp')
    tmp.write_text(json.dumps(info, allow_nan=False) + '\n')
    tmp.replace(where)
    return result


def collect():
    items = {}
    for path in (PREV/'fetch_events.jsonl', EVENTS):
        for line in path.read_text().splitlines():
            event = json.loads(line)
            if event['event'] in ('verified', 'verified_existing'):
                key = event['id'], event['arm']
                assert items.setdefault(key, event['sha256']) == event['sha256']
    return items


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--workers', type=int, default=3)
    cli.add_argument('--phase', choices=['original', 'recoveries', 'partial', 'full'], default='full')
    args = cli.parse_args()
    CACHE.mkdir(exist_ok=True)
    checks = collect()
    jobs = []
    algorithm = sha256(Path(__file__).read_bytes()).hexdigest()
    for row in inventory():
        if args.phase == 'original' and not row['prior']:
            continue
        if args.phase == 'recoveries' and row['default'] != 'ionic_limit' and not row['prior']:
            continue
        needed = ['p', 'default'] if row['paired'] else (['p'] if row['policy'] else [])
        keys = {a: checks[row['identifier'], a] for a in needed if (row['identifier'], a) in checks}
        if len(keys) < len(needed):
            if args.phase == 'partial':
                continue
            raise RuntimeError(f"Missing {row['identifier']} {set(needed)-set(keys)}")
        jobs.append((row, keys, algorithm))
    print('stage', args.phase, 'records', len(jobs), 'algorithm', algorithm, flush=True)
    records = []
    with ProcessPoolExecutor(args.workers) as workers:
        for nr, result in enumerate(workers.map(work, jobs), 1):
            records.append(result)
            if nr % 50 == 0:
                print('processed', nr, flush=True)
    fields = list(dict.fromkeys(k for r in records for k in r))
    path = HERE / (args.phase + '.csv')
    with path.open('w', newline='') as f:
        out = csv.DictWriter(f, fields, lineterminator='\n')
        out.writeheader()
        out.writerows(records)
    print(path.name, sha256(path.read_bytes()).hexdigest(), 'verified starts',
          sum(r.get('match', 0) for r in records), 'p windows',
          sum(bool(r.get('p_detection')) for r in records))


if __name__ == '__main__':
    main()
