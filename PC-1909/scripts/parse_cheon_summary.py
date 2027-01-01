from pathlib import Path
import statistics
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def parse(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        parts = [x.strip() for x in line.split(', ')]
        if len(parts) < 9:
            print('BAD', path, line)
            continue
        job, msg, energy, sg0, sg1, vol0, vol1, nfu, steps = parts[:9]
        status = 'converged'
        if msg == 'error':
            status = 'job_error'
        elif 'Electronic convergence reached: False' in msg:
            status = 'electronic_fail'
        elif 'Ionic convergence reached: False' in msg:
            status = 'ionic_fail'
        elif msg.startswith('XML is malformed') and energy == 'None':
            status = 'electronic_or_parse_fail'
        elif energy == 'None':
            status = 'parse_fail'
        elif msg:
            status = 'warning_finite_energy'
        def f(x):
            try:
                return float(x) if x != 'None' else None
            except ValueError:
                return None
        def i(x):
            try:
                return int(float(x)) if x != 'None' else None
            except ValueError:
                return None
        rows.append({
            'job': job, 'msg': msg, 'status': status, 'energy': energy,
            'vol0': f(vol0), 'vol1': f(vol1), 'nfu': f(nfu), 'steps': i(steps),
        })
    return rows


for path in sorted((ROOT / 'sources/raw').glob('*_summary.txt')):
    rows = parse(path)
    counts = Counter(r['status'] for r in rows)
    print()
    print(path.name, 'N=', len(rows), 'counts=', dict(counts))
    for status in ['converged', 'electronic_fail', 'ionic_fail',
                   'job_error', 'electronic_or_parse_fail', 'parse_fail',
                   'warning_finite_energy']:
        rr = [r for r in rows if r['status'] == status]
        if not rr:
            continue
        out = {'n': len(rr)}
        for key in ['vol0', 'vol1', 'nfu', 'steps']:
            vals = [r[key] for r in rr if r[key] is not None]
            if vals:
                out[key] = {
                    'mean': statistics.mean(vals),
                    'median': statistics.median(vals),
                    'min': min(vals),
                    'max': max(vals),
                }
        print(status, out)
