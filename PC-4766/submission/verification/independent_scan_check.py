"""Independent small-circle intersection implementation for the observed scans."""
import csv,json,math,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];H=.8;TOL=2e-12

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def unit(a):
 n=norm(a);return tuple(x/n for x in a)
def vec(l,b):
 l,b=map(math.radians,(float(l),float(b)));return(math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))
def cand(axes):
 yield from axes
 for i,a in enumerate(axes):
  for b in axes[i+1:]:
   c=dot(a,b);q=1-c*c
   if q<1e-15:continue
   v=cross(a,b)
   for sign in (-1,1):
    base=tuple(H*((1-sign*c)*a[k]+(sign-c)*b[k])/q for k in range(3)); rem=1-dot(base,base)
    if rem < -TOL:continue
    off=math.sqrt(max(0,rem)/q)
    for direction in (-1,1):yield tuple(base[k]+direction*off*v[k] for k in range(3))
def scan(axes):
 best=-1;bestv=None;tested=0
 for u in cand(axes):
  tested+=1;k=sum(abs(dot(u,a))>=H-TOL for a in axes)
  if k>best:best,bestv=k,u
 return {'max_count':best,'candidate_count':tested,'witness':bestv}
def load(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
def main():
 b=load(ROOT/'data/baseline_streams.csv');c=load(ROOT/'data/current_catalog.csv')
 out={}
 for label,rows in [('baseline',[vec(r['published_l'],r['published_b']) for r in b]),('current',[vec(r['l'],r['b']) for r in c])]:
  s=scan(rows); out[label]={'n':len(rows),'max_count':s['max_count'],'candidate_count':s['candidate_count'],'witness_l_deg':math.degrees(math.atan2(s['witness'][1],s['witness'][0]))%360,'witness_b_deg':math.degrees(math.asin(s['witness'][2]))}
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
