import itertools, json, numpy as np
import numeric_scan as s
vals=np.linspace(0.01,0.99,15)
rows=[]
for m,n in [(2,2),(2,3),(3,2),(3,3)]:
    k=min(m,n)
    best={a:(-1e9,None) for a in (s.ALPHA_W,2.0)}
    count=0
    for probs in itertools.product(vals, repeat=k):
        rec=s.metrics(s.state_paired_product(m,n,probs),m,n)
        count += 1
        for row in rec['rows']:
            if row['margin'] > best[row['alpha']][0]:
                best[row['alpha']] = (row['margin'], (probs,rec['E'],row['lhs'],row['rhs']))
    rows.append(dict(m=m,n=n,count=count,best={str(a): {'margin':v[0],'detail':v[1]} for a,v in best.items()}))
print(json.dumps(rows, indent=2, default=str))
