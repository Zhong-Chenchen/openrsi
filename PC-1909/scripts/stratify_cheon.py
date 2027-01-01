from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    out = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split(', ')]
        if len(p) < 9:
            continue
        job, msg, energy, sg0, sg1, vol0, vol1, nfu, steps = p[:9]
        def num(x):
            try:
                return float(x) if x != 'None' else None
            except ValueError:
                return None
        status = 'converged'
        if 'Ionic convergence reached: False' in msg:
            status = 'ionic_censored'
        elif 'Electronic convergence reached: False' in msg:
            status = 'electronic_false'
        elif msg == 'error':
            status = 'job_error'
        elif energy == 'None':
            status = 'unknown_parse'
        elif msg:
            status = 'warning_finite_energy'
        v0 = num(vol0)
        nf = num(nfu)
        out.append({'job': job, 'status': status, 'vol0': v0, 'nfu': nf,
                    'vpfu': v0 / nf if v0 is not None and nf not in (None, 0) else None})
    return out


def report(path):
    data = rows(path)
    print()
    print(path, 'rows', len(data))
    by_nfu = defaultdict(list)
    for r in data:
        if r['nfu'] is not None:
            by_nfu[r['nfu']].append(r)
    print('nfu, total, conv, ionic, electronic_false, warning_finite_energy, unknown_or_error, known_failure_rate')
    for nfu in sorted(by_nfu):
        g = by_nfu[nfu]
        conv = sum(r['status'] == 'converged' for r in g)
        ion = sum(r['status'] == 'ionic_censored' for r in g)
        ele = sum(r['status'] == 'electronic_false' for r in g)
        warning = sum(r['status'] == 'warning_finite_energy' for r in g)
        known = conv + ion + ele
        rate = (ion + ele) / known if known else None
        print(nfu, len(g), conv, ion, ele, warning, len(g) - known - warning, rate)
    print('vpfu quantiles and status rates')
    vals = sorted(r['vpfu'] for r in data if r['vpfu'] is not None)
    if vals:
        qs = [vals[int((len(vals) - 1) * q)] for q in (0.1, 0.25, 0.5, 0.75, 0.9)]
        print('quantiles', qs)
        edges = [0, 20, 30, 40, 50, 60, 80, 100, float('inf')]
        for lo, hi in zip(edges, edges[1:]):
            g = [r for r in data if r['vpfu'] is not None and lo <= r['vpfu'] < hi]
            if not g:
                continue
            conv = sum(r['status'] == 'converged' for r in g)
            ion = sum(r['status'] == 'ionic_censored' for r in g)
            ele = sum(r['status'] == 'electronic_false' for r in g)
            warning = sum(r['status'] == 'warning_finite_energy' for r in g)
            known = conv + ion + ele
            print((lo, hi), 'n=', len(g), 'conv=', conv, 'ion=', ion, 'ele=', ele,
                  'warning=', warning, 'unknown=', len(g) - known - warning,
                  'known_failure_rate=', (ion + ele) / known if known else None)


for filename in sorted((ROOT / 'sources/raw').glob('*_summary.txt')):
    report(str(filename))
