import re
for p in ['PC-3819/work/source_extract/2512/apssamp.tex']:
    rows=[]
    for i,l in enumerate(open(p),1):
        if '&' not in l: continue
        s=l.strip()
        parts=[x.strip() for x in s.split('&')]
        if len(parts)==9 and re.match(r'^[A-Za-z0-9]',parts[0]) and parts[0] not in ('Object','(1)'):
            rows.append((i,parts[0],parts[1]))
    print('n',len(rows))
    from collections import Counter
    print(Counter(i<428 for i,_,_ in rows))
    print(rows[:3]); print(rows[-3:])
    for i,l in enumerate(open(p),1):
        if '&' not in l: continue
        q=[x.strip() for x in l.strip().split('&')]
        if len(q)==9 and q[0] and q[0][0].isalnum() and q[0] not in ('Object','(1)'):
            miss=sum(('cdots' in x or '--' in x) for x in q[2:8])
            if miss: print('MISS',i,q[0],miss)
