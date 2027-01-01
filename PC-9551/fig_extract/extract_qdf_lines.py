#!/usr/bin/env python3
import re,csv,sys
p=sys.argv[1] if len(sys.argv)>1 else 'fig_extract/fig3-qdf.pdf'
num=r'-?(?:[0-9]+[.][0-9]+|[0-9]+|[.][0-9]+)'
start_re=re.compile(r'^[ ]*(%s)[ ]+(%s)[ ]+m[ ]*$'%(num,num))
pt_re=re.compile(r'^[ ]*(%s)[ ]+(%s)[ ]+[ml][ ]*$'%(num,num))
lines=open(p,encoding='latin1').read().splitlines(); segs=[]; cur=None
for i,line in enumerate(lines):
 m=start_re.match(line)
 if m:
  if cur is not None and len(cur['pts'])>20: segs.append(cur)
  cur={'start_line':i,'pts':[(float(m.group(1)),float(m.group(2)))]}
  continue
 if cur is not None:
  m=pt_re.match(line)
  if m: cur['pts'].append((float(m.group(1)),float(m.group(2)))); continue
  if line.strip() in ('S','s'):
   if len(cur['pts'])>20: segs.append(cur)
   cur=None
out=[]
for s in segs:
 x=s['pts'][0][0]; y=s['pts'][0][1]
 if (abs(x-56.765)<.01 or abs(x-308.382)<.01) and len(s['pts'])>=100 and abs(s['pts'][-1][0]-x)>0.1:
  panel='velocity' if x<200 else 'stress'; out.append(dict(panel=panel,n=len(s['pts']),x0=x,y0=y,xlast=s['pts'][-1][0],ylast=s['pts'][-1][1]))
with open(sys.argv[2] if len(sys.argv)>2 else 'fig_extract/qdf_line_compare.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)
print('segments',len(segs),'target',len(out))
for z in out: print(z)
