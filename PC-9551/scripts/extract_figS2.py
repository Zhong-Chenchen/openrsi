#!/usr/bin/env python3
import csv,math,re,sys
from pathlib import Path
svg=Path(sys.argv[1] if len(sys.argv)>1 else 'fig_extract/s2/FigS2.svg');out=Path(sys.argv[2] if len(sys.argv)>2 else 'results/figS2_points.csv');err=Path(sys.argv[3] if len(sys.argv)>3 else 'results/figS2_error_bands.csv')
s=svg.read_text();tags=re.findall(r'<path\b[^>]*>',s);num=re.compile(r'[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?')
def st(t):
 m=re.search(r'style="([^"]+)"',t);return m.group(1) if m else ''
def col(x):
 m=re.search(r'(?:stroke|fill):rgb\(([^)]+)\)',x);return m.group(1).replace(' ','') if m else ''
def pt(t):
 m=re.search(r'\bd="([^"]+)"',t)
 if not m:return []
 z=[float(v) for v in num.findall(m.group(1))];p=list(zip(z[::2],z[1::2]));tm=re.search(r'transform="matrix\(([^)]+)\)"',t)
 if tm:
  a,b,c,d,e,f=[float(v) for v in num.findall(tm.group(1))];p=[(a*x+c*y+e,b*x+d*y+f) for x,y in p]
 return p
a=.998292;x0a=72.530098*a;x0b=324.143330*a;dx=(150.636118-72.530098)*a;yt=23.515;yb=147.5
def mp(panel,x,y):
 x0=x0a if panel=='velocity' else x0b;k=10**((x-x0)/dx)
 q=(-2-15*(y-yt)/(yb-yt)) if panel=='velocity' else (8-12*(y-yt)/(yb-yt))
 return k,q
means=[];bands=[];black_count={'velocity':0,'stretch':0}
for t in tags:
 x=st(t);p=pt(t);c=col(x)
 if not p:continue
 xs=[u for u,v in p];ys=[v for u,v in p]
 panel='velocity' if min(xs)>45 and max(xs)<235 else ('stretch' if min(xs)>295 and max(xs)<485 else None)
 if not panel:continue
 if 'stroke-opacity:1' in x and ('stroke-width:1' in x or 'stroke-width:0.5' in x) and len(p)>80:
  if c=='75%,0%,75%' and 'stroke-width:1' in x: kind='ensemble'
  elif c=='0%,0%,0%':
   kind='instantaneous_%d'%(black_count[panel]+1);black_count[panel]+=1
  else:continue
  for i,(u,v) in enumerate(p):
   k,q=mp(panel,u,v);means.append(dict(panel=panel,kind=kind,index=i,x_screen=u,y_screen=v,kx=k,log_spectrum=q,color=c))
 if 'fill-opacity:0.2' in x and c=='75%,0%,75%':
  g={}
  for u,v in p:
   if 20<=v<=150:g.setdefault(round(u,6),[]).append(v)
  for u,yy in sorted(g.items()):
   k,_=mp(panel,u,0);_,hi=mp(panel,u,min(yy));_,lo=mp(panel,u,max(yy));bands.append(dict(panel=panel,x_screen=u,kx=k,log_spectrum_low=lo,log_spectrum_high=hi,n_boundary=len(yy),source='shaded_SD'))
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=means[0]);w.writeheader();w.writerows(means)
with err.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=bands[0]);w.writeheader();w.writerows(bands)
print('means',len(means),'bands',len(bands),'black_count',black_count)
