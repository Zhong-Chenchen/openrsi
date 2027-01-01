"""Independent first-frame identity audit from the public JSON objects."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / 'sources' / 'raw' / 'trajectory_followup'

def first_structure(path):
    with path.open(encoding='utf-8') as f:
        obj=json.load(f)
    return obj['structure'][0]

with (HERE/'features.csv').open(newline='',encoding='utf-8') as f:
    features={r['identifier']:r for r in csv.DictReader(f)}
with (HERE/'selection.csv').open(newline='',encoding='utf-8') as f:
    selected=list(csv.DictReader(f))

checked=0
matches=0
missing=0
for entry in selected:
    identifier=entry['identifier']
    paths=[RAW/(identifier+'_'+arm+'.json') for arm in ('default','p')]
    if not all(p.is_file() for p in paths):
        missing+=1
        continue
    structures=[first_structure(p) for p in paths]
    a,b=structures
    species_a=[s['species'] for s in a['sites']]
    species_b=[s['species'] for s in b['sites']]
    lat=max(abs(a['lattice']['matrix'][i][j]-b['lattice']['matrix'][i][j])
            for i in range(3) for j in range(3))
    if len(species_a)!=len(species_b):
        match=False
        frac=None
    else:
        differences=[]
        for x,y in zip(a['sites'],b['sites']):
            for u,v in zip(x['abc'],y['abc']):
                differences.append(abs((u-v)-round(u-v)))
        frac=max(differences)
        match=(species_a==species_b and lat<=1e-6 and frac<=1e-6)
    row=features[identifier]
    assert str(match)==row['first_match'], (identifier,match,row['first_match'])
    assert abs(lat-float(row['first_lattice_maxdiff']))<1e-12
    assert frac is None or abs(frac-float(row['first_frac_maxdiff']))<1e-12
    checked+=1
    matches+=int(match)
    print(identifier,'match',match,'lattice_maxdiff',lat,'fractional_maxdiff',frac)
print('Independent first-frame identity PASS', 'checked',checked,'matches',matches,'missing',missing)
