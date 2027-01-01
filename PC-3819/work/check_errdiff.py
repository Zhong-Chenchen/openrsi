import re,sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
for j in (2,4,6):
 vals=[]
 for l in open('PC-3819/work/source_extract/2512/apssamp.tex'):
  if '&' not in l: continue
  p=[x.strip() for x in l.strip().split('&')]
  if len(p)!=9 or not p[0] or not p[0][0].isalnum() or p[0] in ('Object','(1)'): continue
  if 'cdots' in p[j]: continue
  vals.append((b.pm(p[j])[1],b.pm(p[j+1])[1],p[0]))
 print(j,'n',len(vals),'diff',max(abs(a-b) for a,b,_ in vals),[(n,a,b) for a,b,n in vals if abs(a-b)>1e-9][:5])
