"""Portable arithmetic checks independent of the path extraction and reporting scripts."""
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

LOCAL = Path(__file__).resolve().parent


def read(name):
    with (LOCAL/name).open(newline='') as f:
        return list(csv.DictReader(f))


def main():
    obs = {r['identifier']:r for r in read('full.csv')}
    trans = {r['identifier']:r for r in read('transport.csv')}
    replay = read('replay.csv')
    assert len(obs)==800 and len(trans)==770 and len(replay)==1600
    source = Path('verification/trajectory_followup/fetch_events.jsonl')
    expected = {}
    for path in (source,LOCAL/'acquisition.jsonl',LOCAL/'prefetch.jsonl'):
        for event in map(json.loads,path.read_text().splitlines()):
            if event['event'] in ('verified','verified_existing'):
                k = event['id'],event['arm']
                assert expected.setdefault(k,event['sha256'])==event['sha256']
    assert len(expected)==1559
    for (key,arm),value in expected.items():
        assert obs[key][arm+'_hash']==value
    assert set(trans)=={k for k,r in obs.items() if r['paired']=='1'}
    cases = [k for k,r in obs.items() if r['default']=='ionic_limit' and r['p']=='clean']
    controls = [k for k,r in obs.items() if r['default']=='clean' and r['p']=='clean']
    fast = [k for k in cases if int(obs[k]['p_n'])<=1000]
    assert (len(cases),len(controls),len(fast))==(94,671,27)
    for k in trans:
        r=obs[k]
        assert float(r['first_cell'])==float(r['first_fraction'])==0.
        for mode in ('shared','terminal'):
            assert float(trans[k][mode+'_lb'])<=float(trans[k][mode+'_ub'])+1.e-10
    for metric in ('energy','atoms','cell','volume','forces'):
        assert all(float(obs[k]['early_twice_'+metric])<float(obs[k]['early_equal_'+metric]) for k in cases)
    print('recovery medians',*(median(float(obs[k]['early_'+s+'_atoms']) for k in cases)
                                for s in ('twice','equal')))
    assert sum(float(obs[k]['whole_twice_atoms'])<float(obs[k]['whole_equal_atoms']) for k in cases)==80
    def apart(key,mode):
        return float(trans[key][mode+'_lb'])>.100000001
    assert sum(apart(k,'shared') for k in cases)==32
    assert sum(apart(k,'terminal') for k in cases)==57
    assert sum(apart(k,'terminal') for k in fast)==16
    pairs=read('matches.csv')
    assert set(fast)=={r['recovery'] for r in pairs}
    assert len({r['control'] for r in pairs})==len(pairs)==27
    counts=Counter()
    for r in pairs:
        a,b=r['recovery'],r['control']
        assert b in controls and obs[a]['sites']==obs[b]['sites']
        assert all(1/1.2<=float(r[f])<=1.2 for f in ('volume_ratio','frame_ratio'))
        counts[apart(a,'terminal'),apart(b,'terminal')]+=1
    assert [counts[i,j] for i,j in [(1,0),(0,1),(1,1),(0,0)]]==[12,1,4,10]
    print('matched fast versus controls',counts)
    early = {r['identifier'] for r in read('milestones.csv')
             if int(r['before_end'])>=50 and float(r['lower'])>.100000001}
    assert len(early.intersection(fast))==16 and len(early.intersection(controls))==6
    guards={r['identifier']:r['guarded'] for r in read('independent.csv')}
    for rule,answer in [('volume',(10,781,429896)),('guarded',(1,782,424773))]:
        total = count = frames = 0
        for rec in replay:
            if rec['rule']!=rule or rec['usable']=='0':
                continue
            r = obs[rec['identifier']]
            alarm = r['p_detection'] if rule=='volume' else guards[r['identifier']]
            n = int(r['p_n'])
            redo = int(alarm or 2000)<n
            if redo:
                assert r['match']=='1'
                work = int(alarm)+int(r['default_n'])
                ok = r['default']=='clean' and work<=2000
            else:
                work = n
                ok = r['p']=='clean'
            assert ok==int(rec['after']) and redo==int(rec['switch'])
            count+=redo
            total+=ok
            frames+=min(work,2000)
        assert (count,total,frames)==answer
        print(rule,answer)
    print('PASS all source identities, comparisons, sampled controls and two restart policies')
    for name in ('full.csv','independent.csv','transport.csv','replay.csv','milestones.csv'):
        print(sha256((LOCAL/name).read_bytes()).hexdigest(),name)


if __name__=='__main__':
    main()
