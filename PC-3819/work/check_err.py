import re,sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
for i,l in enumerate(open('PC-3819/work/source_extract/2512/apssamp.tex'),1):
 if '&' not in l: continue
 p=[x.strip() for x in l.strip().split('&')]
 if len(p)==9 and p[0] and p[0][0].isalnum() and p[0] not in ('Object','(1)') and 'cdots' not in p[4]:
  print(p[0],b.pm(p[4]),b.pm(p[5]));
  if i>350: break
