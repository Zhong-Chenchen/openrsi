"""Count intersections directly, plus an optional check against the source OQMD CSV."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

from check_hull import ROOT, load
from score import write


def joined():
    def index(name):
        records = load(ROOT/name)
        out = {(r['dataset'],r['id']):r for r in records}
        assert len(out)==len(records)==332
        return out
    h = index('hull/cases.csv')
    t = index('hull/ties.csv')
    m = index('mixture/cases.csv')
    assert h.keys()==t.keys()==m.keys()
    rows = []
    for key,r in m.items():
        if r['side']!='high' or not r['reference_error_20000']:
            continue
        s = h[key]
        a = t[key]
        assert s['side']==a['side']=='high'
        assert s['formula']==r['formula']
        y = float(r['y'])
        def values(record,name):
            return [float(record[f'{name}_{n}']) for n in (20000,55000)]
        site = [max(float(a['lower'+size])-y,y-float(a['upper'+size]),0.) for size in ('20','55')]
        loss = max(values(r,'loss'))
        assert loss==max(abs(pred-y) for pred in values(s,'mean_pred'))
        limits = dict(loss=loss,seed_loss=max(values(s,'max_seed_loss')),
                      min_reference=min(values(r,'reference_error')),
                      min_train_pred=min(values(r,'network_error')),
                      lower_margin=min(values(r,'margin')),min_site=min(site),
                      max_order4=max(values(s,'order4_radius_loss')),exposure=int(s['exposure']))
        hit = loss<.1
        ref = hit and limits['min_reference']>=.1
        net = ref and limits['min_train_pred']>=.1
        separated = net and limits['lower_margin']>1.e-4
        local = separated and limits['min_site']>=.1
        complete = (local and limits['seed_loss']<.1 and limits['exposure'] and limits['max_order4']<.1)
        row = dict(dataset=key[0],id=key[1],formula=r['formula'],**limits,hit=int(hit),
                   reference=int(ref),network=int(net),hidden=int(separated),site=int(local),
                   all_seed_ref=int(ref and limits['seed_loss']<.1),complete=int(complete))
        rows.append(row)
    for dataset in ('OQ','MP','U5'):
        group = [r for r in rows if r['dataset']==dataset]
        print(dataset,len(group),{k:sum(r[k] for r in group) for k in
              ('hit','reference','network','hidden','site','all_seed_ref','complete')})
        print('distinct excluded formulas',len({r['formula'] for r in group if r['reference']}))
    print('all conditions',[(r['id'],r['formula']) for r in rows if r['complete']])
    write('mixture/joint.csv',rows)


def source(path):
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):
            h.update(block)
    assert h.hexdigest()=='1b27be26250a2ed4b812a150b4d6a97cfd41401624c25a1b8da7f976ef7a0a30'
    test = load(Path('evidence/oqmd/coverage-full.csv'))
    outcomes = load(ROOT/'outcomes.csv')
    expected = {}
    for a,b in zip(test,outcomes,strict=True):
        assert a['row']==b['row']
        expected[int(a['row'])] = (int(a['id']), float(b['e_form']),int(a['sites']))
    check = {int(r['id']) for r in load(ROOT/'mixture/joint.csv')
             if r['dataset']=='OQ' and r['reference']=='1'}
    assert len(check)==20
    sources = {}
    for draw in (93254,93255,93256):
        if draw==93254:
            with np.load(ROOT/'mixture/OQ-55000.npz') as data:
                rows,energies = data['row'],data['reference']
            with np.load(ROOT/'hull/OQ-55000-panel.npz') as data:
                counts = data['counts'][:55000]
                alphabet = data['alphabet']
        else:
            with np.load(ROOT/f'replications/input-{draw}.npz') as data:
                rows,energies,counts = data['rows'][:55000],data['train_y'],data['counts'][:55000]
        for ix,row in enumerate(rows):
            key = tuple((int(alphabet[z]),int(counts[ix,z])) for z in np.flatnonzero(counts[ix]))
            info = (float(energies[ix]),key)
            assert sources.setdefault(int(row),info)==info
    assert not set(sources).intersection(expected)
    missing = Counter()
    with path.open(newline='') as f:
        stream = csv.reader(f)
        header = next(stream)
        fields = [header.index(x) for x in ['entry_id','numbers','natoms','e_form']]
        for row,record in enumerate(stream):
            if row not in expected and row not in sources:
                continue
            ident,z,reported,value = (record[j] for j in fields)
            species = json.loads(z)
            assert 1 not in species
            if row in sources:
                assert sources.pop(row)==(float(value),tuple(sorted(Counter(species).items())))
                label = 'train'
            else:
                assert expected.pop(row)==(int(ident),float(value),len(species))
                label = 'primary witness' if int(ident) in check else 'other test'
            if not reported or float(reported)!=len(species):
                missing[label]+=1
    assert not expected and not sources
    print('PASS raw training counts and energies, all 12374 held-out IDs, site counts and labels')
    print('source natoms mismatch counts among inspected records',dict(missing))


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('--source',type=Path)
    args = cli.parse_args()
    joined()
    if args.source:
        source(args.source)
