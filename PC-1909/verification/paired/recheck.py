"""Raw second implementation. No imports from the first path-analysis pipeline."""
import argparse
import csv
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

try:
    from orjson import loads
except ImportError:
    from json import loads

HERE = Path(__file__).resolve().parent
RAW = Path('sources/raw')


def decode(row, arm):
    folder = 'trajectory_followup' if row['prior']=='1' else 'paired'
    stream = (RAW/folder/(row['identifier']+'_'+arm+'.json')).read_bytes()
    obj = loads(stream)
    cells = obj['structure']
    matrices = np.asarray([c['lattice']['matrix'] for c in cells])
    # Compute volume from scalar triple products.
    volume = abs((np.cross(matrices[:,0],matrices[:,1])*matrices[:,2]).sum(axis=1))
    positions = np.array([[s['abc'] for s in c['sites']] for c in cells])
    forces = np.asarray(obj['forces'])
    assert np.isfinite(forces).all()
    labels = [s['species'] for s in cells[0]['sites']]
    return dict(sha=hashlib.sha256(stream).hexdigest(), v=volume, matrix=matrices, x=positions,
                f=forces, e=np.asarray(obj['e_fr_energy'])/len(labels), labels=labels)


def first(mask, shift):
    matches = np.where(mask)[0]
    return int(matches[0]+shift) if len(matches) else None


def alarms(t):
    volume = t['v']
    if len(volume)<100:
        return None,None
    block = sliding_window_view(volume,100)
    delta = abs(block[:,2:]-block[:,1:-1]).mean(axis=1)
    other = abs(block[:,2:]-block[:,:-2]).mean(axis=1)
    flag = (delta>=block.mean(axis=1)*.001) & (4*other<=delta)
    basic = first(flag,100)
    if len(volume)<200 or basic is None:
        return basic,None
    valid = flag[100:] & flag[:-100] & (delta[100:]>=.9*delta[:-100])
    f = t['f'].reshape(len(volume),-1)
    for i in np.flatnonzero(valid):
        second = f[i+100:i+200]
        norm = np.sqrt(np.sum(second*second,axis=1))
        if np.any(norm==0):
            continue
        unit = second / norm[:,None]
        cosine = np.sum(unit[:-1]*unit[1:],axis=1).mean()
        if cosine<=-.95:
            return basic,int(i+200)
    return basic,None


def residual(a,b,ia,ib):
    dx = a['x'][ia]-b['x'][ib]
    # Central fractional cell, with round-to-even tie handling at exactly a half.
    z = (dx+.5)%1.-.5
    boundary = abs(z)==.5
    z[boundary] = dx[boundary]-np.rint(dx[boundary])
    disp = np.einsum('tij,jk->tik',z,a['matrix'][0])
    force = a['f'][ia]-b['f'][ib]
    cell = a['matrix'][ia]-b['matrix'][ib]
    return dict(atoms=np.sqrt(np.mean(np.sum(disp**2,axis=-1),axis=-1)),
                forces=np.sqrt(np.mean(np.sum(force**2,axis=-1),axis=-1)),
                energy=abs(a['e'][ia]-b['e'][ib]),
                volume=abs(np.log(a['v'][ia])-np.log(b['v'][ib])),
                cell=np.sqrt(np.sum(cell**2,axis=(1,2))/np.sum(a['matrix'][0]**2)))


def analyze(row):
    out = dict(identifier=row['identifier'])
    if row['policy']!='1':
        return out
    p = decode(row,'p')
    basic, guarded = alarms(p)
    out.update(p_hash=p['sha'],p_n=len(p['v']),p_detection=basic,guarded=guarded)
    if row['paired']!='1':
        return out
    a = decode(row,'default')
    assert a['labels']==p['labels']
    np.testing.assert_allclose(a['matrix'][0],p['matrix'][0],atol=1e-6,rtol=0)
    np.testing.assert_allclose((a['x'][0]-p['x'][0]+.5)%1-.5,0,atol=1e-6)
    out.update(default_hash=a['sha'],default_n=len(a['v']),default_detection=alarms(a)[0], match=1)
    steps = np.arange(1,min(len(p['v']), (len(a['v'])+1)//2))
    out['shared_updates'] = len(steps)
    for label,rate in [('twice',2),('equal',1)]:
        if not len(steps):
            continue
        delta = residual(a,p,rate*steps,steps)
        for name,vec in delta.items():
            out['whole_'+label+'_'+name] = float(sum(vec)/len(vec))
            out['last_'+label+'_'+name] = vec[-1]
            if len(steps)>=50:
                out['early_'+label+'_'+name] = float(sum(vec[:50])/50)
        if len(steps)>=10:
            above = sliding_window_view(delta['atoms'],10).min(axis=1)>.1
            out['branch_'+label] = first(above,1)
            out['tail_'+label] = int(above[-1])
    for name,val in residual(a,p,[-1],[-1]).items():
        out['end_'+name] = val[0]
    return out


def compare():
    def load(name):
        with (HERE/name).open(newline='') as f:
            return {r['identifier']:r for r in csv.DictReader(f)}
    actual, baseline = load('independent.csv'), load('full.csv')
    assert len(actual)==800 and set(actual)==set(baseline)
    maximum = 0.
    checks = 0
    for k,row in actual.items():
        for key,x in row.items():
            if key=='guarded':
                continue
            y = baseline[k][key]
            if key=='identifier' or key.endswith('hash') or not x or not y:
                assert x==y,(k,key,x,y)
            else:
                error = abs(float(x)-float(y))
                maximum = max(maximum,error)
                assert error < 1.e-8,(k,key,x,y)
            checks += 1
    print('PASS all 800 rows',checks,'fields including blanks, max numerical difference',maximum)


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--raw',action='store_true')
    cli.add_argument('--workers',type=int,default=3)
    args = cli.parse_args()
    if args.raw:
        with (HERE/'inventory.csv').open(newline='') as f:
            inventory = list(csv.DictReader(f))
        results = []
        with ProcessPoolExecutor(args.workers) as workers:
            for i,result in enumerate(workers.map(analyze,inventory),1):
                results.append(result)
                if i%100==0:
                    print(i,flush=True)
        fields = list(dict.fromkeys(k for row in results for k in row))
        with (HERE/'independent.csv').open('w',newline='') as f:
            writer = csv.DictWriter(f,fields,lineterminator='\n')
            writer.writeheader()
            writer.writerows(results)
    compare()
