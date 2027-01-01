"""Match by P length and initial volume within site count, then test both sampled paths."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from summarize import rows, write, classify, HERE
from recheck import decode
from transport import bounds


def design():
    d = [r for r in rows('full.csv') if r['paired']=='1' and int(r['p_n'])<=1000]
    a = [r for r in d if classify(r)=='recovery']
    b = [r for r in d if classify(r)=='both_clean']
    summary = Path('sources/raw/Li15Si4_02_p_summary.txt')
    if not summary.exists():
        summary = HERE / summary.name
    assert sha256(summary.read_bytes()).hexdigest() == '9992c6f4c9d389f754bbbadf023aaf580f1e3318100bde2fb69c7cd118544af7'
    with summary.open() as f:
        values = {v[0]:v for v in [line.strip().split(', ') for line in f]}
    assert (len(a),len(b))==(27,646)
    for r in a+b:
        r['v0'] = float(values[r['identifier']][5])
    def cost(x,y):
        if x['sites']!=y['sites']:
            return np.inf
        return np.log(x['v0']/y['v0'])**2+np.log(int(x['p_n'])/int(y['p_n']))**2
    penalties = np.array([[cost(x,y) for y in b] for x in a])
    ii,jj = linear_sum_assignment(penalties)
    assert len(ii)==27 and len(set(jj))==27
    matches = []
    for i,j in zip(ii,jj):
        x,y = a[i],b[j]
        length = int(x['p_n'])/int(y['p_n'])
        volume = x['v0']/y['v0']
        matches.append(dict(recovery=x['identifier'],control=y['identifier'],sites=x['sites'],
                     p_recovery=x['p_n'],p_control=y['p_n'],v_recovery=x['v0'],v_control=y['v0'],
                     frame_ratio=length,volume_ratio=volume,balanced=int(max(length,volume,1/length,1/volume)<=1.2)))
    write('matches.csv',matches)
    print('matches',len(matches),'balanced',sum(r['balanced'] for r in matches),
          sha256((HERE/'matches.csv').read_bytes()).hexdigest(),flush=True)


def compare(job):
    row,expected = job
    a,b = decode(row,'default'),decode(row,'p')
    assert abs(np.log(b['v'][0]/expected))<1e-5
    assert a['sha']==row['default_hash'] and b['sha']==row['p_hash']
    symbol = np.array([s[0]['element'] for s in a['labels']])
    end = len(b['v'])-1
    checkpoints = sorted({i for i in [1,25,50,100,200,400,600,800,end] if i<=end})
    result=[]
    for j in checkpoints:
        lo,hi = bounds(a['x'],b['x'][j],a['matrix'][0],symbol=='Li')
        result.append(dict(identifier=row['identifier'],group=classify(row),step=j,final=int(j==end),
                      before_end=end-j,lower=lo.min(),upper=hi.min(),closest_lower=int(lo.argmin())+1))
    return result


def report():
    records = rows('milestones.csv')
    reference = {r['identifier']:r for r in rows('transport.csv')}
    matches = rows('matches.csv')
    for r in records:
        if int(r['final']):
            assert abs(float(r['lower'])-float(reference[r['identifier']]['terminal_lb']))<1.e-10
    def count(k):
        return float(k['lower'])>.100000001
    table=[]
    for subset,items in [('all',matches),('balanced',[r for r in matches if r['balanced']=='1'])]:
        for milestone in ['1','25','50','100','200','400','600','800','final','ever','lead50']:
            def decisions(label):
                valid = {}
                for r in records:
                    ok = r['step']==milestone or (milestone=='final' and r['final']=='1') or milestone=='ever'
                    ok |= milestone=='lead50' and int(r['before_end'])>=50
                    if ok:
                        valid[r['identifier']] = max(valid.get(r['identifier'],0),int(count(r)))
                return [valid.get(m[label]) for m in items]
            pairs = [(a,b) for a,b in zip(decisions('recovery'),decisions('control'))
                     if a is not None and b is not None]
            record = dict(subset=subset,step=milestone,n=len(pairs),recovery=sum(a for a,b in pairs),
                          control=sum(b for a,b in pairs),recovery_only=pairs.count((1,0)),
                          control_only=pairs.count((0,1)),both=pairs.count((1,1)))
            table.append(record)
            print(*record.values())
    firsts=[]
    for r in matches:
        for name in ['recovery','control']:
            group = [x for x in records if x['identifier']==r[name]]
            first = next((x for x in group if count(x)),None)
            firsts.append(dict(identifier=r[name],group=name,balanced=r['balanced'],
                      first_sampled_step=first['step'] if first else '',lead=first['before_end'] if first else '',
                      final=int(count(group[-1]))))
    write('firsts.csv',firsts)
    write('milestone-summary.csv',table)


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--design',action='store_true')
    cli.add_argument('--raw',action='store_true')
    args=cli.parse_args()
    if args.design:
        design()
    else:
        if args.raw:
            lookup={r['identifier']:r for r in rows('full.csv')}
            jobs=[(lookup[r[k]],float(r['v_'+k])) for r in rows('matches.csv') for k in ('recovery','control')]
            with ProcessPoolExecutor(2) as workers:
                data=[r for group in workers.map(compare,jobs) for r in group]
            write('milestones.csv',data)
        report()
