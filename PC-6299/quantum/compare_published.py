#!/usr/bin/env python3
"""Reproduce matched-point errors of published quantum dielectric curves."""
import argparse
import bisect
import csv
import math
import re
from pathlib import Path


def curves(path):
    out = []
    current = None
    for line in path.read_text().splitlines():
        if line.startswith('# Curve ') and ' of ' in line:
            current = {'points': []}
            out.append(current)
        elif line.startswith('# Curve title:'):
            current['title'] = line.split(':', 1)[1].strip().strip('\"')
        elif line.strip() and not line.startswith('#'):
            fields = line.split()
            current['points'].append(tuple(map(float, fields[:-1])))
    return out


def lininterp(points, x):
    xs = [p[0] for p in points]
    j = bisect.bisect_left(xs, x)
    if j == 0:
        if x != xs[0]:
            raise ValueError('outside curve grid')
        return points[0][1]
    if j == len(xs):
        raise ValueError('outside curve grid')
    xa, ya = points[j-1][:2]
    xb, yb = points[j][:2]
    return ya + (yb-ya)*(x-xa)/(xb-xa)


def evaluate(data, model):
    p = [x for x in data if 0 < x[0] <= 6]
    e = [lininterp(model, x[0]) - x[1] for x in p]
    return len(p), sum(abs(v) for v in e)/len(e), math.sqrt(sum(v*v for v in e)/len(e)), sum(e)/len(e), max(abs(v) for v in e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input-dir', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    states = [(1,4),(4,4),(10,4),(1,1),(4,1),(10,1)]
    rows = []
    for label, (rs, theta) in zip('abcdef', states):
        cs = curves(args.input_dir / ('2D_Fig2' + label + '.txt'))
        bytitle = {c['title']: c['points'] for c in cs}
        for name, points in bytitle.items():
            if not name.startswith('N='):
                continue
            for method in ('HNC', 'STLS', 'RPA'):
                rows.append(('4982/Fig2'+label,rs,theta,name,method,*evaluate(points,bytitle[method])))
    cs = curves(args.input_dir / 'Annalen_Fig7.txt')
    bytitle = {c['title']: c['points'] for c in cs}
    for theta in ('16','8','4','2','1','0.5'):
        pointtitle = '{/Symbol Q}='+theta
        modeltitle = 'HNC, '+pointtitle
        rows.append(('5025/Fig7',30,theta,'N=34','HNC',*evaluate(bytitle[pointtitle],bytitle[modeltitle])))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('figure','rs','theta','particle_count','method','points_q_le_6','mae','rmse','signed_model_minus_pimc','max_abs'))
        for row in rows:
            w.writerow([f'{x:.9g}' if isinstance(x,float) else x for x in row])
    print('published curve comparison rows:', len(rows))
    print('q range: 0 < q/q_F <= 6; linear interpolation of published 201-point curves')
    print('output:', args.output)


if __name__ == '__main__':
    main()
