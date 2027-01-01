import csv,math,re,statistics,sys
from pathlib import Path
svg=Path(sys.argv[1] if len(sys.argv)>1 else 'fig_extract/s3/FigS3.svg'); s=svg.read_text(); tags=re.findall(r'<path\b[^>]*>',s);num=re.compile(r'[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?')
def st(t):
 m=re.search(r'style="([^"]+)"',t);return m.group(1) if m else ''
def pts(t):
 m=re.search(r'\bd="([^"]+)"',t)
 if not m:return []
 z=[float(x) for x in num.findall(m.group(1))];p=list(zip(z[::2],z[1::2]));tm=re.search(r'transform="matrix\(([^)]+)\)"',t)
 if tm:
  a,b,c,d,e,f=[float(x) for x in num.findall(tm.group(1))];p=[(a*x+c*y+e,b*x+d*y+f) for x,y in p]
 return p
runs={'10.588074%,61.959839%,46.665955%':'run1_resolution_full','85.096741%,37.254333%,0.784302%':'run2_noise625_full','45.881653%,43.920898%,70.195007%':'run3_noise625_half'}
rows=[]
for t in tags:
 x=st(t);m=re.search(r'stroke:rgb\(([^)]+)\)',x);c=m.group(1) if m else '';p=pts(t)
 if c in runs and len(p)>100 and 'stroke-width:0.5' in x:
  for i,(u,v) in enumerate(p):
   time=(u-57.8)/(198.8-57.8)*150; val=(165.6-v)/(165.6-32.4)*10000
   rows.append(dict(run=runs[c],index=i,x_screen=u,y_screen=v,t_over_Wi=time,max_Tr_c=val))
with open(sys.argv[2] if len(sys.argv)>2 else 'results/figS3_timeseries_points.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Digitized late-time summaries; point sampling is nonuniform, so use medians and ranges only.
for run in runs.values():
 q=[r['max_Tr_c'] for r in rows if r['run']==run and r['t_over_Wi']>=100]
 if q:
  print(run,'n',len(q),'late_median',statistics.median(q),'late_mean',statistics.mean(q),'late_sd',statistics.pstdev(q),'range',min(q),max(q))
 else:
  q=[r['max_Tr_c'] for r in rows if r['run']==run and r['t_over_Wi']>=60]
  print(run,'n',len(q),'t>=100 unavailable; t>=60 median',statistics.median(q),'mean',statistics.mean(q),'sd',statistics.pstdev(q),'range',min(q),max(q))
# bottom summary bars: exact horizontal segment and whisker endpoints in screen coordinates.
# x-axis runs from 281.6=4000 to 475.5=8000 in the SVG.
for c,name in [('10.588074%,61.959839%,46.665955%','run1'),('85.096741%,37.254333%,0.784302%','run2'),('45.881653%,43.920898%,70.195007%','run3')]:
 seg=[]
 for t in tags:
  x=st(t);m=re.search(r'stroke:rgb\(([^)]+)\)',x);cc=m.group(1) if m else '';p=pts(t)
  if cc==c and len(p)==2 and max(u for u,v in p)>300:
   seg.append(p)
 if seg:
  horiz=[p for p in seg if abs(p[0][1]-p[1][1])<1]
  vert=[p for p in seg if abs(p[0][0]-p[1][0])<1]
  if horiz:
   h=horiz[0];mean=(h[0][0]+h[1][0])/2
   xs=[v[0] for p in vert for v in p]
   f=lambda x:4000+(x-281.6)/(475.5-281.6)*4000
   print(name,'mean',f(mean),'whisker',f(min(xs)),f(max(xs)))
