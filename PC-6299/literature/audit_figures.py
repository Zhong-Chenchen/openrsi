#!/usr/bin/env python3
"""Audit two RODARE deposits and describe every downloaded plot curve.

Usage: python audit_figures.py /path/to/sources /path/to/output
Requires the 38 figure files and pimc-4982.json, pimc-5025.json together.
The figure-to-physical-quantity map follows the referenced papers' captions.
"""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


def metadata(name):
    if name == '2D_Fig1': return 'mean fermion sign', 'N', 'theta=4'
    if re.fullmatch(r'2D_Fig[29][abcdef]', name):
        states = {'a':'rs=1;theta=4', 'b':'rs=4;theta=4', 'c':'rs=10;theta=4',
                  'd':'rs=1;theta=1', 'e':'rs=4;theta=1', 'f':'rs=10;theta=1'}
        return ('S(q)' if name[6] == '2' else 'chi(q)/(n beta)',
                'q/qF', states[name[-1]])
    if name in ('2D_Fig3a', '2D_Fig3b'):
        return 'S(q)', 'q/qF', 'theta=' + ('4' if name[-1] == 'a' else '1')
    if name == '2D_Fig5': return 'S(q)', 'q/qF', 'rs=10'
    if re.fullmatch(r'2D_Fig6[abc]', name):
        return 'g(r)', 'r/rs', 'theta=4;rs=' + {'a':'0.5','b':'0.2','c':'0.1'}[name[-1]]
    if name == '2D_Fig7': return 'g(r)', 'r/rs', 'rs=10;PIMC N=34'
    if name in ('2D_Fig10a', '2D_Fig10b'):
        return 'chi(q)/(n beta)', 'q/qF', 'theta=' + ('4' if name[-1] == 'a' else '1')
    if name in ('Annalen_Fig2a', 'Annalen_Fig2b'):
        return ('S(q)' if name[-1] == 'a' else 'F(q,beta/2)'), 'q/qF', 'rs=30;theta=0.5;N=14'
    if name == 'Annalen_Fig3': return 'S(q)', 'q/qF', 'rs=0.5;theta=4;N=14'
    if name == 'Annalen_Fig4': return 'F(q,tau)', 'q/qF', 'rs=0.5;theta=4'
    if re.fullmatch(r'Annalen_Fig5[abc]', name):
        return 'F(q,tau)', 'q/qF', 'rs=50;theta=1;tau=' + {'a':'0','b':'beta/10','c':'beta/2'}[name[-1]]
    if name == 'Annalen_Fig6a': return 'mean fermion sign', '1/theta', 'N=34'
    if name == 'Annalen_Fig6b': return 'mean fermion sign', 'rs', 'N=34'
    if name == 'Annalen_Fig7': return 'S(q)', 'q/qF', 'rs=30;PIMC N=34'
    if name == 'Annalen_Fig8': return 'chi(q)/(n beta)', 'q/qF', 'rs=30;PIMC N=34'
    if name == 'Annalen_Fig14a': return 'Delta F=(F(q,0)-F(q,beta/2))/F(q,0)', 'q/qF', 'rs=30'
    if name == 'Annalen_Fig14b': return 'Delta F=(F(q,0)-F(q,beta/2))/F(q,0)', 'q/qF', 'theta=4'
    if re.fullmatch(r'Annalen_Fig16[abc]', name):
        return 'Delta F=(F(q,0)-F(q,beta/2))/F(q,0)', 'q/qF', 'theta=1;rs=' + {'a':'20','b':'30','c':'50'}[name[-1]]
    raise ValueError(name)


def curves(path):
    text = path.read_text()
    pat = r'^# Curve (\d+) of (\d+), (\d+) points\s*\n# Curve title: "(.*?)"'
    matches = list(re.finditer(pat, text, re.M))
    out = []
    for j, m in enumerate(matches):
        i, total, count, title = m.groups()
        end = matches[j + 1].start() if j + 1 < len(matches) else len(text)
        lines = text[m.end():end].splitlines()
        rows = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'): continue
            tokens = line.split()
            rows.append(tuple(map(float, tokens[:-1])))
        assert int(i) == j and int(total) == len(matches)
        assert int(count) == len(rows), (path, i, count, len(rows))
        out.append((i, title, rows))
    assert out, path
    return out


def run(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    record_files = []
    for rec in ('4982', '5025'):
        j = json.loads((source / f'pimc-{rec}.json').read_text())
        for f in j['files']:
            p = source / f['key']
            b = p.read_bytes()
            assert len(b) == f['size']
            assert 'md5:' + hashlib.md5(b).hexdigest() == f['checksum']
            record_files.append({'record':rec, 'name':p.name, 'bytes':len(b),
                                 'md5':hashlib.md5(b).hexdigest(),
                                 'sha256':hashlib.sha256(b).hexdigest(), 'url':f['links']['self']})
    assert len(record_files) == 38
    allcurves = []
    for f in sorted(record_files, key=lambda x:x['name']):
        p = source / f['name']
        quantity, xunit, state = metadata(p.stem)
        for i, title, rows in curves(p):
            low = title.lower()
            method = ('CPIMC' if 'cpimc' in low else
                      next((x for x in ('HNC', 'STLS', 'RPA', 'ideal', 'limit') if x.lower() in low), 'PIMC'))
            allcurves.append({'record':f['record'], 'file':p.name, 'curve':i, 'curve_title':title,
                              'method':method, 'npoints':len(rows), 'quantity':quantity,
                              'x_unit':xunit, 'caption_state':state, '_rows':rows})
    with (dest / 'files.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(record_files[0])); w.writeheader(); w.writerows(record_files)
    with (dest / 'curves.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=[k for k in allcurves[0] if k != '_rows']); w.writeheader()
        w.writerows({k:v for k,v in c.items() if k != '_rows'} for c in allcurves)
    # Only x and y are compared. A match does not imply independent draws or
    # prove common origin. Tolerance covers printed-decimal rounding.
    duplicates = []
    candidates = [c for c in allcurves if c['method'] in ('PIMC','CPIMC') and c['npoints'] >= 20]
    for i, a in enumerate(candidates):
        for b in candidates[i+1:]:
            if len(a['_rows']) != len(b['_rows']): continue
            if a['file'] == b['file']: continue
            ax = [r[0] for r in a['_rows']]; bx = [r[0] for r in b['_rows']]
            ay = [r[1] for r in a['_rows']]; by = [r[1] for r in b['_rows']]
            dx = max(abs(x-y) for x,y in zip(ax,bx))
            dy = max(abs(x-y) for x,y in zip(ay,by))
            if dx <= 1e-5 and dy <= 1e-5:
                duplicates.append({'file1':a['file'], 'curve1':a['curve'], 'title1':a['curve_title'],
                                   'file2':b['file'], 'curve2':b['curve'], 'title2':b['curve_title'],
                                   'npoints':len(ax), 'max_dx':dx, 'max_dy':dy})
    with (dest / 'near_duplicates.csv').open('w', newline='') as f:
        cols = ['file1','curve1','title1','file2','curve2','title2','npoints','max_dx','max_dy']
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(duplicates)
    print(f'{len(record_files)} files verified; {len(allcurves)} curves; {len(duplicates)} duplicate curve pairs')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('source', type=Path); ap.add_argument('dest', type=Path)
    args = ap.parse_args(); run(args.source, args.dest)
