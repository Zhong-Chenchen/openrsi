#!/usr/bin/env python3
import csv,math,itertools
rows=list(csv.DictReader(open('fig_extract/fig3_bands.csv')))
out=[]
keyfunc=lambda z:(z['panel'],z['wi'],z['path_index'],round(float(z['x_pdf']),5))
for key,g in itertools.groupby(sorted(rows,key=keyfunc), key=keyfunc):
 a=list(g); x=float(a[0]['x_pdf']); vals=[float(z['logvalue']) for z in a]; lo=min(vals); hi=max(vals)
 if key[0]=='velocity': x0,x1=72.530098,150.636123
 else: x0,x1=324.14333,402.253268
 k=10**((x-x0)/(x1-x0)); out.append(dict(panel=key[0],wi=key[1],x_pdf=x,k=k,loglo=lo,loghi=hi,halfwidth=0.5*(hi-lo),n=len(a)))
with open('fig_extract/fig3_band_envelope.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
for panel in ['velocity','stress']:
 for wi in ['150','120','100','95','90','85','80']:
  a=[z for z in out if z['panel']==panel and z['wi']==wi and 2<=z['k']<=8]
  if a: print(panel,wi,'N',len(a),'mean_halfwidth_log10',sum(z['halfwidth'] for z in a)/len(a),'max',max(z['halfwidth'] for z in a),'min',min(z['halfwidth'] for z in a))
