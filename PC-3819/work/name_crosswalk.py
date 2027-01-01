import csv,re,sys,json
from pathlib import Path
P=Path('PC-3819/work/baseline')
a=list(csv.DictReader(open(P/'table_2112_118.csv'))); b=list(csv.DictReader(open(P/'table_2512_113.csv')))
def norm(s):
 s=s.upper().replace('SDSSJ','SDSS').replace('IRAS','IRAS').replace(' ','').replace('-','').replace('+','').replace('.','').replace('_','')
 s=re.sub(r'[^A-Z0-9]','',s)
 # known prefix spelling used in the two tables
 return s
A={norm(r['source']):r for r in a}; B={norm(r['source']):r for r in b}
exact=[]
for k in sorted(set(A)&set(B)):
 exact.append({'key':k,'a':A[k]['source'],'b':B[k]['source'],'za':float(A[k]['z']),'zb':float(B[k]['z']),'dz':float(B[k]['z'])-float(A[k]['z']),'ref':A[k]['ref']})
print(json.dumps({'count':len(exact),'rows':exact},indent=2))
# nearest names only if same prefix + coordinate-like digits, report for manual audit
