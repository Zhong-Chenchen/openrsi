#!/usr/bin/env python3
"""Independent scalar audit of the stated three-point feature and published baselines."""
from bisect import bisect_left
from decimal import Decimal as D
from pathlib import Path
from math import sqrt

DATA = Path(__file__).resolve().parent / 'data'

def curve(file, title):
    active = False
    rows = []
    for line in (DATA / file).read_text().splitlines():
        if line.startswith('# Curve title:'):
            active = line.split(':', 1)[1].strip().strip('"') == title
        elif active and line.strip() and not line.startswith('#'):
            rows.append([D(v) for v in line.split()[:-1]])
    if not rows:
        raise ValueError((file, title))
    return rows

def interpolate(rows, x):
    k = bisect_left([r[0] for r in rows], x)
    if k == 0:
        assert x == rows[0][0]
        return rows[0][1]
    left, right = rows[k-1], rows[k]
    return left[1] + (right[1]-left[1])*(x-left[0])/(right[0]-left[0])

for letter, rs in zip('abc', [20, 30, 50]):
    filename = 'Annalen_Fig16%s.txt' % letter
    pts = [r for r in curve(filename, 'PIMC') if 0 < r[0] <= 5]
    for model in ('STLS', 'HNC'):
        theory = curve(filename, model)
        rms = sqrt(sum(float(interpolate(theory, p[0])-p[1])**2 for p in pts)/len(pts))
        print('independent rs=%d %s n=%d RMSE=%.9f' % (rs, model, len(pts), rms))

s = curve('Annalen_Fig5a.txt', 'N=34')
f = curve('Annalen_Fig5c.txt', 'N=34')
d = curve('Annalen_Fig16c.txt', 'PIMC')
assert len(s) == len(f) == len(d)
for target in ('2.57930', '2.61488', '2.71882'):
    x = D(target)
    i = next(i for i, row in enumerate(s) if row[0] == x)
    assert s[i][0] == f[i][0] == d[i][0]
    raw = s[i][1] - f[i][1]
    low = s[i][2] - f[i][3]
    high = s[i][3] - f[i][2]
    normalized = raw/s[i][1]
    assert abs(normalized-d[i][1]) < D('0.000005')
    print('q=%s raw=%s envelope=[%s,%s] normalized=%s deposited=%s' % (x, raw, low, high, normalized, d[i][1]))
    if target == '2.57930':
        left = (low, high, normalized)
    elif target == '2.61488':
        mid = (low, high, normalized)
    else:
        right = (low, high, normalized)
assert left[1] < mid[0] and mid[1] < right[0]
assert mid[2] < left[2] and mid[2] < right[2]
print('PASS conservative marginal endpoint envelopes and normalization identities')
