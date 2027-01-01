#!/usr/bin/env python3
import csv,math,re,sys
from pathlib import Path
from collections import defaultdict
svg=Path(sys.argv[1] if len(sys.argv)>1 else 'fig_extract/s1/FigS1.svg')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'results/figS1_points.csv')
err=Path(sys.argv[3] if len(sys.argv)>3 else 'results/figS1_error_bands.csv')
s=svg.read_text(); tags=re.findall(r'<path\b[^>]*>',s)
num=re.compile(r'[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?')
def style(t):
 m=re.search(r'style="([^"]+)"',t); return m.group(1) if m else ''
def color(st):
 m=re.search(r'(?:stroke|fill):rgb\(([^)]+)\)',st); return m.group(1).replace(' ','') if m else ''
def pts(t):
 m=re.search(r'\bd="([^"]+)"',t)
 if not m:return []
 z=[float(v) for v in num.findall(m.group(1))]; p=list(zip(z[::2],z[1::2]))
 tm=re.search(r'transform="matrix\(([^)]+)\)"',t)
 if tm:
  a,b,c,d,e,f=[float(v) for v in num.findall(tm.group(1))]; p=[(a*x+c*y+e,b*x+d*y+f) for x,y in p]
 return p
cols={'100%,0%,0%':80,'0%,0%,100%':85,'0%,50.195312%,0%':90,'100%,64.704895%,0%':95,'0%,100%,100%':100,'75%,0%,75%':120,'0%,0%,0%':150}
a=.998292; x0=72.530098*a; dx=(150.636118-72.530098)*a; yt=23.515; yb=147.5
def mp(panel,x,y):
 k=10**((x-(72.530098*a if panel=='velocity' else 324.143330*a))/dx)
 q=(-1-9*(y-yt)/(yb-yt)) if panel=='velocity' else (8-10*(y-yt)/(yb-yt))
 return k,q
means=[]; bands=[]
for t in tags:
 st=style(t); p=pts(t); c=color(st)
 if c not in cols:continue
 if 'stroke-width:1' in st and 'stroke-opacity:1' in st and len(p)>80:
  xs=[x for x,y in p]; ys=[y for x,y in p]; med=sorted(ys)[len(ys)//2]
  panel='velocity' if min(xs)>45 and max(xs)<235 else ('stretch' if min(xs)>295 and max(xs)<485 else None)
  if panel:
   for i,(x,y) in enumerate(p):
    k,q=mp(panel,x,y); means.append(dict(panel=panel,Wi=cols[c],index=i,x_screen=x,y_screen=y,kx=k,log_spectrum=q,source='mean',color=c))
 if 'fill-opacity:0.2' in st and len(p)>20:
  xs=[x for x,y in p]; ys=[y for x,y in p]
  panel='velocity' if min(xs)>45 and max(xs)<235 else ('stretch' if min(xs)>295 and max(xs)<485 else None)
  if panel:
   g=defaultdict(list)
   for x,y in p:
    if 20<=y<=150:g[round(x,6)].append(y)
   for x,yy in sorted(g.items()):
    k,_=mp(panel,x,0); _,hi=mp(panel,x,min(yy)); _,lo=mp(panel,x,max(yy))
    bands.append(dict(panel=panel,Wi=cols[c],x_screen=x,kx=k,log_spectrum_low=lo,log_spectrum_high=hi,n_boundary=len(yy),source='shaded_SD',color=c))
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=means[0]);w.writeheader();w.writerows(means)
with err.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=bands[0]);w.writeheader();w.writerows(bands)
print('means',len(means),'bands',len(bands),out,err)
