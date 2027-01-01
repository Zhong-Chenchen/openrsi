#!/usr/bin/env python3
"""Audit the simplified Galactocentric endpoint transform against Astropy's
published v4/latest geometry and, when the local pinned checkout is supplied,
against galstreams' original track files.

No astropy package is required here: the coordinate-frame matrix is transcribed
from Astropy's public Galactocentric documentation. The script reports the
geometry used, not an assertion that this environment executed Astropy itself.
"""
from pathlib import Path
import argparse,csv,math,json,statistics,datetime

ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'
M=((-0.0548755604162154,-0.8734370902348850,-0.4838350155487132),(0.4941094278755837,-0.4448296299600112,0.7469822444972189),(-0.8676661490190047,-0.1980763734312015,0.4559837761750669))
C=.8

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def unit(a):
 q=norm(a);return tuple(x/q for x in a)
def icrs(ra,dec):
 a,b=math.radians(float(ra)),math.radians(float(dec));return(math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))
def gal(ra,dec):
 q=icrs(ra,dec);return tuple(sum(M[i][j]*q[j] for j in range(3)) for i in range(3))
def gc_simplified(ra,dec,d,R=8.122,zsun=.0208):
 ra,dec,d=float(ra),float(dec),float(d);g=gal(ra,dec);return(-R+d*g[0],d*g[1],zsun+d*g[2])
def gc_astropy_geometry(ra,dec,d,R=8.122,zsun=.0208):
 # Astropy H rotation: theta=asin(zsun/R), then translate by
 # (-R cos(theta),0,+R sin(theta)); x points from projected Sun to GC.
 ra,dec,d=float(ra),float(dec),float(d);g=gal(ra,dec);th=math.asin(zsun/R);co,si=math.cos(th),math.sin(th)
 return(co*d*g[0]+si*d*g[2]-R*co,d*g[1],-si*d*g[0]+co*d*g[2]+R*si)
def axis_from(d,geom):
 if 'ra1' in d:
  a=geom(d['ra1'],d['dec1'],d['d1']);b=geom(d['ra2'],d['dec2'],d['d2'])
 else:
  a=geom(d['end_o.ra'],d['end_o.dec'],d['end_o.distance']);b=geom(d['end_f.ra'],d['end_f.dec'],d['end_f.distance'])
 return unit(cross(a,b))
def vec_lb(l,b):
 l,b=math.radians(float(l)),math.radians(float(b));return(math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))
def angle(a,b):return math.degrees(math.acos(max(-1,min(1,abs(dot(a,b))))))
def parse_baseline():
 out=[]
 for d in csv.DictReader((DATA/'baseline_streams.csv').open()):
  if d['name']=='Sagittarius':out.append({'name':d['name'],'special':True,'axis':vec_lb(d['published_l'],d['published_b'])});continue
  q={k:float(d[k]) for k in ('ra1','dec1','d1','ra2','dec2','d2')};q['name']=d['name'];q['special']=False;q['published']=vec_lb(d['published_l'],d['published_b']);out.append(q)
 return out
def parse_current():
 return list(csv.DictReader((DATA/'current_catalog.csv').open()))
def current_axis(row, geometry):
 if row['name'] == 'Sagittarius':
  assert row['method'] == 'Law2010'
  return vec_lb(row['l'], row['b'])
 return axis_from(row, geometry)
def maxscan(axes):
 # independent exact pairwise cap intersections, projective axes
 cand=list(axes)
 for i,a in enumerate(axes):
  for b in axes[i+1:]:
   ab=dot(a,b);q=1-ab*ab
   if q<1e-15:continue
   cr=cross(a,b)
   for sg in (-1,1):
    base=tuple(C*((1-sg*ab)*a[k]+(sg-ab)*b[k])/q for k in range(3));rem=1-dot(base,base)
    if rem < -2e-12:continue
    off=math.sqrt(max(0,rem)/q)
    cand += [tuple(base[k]+s*off*cr[k] for k in range(3)) for s in (-1,1)]
 best=-1;w=None
 for x in cand:
  x=unit(x);n=sum(abs(dot(x,a))>=C-2e-12 for a in axes)
  if n>best:best,w=n,x
 return best,w

def summary_read(path):
 hdr=None;row=None
 for ln in path.read_text().splitlines():
  if ln.startswith('#') or not ln.strip():continue
  vals=[x.strip() for x in ln.split(',')]
  if hdr is None:hdr=vals
  else:row=dict(zip(hdr,vals));break
 return row
def track_pole_audit(groot,current):
 if groot is None or not Path(groot).exists():return {'available':False,'reason':'local galstreams checkout not supplied'}
 vals=[];bad=[];root=Path(groot)
 for r in current:
  f=root/'tracks'/f"track.{r['imp']}.{r['name']}.{r['ref']}.summary.ecsv";tf=root/'tracks'/f"track.{r['imp']}.{r['name']}.{r['ref']}.ecsv"
  try:
   s=summary_read(f); pole=unit(icrs(float(s['pole.ra']),float(s['pole.dec'])))
   rows=[];hdr=None
   for ln in tf.read_text().splitlines():
    if ln.startswith('#') or not ln.strip():continue
    z=[x.strip() for x in ln.split(',')]
    if hdr is None:hdr=z
    else:rows.append(dict(zip(hdr,z)))
   if len(rows)<3:continue
   i=len(rows)//2; a=icrs(rows[i-1]['ra'],rows[i-1]['dec']);b=icrs(rows[i+1]['ra'],rows[i+1]['dec']);local=unit(cross(a,b));e=angle(pole,local);vals.append(e)
   if e>5:bad.append((r['name'],e))
  except Exception as ex:bad.append((r['name'],str(ex)))
 return {'available':True,'n_compared':len(vals),'median_heliocentric_midpole_vs_summary_deg':statistics.median(vals) if vals else None,'max_deg':max(vals) if vals else None,'n_gt_5deg':sum(x>5 for x in vals),'anomalies':sorted(bad,key=lambda x:x[1] if isinstance(x[1],float) else 1e9)[:20]}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--galstreams-root',default=None);ap.add_argument('--out',default=str(ROOT/'verification/astropy_coordinate_audit.json'));args=ap.parse_args()
 base=parse_baseline();cur=parse_current();
 allrows=[]
 for r in base:
  if r.get('special'):allrows.append({'name':r['name'],'special':True,'simp':r['axis'],'ast':r['axis'],'err':0.0});continue
  a=axis_from(r,lambda ra,de,d:gc_simplified(ra,de,d));b=axis_from(r,lambda ra,de,d:gc_astropy_geometry(ra,de,d));allrows.append({'name':r['name'],'special':False,'simp':a,'ast':b,'err':angle(a,b)})
 # Match the catalogue's fixed pole for the multi-wrap Sagittarius stream.
 diffs=[]; rowscur=[]
 for r in cur:
  a=current_axis(r,gc_simplified)
  b=current_axis(r,gc_astropy_geometry)
  e=angle(a,b)
  diffs.append(e)
  rowscur.append({'name':r['name'],'simp':a,'ast':b,'err':e})
 def one(rows,key):
  ax=[r[key] for r in rows]; t=(math.cos(math.radians(-60))*math.cos(math.radians(180)),0,math.sin(math.radians(-60)));return {'n':len(ax),'fixed_count':sum(abs(dot(v,t))>=C for v in ax),'scan_max':maxscan(ax)[0]}
 # R/z sensitivity and Sagittarius fixed pole handling
 sens={}
 for R,z in [(8.1,.027),(8.122,.0208),(8.5,0.0)]:
  ax=[]
  for r in base:
   if r.get('special'):ax.append(r['axis'])
   else:ax.append(axis_from(r,lambda ra,de,d,R=R,z=z:gc_astropy_geometry(ra,de,d,R,z)))
  axc=[current_axis(r,lambda ra,de,d,R=R,z=z:gc_astropy_geometry(ra,de,d,R,z)) for r in cur]
  sens[f'R{R}_z{z}']={'baseline':one([{'ast':v} for v in ax],'ast'),'current':one([{'ast':v} for v in axc],'ast')}
 out={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'astropy_environment':{'system_astropy_importable':False,'swift_astropy_importable':False,'public_reference':'https://docs.astropy.org/en/stable/coordinates/galactocentric.html','latest_v4_parameters':{'galcen_distance_kpc':8.122,'z_sun_kpc':.0208,'roll_deg':0.0,'x_axis':'from projected Sun to Galactic center'}},'geometry':{'simplified':'x=-R+d*g_x,y=d*g_y,z=zsun+d*g_z','astropy':'theta=asin(zsun/R); x=cos(theta)*d*g_x+sin(theta)*d*g_z-R*cos(theta); y=d*g_y; z=-sin(theta)*d*g_x+cos(theta)*d*g_z+R*sin(theta)'},'baseline':{'n':len(base),'median_error_deg':statistics.median([r['err'] for r in allrows]),'max_error_deg':max(r['err'] for r in allrows),'n_gt_1deg':sum(r['err']>1 for r in allrows),'anomalies':sorted([(r['name'],r['err']) for r in allrows],key=lambda x:x[1],reverse=True)[:10],'simplified_stats':one([{'ast':r['simp']} for r in allrows],'ast'),'astropy_stats':one([{'ast':r['ast']} for r in allrows],'ast')},'current':{'n':len(cur),'median_error_deg':statistics.median(diffs),'max_error_deg':max(diffs),'n_gt_1deg':sum(x>1 for x in diffs),'anomalies':sorted([(r['name'],r['err']) for r in rowscur],key=lambda x:x[1],reverse=True)[:10],'simplified_stats':one([{'ast':r['simp']} for r in rowscur],'ast'),'astropy_stats':one([{'ast':r['ast']} for r in rowscur],'ast')},'R_z_sensitivity':sens,'sagittarius':{'method':'fixed Law (2010) pole (273.8,-14.5) from Riley-Strigari Section 3.1; no two-point cross product'},'galstreams_track_audit':track_pole_audit(args.galstreams_root,cur)}
 index, = [i for i,r in enumerate(cur) if r['name']=='Sagittarius']
 alternative = {}
 for key, geometry in [('simp',gc_simplified),('ast',gc_astropy_geometry)]:
  endpoint = axis_from(cur[index], geometry)
  rows = rowscur.copy()
  rows[index] = {key:endpoint}
  alternative[key] = one(rows,key)
  alternative[key]['distance_from_law_deg'] = angle(rowscur[index][key], endpoint)
 out['sagittarius']['endpoint_alternative_current_only'] = alternative
 Path(args.out).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
