#!/usr/bin/env python3
"""Create or verify an inventory of retained, non-temporary package files."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
MANIFEST=ROOT/'submission/data_manifest.json'


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def candidates():
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if (not p.is_file() or '.git' in rel.parts or 'verification' in rel.parts
                or rel.as_posix() in ('data/log_area/1909.05589.pdf',
                                     'data/log_area/1909.05589.txt')
                or '__pycache__' in rel.parts or p.suffix=='.pyc' or p==MANIFEST):
            continue
        yield p,rel.as_posix()


def create():
    entries=[{'path':rel,'sha256':sha(p),'bytes':p.stat().st_size}
             for p,rel in candidates()]
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),
       'ignored_temporary_items':['.git/','__pycache__/','*.pyc','verification/',
                                  'data/log_area/1909.05589.pdf (local source)',
                                  'data/log_area/1909.05589.txt (local source)',
                                  'submission/data_manifest.json (self-reference)'],
       'files':entries}
    MANIFEST.write_text(json.dumps(d,indent=2)+chr(10))
    print(json.dumps({'generated_utc':d['generated_utc'],'files':len(entries),
                      'manifest':'submission/data_manifest.json'}))


def verify(allow_missing):
    d=json.loads(MANIFEST.read_text())
    errors=[]; omitted=[]
    for entry in d['files']:
        path=ROOT/entry['path']
        if not path.exists() and entry['path'] in allow_missing:
            omitted.append(entry['path']); continue
        if not path.is_file() or path.stat().st_size!=entry['bytes'] or sha(path)!=entry['sha256']:
            errors.append(entry['path'])
    print(json.dumps({'manifest_files':len(d['files']),'allowed_missing':omitted,
                      'errors':errors,'result':'pass' if not errors else 'fail'}))
    if errors: raise SystemExit(1)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--verify',action='store_true')
    p.add_argument('--allow-missing',action='append',default=[])
    args=p.parse_args()
    verify(set(args.allow_missing)) if args.verify else create()
