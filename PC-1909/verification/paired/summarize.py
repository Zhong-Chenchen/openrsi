"""Finite archive tabulation and counterfactual restart replay on all 800 starts."""
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median
from hashlib import sha256

HERE = Path(__file__).resolve().parent
CAP = 2000
TRANSITIONS = {('clean','clean'):'both_clean', ('ionic_limit','clean'):'recovery',
               ('clean','ionic_limit'):'reverse', ('ionic_limit','ionic_limit'):'both_cap'}


def rows(path):
    with (HERE/path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def write(path,data):
    with (HERE/path).open('w',newline='') as stream:
        fields = list(dict.fromkeys(k for r in data for k in r))
        writer = csv.DictWriter(stream,fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def classify(r):
    return TRANSITIONS.get((r['default'],r['p']),'other')


def statistics(records):
    out = dict(n=len(records))
    def summarize(column):
        values = [float(r[column]) for r in records if r[column]]
        if values:
            out[column+'_median'] = median(values)
            out[column+'_n'] = len(values)
    for field in ['cell','x']:
        summarize('first_ratio_'+field)
        summarize('first_defect_'+field)
    for f in ['first_cell','first_fraction','first_energy','first_force']:
        out[f+'_max'] = max(float(r[f]) for r in records)
    for v in ['atoms','energy','cell','volume','forces']:
        for scope in ['early','whole','last']:
            a,b = [scope+'_'+arm+'_'+v for arm in ('twice','equal')]
            summarize(a)
            summarize(b)
            valid = [(float(r[a]),float(r[b])) for r in records if r[a] and r[b]]
            out[scope+'_'+v+'_better'] = sum(x<y for x,y in valid)
            out[scope+'_'+v+'_tied'] = sum(x==y for x,y in valid)
        for key in ['end_','after1000_','cap1000_']:
            summarize(key+v)
    out['branch_eligible'] = sum(int(r['shared_updates'])>=10 for r in records)
    out['branch'] = sum(bool(r['branch_twice']) for r in records)
    out['tail'] = sum(r['tail_twice']=='1' for r in records)
    out['p_by_1000'] = sum(int(r['p_n'])<=1000 for r in records)
    out['p_n_median'] = median(int(r['p_n']) for r in records)
    out['frame_ratio_median'] = median(int(r['default_n'])/int(r['p_n']) for r in records)
    return out


def replay(r,alarm):
    # Outcome bounds on the 11 invalid P paths allow either terminal result
    # under an unobserved switching policy. Their archived no-switch status is known.
    known = r['policy']=='1'
    default_known = r['paired']=='1' and r['match']=='1'
    switch = bool(known and alarm and int(alarm)<int(r['p_n']))
    baseline = int(r['p']=='clean')
    modified = baseline if known else None
    cost = initial = int(r['p_n']) if known else None
    if switch:
        if default_known:
            left = CAP-int(alarm)
            default = int(r['default_n'])
            modified = int(r['default']=='clean' and default<=left)
            cost = int(alarm)+min(default,left)
        else:
            modified = cost = None
    assert cost is None or cost<=CAP
    return dict(identifier=r['identifier'],prior=int(r['prior']),paired=int(default_known),
                usable=int(known),status=classify(r),detection=alarm,switch=int(switch),before=baseline,
                after=modified,lower=modified if modified is not None else 0,
                upper=modified if modified is not None else 1,original_frames=initial,policy_frames=cost)


def check_sources(records):
    assert len(records)==800 and len(set(r['identifier'] for r in records))==800
    inventory = rows('inventory.csv')
    for r,item in zip(records,inventory):
        assert all(r[key]==item[key] for key in ('identifier','default','p','prior','paired','policy'))
        if r['paired']=='1':
            assert r['match']=='1'
        if r['policy']=='1':
            assert int(r['p_n'])<=CAP
    original = {r['identifier']:r for r in rows('original.csv')}
    for name in ['original.csv','recoveries.csv']:
        reference = {r['identifier']:r for r in records}
        for r in rows(name):
            current = reference[r['identifier']]
            assert all(v==current[k] for k,v in r.items())
    assert len(original)==23


def main():
    data = rows('full.csv')
    check_sources(data)
    guards = {x['identifier']:x['guarded'] for x in rows('independent.csv')}
    assert len(guards)==len(data)
    print('full table',sha256((HERE/'full.csv').read_bytes()).hexdigest())
    print('transitions',Counter((r['default'],r['p']) for r in data))
    summary = []
    for transition in TRANSITIONS.values():
        cohort = [r for r in data if classify(r)==transition]
        for sample in ['all','original','extension']:
            group = [r for r in cohort if sample=='all' or (r['prior']=='1')==(sample=='original')]
            for horizon in ['all','by1000','later']:
                selected = [r for r in group if horizon=='all' or (int(r['p_n'])<=1000)==(horizon=='by1000')]
                if not selected:
                    continue
                stats = statistics(selected)
                summary.append(dict(transition=transition,sample=sample,horizon=horizon,**stats))
                if horizon=='all' and sample=='all' or transition=='recovery' and sample!='original':
                    print(transition,sample,horizon, *[stats.get(k) for k in ('n','early_atoms_better',
                        'early_twice_atoms_n','early_twice_atoms_median','early_equal_atoms_median',
                        'whole_atoms_better','whole_twice_atoms_median','whole_equal_atoms_median',
                        'branch','tail','frame_ratio_median')])
    write('transitions.csv',summary)
    actions, payouts = [],[]
    for rule in ['volume','guarded']:
        tmp = []
        for r in data:
            alarm = r['p_detection'] if rule=='volume' else guards[r['identifier']]
            rec = dict(rule=rule,**replay(r,alarm))
            tmp.append(rec)
            if rec['switch']:
                print('switch',rule,rec['identifier'],rec['detection'],rec['before'],rec['after'])
        actions.extend(tmp)
        for sample, select in [('all',lambda r:True),('valid',lambda r:r['usable']),
                               ('paired',lambda r:r['paired']),('original',lambda r:r['prior']),
                               ('extra_paired',lambda r:r['paired'] and not r['prior'])]:
            group = [r for r in tmp if select(r)]
            certain = [r for r in group if r['after'] is not None]
            stats = dict(rule=rule,sample=sample,n=len(group),known=len(certain),
                         switches=sum(r['switch'] for r in group),
                         baseline=sum(r['before'] for r in group), lower=sum(r['lower'] for r in group),
                         upper=sum(r['upper'] for r in group),
                         gains=sum(r['after']>r['before'] for r in certain),
                         losses=sum(r['after']<r['before'] for r in certain),
                         before_known_frames=sum(r['original_frames'] for r in certain),
                         after_known_frames=sum(r['policy_frames'] for r in certain))
            payouts.append(stats)
            print(*stats.values())
    write('replay.csv',actions)
    write('payouts.csv',payouts)
    print('PASS',len(summary),len(actions),len(payouts))


if __name__=='__main__':
    main()
