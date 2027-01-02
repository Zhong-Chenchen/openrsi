#!/usr/bin/env python3
"""Audit published figure tables. No dielectric closure is fitted."""
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent

def read_curves(name):
    path = ROOT / 'data' / name
    result = {}
    current = None
    for line in path.read_text().splitlines():
        if line.startswith('# Curve title:'):
            current = line.split(':', 1)[1].strip().strip('"')
            if current in result:
                raise ValueError('duplicate title ' + current)
            result[current] = []
        elif line.strip() and not line.startswith('#'):
            fields = line.split()
            result[current].append([float(v) for v in fields[:-1]])
    return {key: np.array(value) for key, value in result.items()}

def main():
    manifest = {x['name']: x for x in json.loads((ROOT / 'manifest.json').read_text())}
    for p in sorted((ROOT / 'data').glob('*.txt')):
        entry = manifest[p.name]
        assert p.stat().st_size == entry['size']
        assert hashlib.sha256(p.read_bytes()).hexdigest() == entry['sha256']
        print('SHA256 OK', p.name, entry['sha256'])
    for letter, rs in zip('abc', (20, 30, 50)):
        curves = read_curves('Annalen_Fig16' + letter + '.txt')
        p = curves['PIMC']
        mask = (p[:, 0] > 0) & (p[:, 0] <= 5)
        print('\nFIG16 rs=%s theta=1 PIMC rows=%d in range (0,5]=%d' % (rs, len(p), mask.sum()))
        for name in ('STLS', 'HNC'):
            model = curves[name]
            q = p[mask, 0]
            assert q.min() >= model[:, 0].min() and q.max() <= model[:, 0].max()
            residual = np.interp(q, model[:, 0], model[:, 1]) - p[mask, 1]
            print('%s normalized decay RMSE %.9f MAE %.9f mean %.9f' % (name, np.sqrt(np.mean(residual**2)), np.mean(abs(residual)), np.mean(residual)))
        region = (p[:, 0] >= 2) & (p[:, 0] <= 3.2)
        idx = np.where(region)[0][np.argmin(p[region, 1])]
        print('PIMC discrete normalized minimum q %.6f D %.6f' % tuple(p[idx, :2]))
    fig7 = read_curves('Annalen_Fig7.txt')
    fig16 = read_curves('Annalen_Fig16b.txt')
    s30 = fig7['{/Symbol Q}=1']
    p30 = fig16['PIMC']
    assert len(s30) == len(p30)
    dx30 = np.max(abs(s30[:, 0]-p30[:, 0]))
    assert dx30 < 0.0001
    raw30 = s30[:, 1]*p30[:, 1]
    region30 = (s30[:, 0] >= 2) & (s30[:, 0] <= 3.2)
    print('\nFIG7+FIG16 rs=30 theta=1 N=34 max q rounding mismatch %.8f' % dx30)
    for ix in np.where(region30)[0]:
        print('  q=%8.5f S=%8.6f normalized=%8.6f S-F=%8.6f' % (s30[ix,0], s30[ix,1], p30[ix,1], raw30[ix]))
    a, c = read_curves('Annalen_Fig5a.txt'), read_curves('Annalen_Fig5c.txt')
    for n in (14, 34, 70):
        s, f = a['N=%d' % n], c['N=%d' % n]
        assert len(s) == len(f)
        dx = np.max(abs(s[:, 0] - f[:, 0]))
        assert dx < 0.0001
        d = s[:, 1] - f[:, 1]
        region = (s[:, 0] >= 2) & (s[:, 0] <= 3.2)
        index = np.where(region)[0][np.argmin(d[region])]
        normidx = np.where(region)[0][np.argmin((d/s[:, 1])[region])]
        print('\nFIG5 rs=50 theta=1 N=%d rows=%d max grid mismatch %.8f' % (n, len(s), dx))
        print('unnormalized window minimum q %.6f S-F %.6f S %.6f F %.6f' % (s[index, 0], d[index], s[index, 1], f[index, 1]))
        print('normalized window minimum q %.6f (S-F)/S %.6f' % (s[normidx, 0], (d/s[:, 1])[normidx]))
        if n == 34:
            p = read_curves('Annalen_Fig16c.txt')['PIMC']
            assert len(p) == len(s)
            print('Fig16c compared to Fig5a/5c max grid mismatch %.8f max ratio difference %.8f' % (np.max(abs(p[:, 0]-s[:, 0])), np.max(abs(p[:, 1]-d/s[:, 1]))))
            for ix in np.where(region)[0]:
                print('  q=%8.5f S=%8.6f Fmid=%8.6f S-F=%8.6f normalized=%8.6f' % (s[ix,0], s[ix,1], f[ix,1], d[ix], d[ix]/s[ix,1]))

if __name__ == '__main__':
    main()
