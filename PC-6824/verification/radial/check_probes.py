"""Check the compact seed-123 training probes and their separate pilot statistics offline."""
import json
from pathlib import Path

import numpy as np

from numerical_audit import HERE, N, read_reference, table
from seal import digest


def equal(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=1.e-12)


archive = Path('results/advance-r6')
manifest = json.loads((archive/'manifest.json').read_text())
for name, record in manifest['files'].items():
    assert digest(archive/name)==record['sha256'],name
for name, checksum in manifest['code_sha256'].items():
    assert digest(Path('scripts')/name)==checksum,name
ids, y, _, _, _ = read_reference()
assert digest(Path('results/h-labels.csv'))==manifest['h_labels_sha256']
for path, rows in [('probe',ids[:256]),('id',ids[N:])]:
    saved = table(Path(f'results/frozen/{path}.csv'))
    np.testing.assert_array_equal(rows,[int(r['entry_id']) for r in saved])
scores = table(archive/'scores.csv')
assert len(scores)==3
predictions = {}
for row in scores:
    name = row['name']
    tag = 'cuda-123-'+row['n']
    assert row['status']=='complete'
    source = json.loads((HERE/'fits'/(tag+'.json')).read_text())
    assert source['checkpoint_sha256']==row['checkpoint_sha256']
    with np.load(archive/(name+'-probes.npz')) as f, np.load(HERE/'fits'/(tag+'.npz')) as weights:
        for domain, truth in [('h',y[:256]),('id',y[N:])]:
            pred = f[domain+'_pred'].astype(float)
            np.testing.assert_array_equal(pred,weights[domain+'_probe'])
            err = pred-truth
            for field,value in [('bias',err.mean()),('mae',abs(err).mean()),('rmse',np.mean(err**2)**.5)]:
                equal(value,float(row[domain+'_'+field]))
            predictions[name,domain] = pred
    print(name,'H and ID predictions, checkpoint and losses agree')
pairs = table(archive/'mechanism.csv')
assert len(pairs)==6
draws = np.random.default_rng(682431).integers(256,size=(1999,256))
for pair in pairs:
    domain = 'h' if pair['domain']=='h' else 'id'
    truth = y[:256] if domain=='h' else y[N:]
    a = predictions[pair['old'],domain]
    b = predictions[pair['new'],domain]
    c = b.mean()-a.mean()
    equal(c,float(pair['mean_shift']))
    e0, e1, e2 = abs(a-truth),abs(b-truth),abs((b-c)-truth)
    for prefix,key,col in [('raw','raw_mae_change',e1-e0),
                           ('shift','mean_shift_mae_component',e1-e2),
                           ('shape','centered_shape_mae_component',e2-e0)]:
        equal(col.mean(),float(pair[key]))
        interval = np.percentile(col[draws].mean(axis=1),[2.5,97.5])
        equal(interval,[float(pair[prefix+'_ci_'+edge]) for edge in ['low','high']])
print('PASS archived probes, group order, six decompositions and 18 paired intervals')
