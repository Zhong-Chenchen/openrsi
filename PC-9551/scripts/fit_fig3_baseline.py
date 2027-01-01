#!/usr/bin/env python3
import csv, math, statistics, sys
from collections import defaultdict
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else 'results/fig3_points.csv')
rows=list(csv.DictReader(p.open()))
for r in rows:
 for k in ('kx','spectrum','Wi','index'): r[k]=float(r[k])
def ols(q):
 x=[math.log10(r['kx']) for r in q]; y=[r['spectrum'] for r in q]
 xm=sum(x)/len(x); ym=sum(y)/len(y)
 b=sum((a-xm)*(c-ym) for a,c in zip(x,y))/sum((a-xm)**2 for a in x)
 a=ym-b*xm
 resid=[c-(a+b*d) for d,c in zip(x,y)]
 se=(sum(v*v for v in resid)/(len(x)-2)/sum((d-xm)**2 for d in x))**0.5 if len(x)>2 else float('nan')
 return b,se,len(q),min(x),max(x)
for lo,hi in [(1.0,10),(1.0,20),(1.0,30),(2.0,20),(2.0,30),(3.0,20),(3.0,30),(5.0,30)]:
 print(f'window k=[{lo},{hi}]')
 for panel in ['velocity','stretch']:
  vals=[]
  for wi in sorted({int(r['Wi']) for r in rows}):
   q=[r for r in rows if r['panel']==panel and int(r['Wi'])==wi and lo<=r['kx']<=hi and ((panel=='velocity' and -17<=r['spectrum']<=-1) or (panel=='stretch' and -4<=r['spectrum']<=8))]
   if len(q)>5:
    b,se,n,x0,x1=ols(q); vals.append(b); print(panel,wi,f'{b:.4f}',f'se={se:.4f}',f'n={n}',f'logkx={x0:.2f}:{x1:.2f}')
  if vals: print(panel,'mean',statistics.mean(vals),'sd',statistics.stdev(vals) if len(vals)>1 else 0)
