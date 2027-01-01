#!/usr/bin/env python3
"""Reproduce PC-4766 baseline and current-catalog pole tests.

Only Python's standard library is needed for observed calculations. If numpy is
available, --mc uses a vectorised exact small-circle scan for isotropic calibration.
All paths are resolved relative to this file.
"""
from __future__ import annotations
import argparse, csv, json, math, random, itertools, statistics, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
C=0.8
THETA=math.degrees(math.acos(C))
R_SUN=8.122
Z_SUN=0.0208
MAT=((-0.0548755604162154,-0.8734370902348850,-0.4838350155487132),(0.4941094278755837,-0.4448296299600112,0.7469822444972189),(-0.8676661490190047,-0.1980763734312015,0.4559837761750669))
TARGET=(math.cos(math.radians(-60))*math.cos(math.radians(180)),0.0,math.sin(math.radians(-60)))
DISK_NAMES={'ACS','EBS','Monoceros','Yangtze'}
MERGE_GROUPS=(frozenset(('GD-1','Kshir')),frozenset(('Jhelum-a','Jhelum-b')),frozenset(('PS1-D','Sangarius','Scamander')))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def unit(a):
 n=norm(a)
 if n==0: raise ValueError('zero vector')
 return tuple(x/n for x in a)
def vec_lb(l,b):
 l,b=math.radians(float(l)),math.radians(float(b));return (math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))
def icrs(ra,dec):
 a,b=math.radians(ra),math.radians(dec);return (math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))
def gal_from_icrs(ra,dec):
 v=icrs(ra,dec);return tuple(sum(MAT[i][j]*v[j] for j in range(3)) for i in range(3))
def gc(ra,dec,d):
 g=gal_from_icrs(ra,dec);return (-R_SUN+d*g[0],d*g[1],d*g[2]+Z_SUN)
def read_csv(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
def fnum(x):
 if x in (None,'','None','nan','NaN'):return None
 return float(x)
def axis_record(r):
    if 'l' in r:
        return vec_lb(float(r['l']),float(r['b']))
    return vec_lb(float(r['published_l']),float(r['published_b']))
def baseline_axes(rows,published=True):
 out=[]
 for r in rows:
  if r['name']=='Sagittarius':out.append(vec_lb(r['published_l'],r['published_b']));continue
  if published:out.append(vec_lb(r['published_l'],r['published_b']))
  else:
   a=gc(float(r['ra1']),float(r['dec1']),float(r['d1']));b=gc(float(r['ra2']),float(r['dec2']),float(r['d2']));out.append(unit(cross(a,b)))
 return out
def scan_candidates(axes):
 cand=list(axes)
 for i,a in enumerate(axes):
  for b in axes[:i]:
   cr=cross(a,b);nn=norm(cr)
   if nn<1e-12:continue
   n=tuple(x/nn for x in cr);ab=dot(a,b);det=1-ab*ab
   if det<1e-12:continue
   for sa,sb in itertools.product((-1,1),repeat=2):
    al=(C*sa-ab*C*sb)/det;be=(C*sb-ab*C*sa)/det;x0=tuple(al*a[k]+be*b[k] for k in range(3));q=dot(x0,x0)
    if q>1+1e-10:continue
    h=math.sqrt(max(0.0,1.0-q));cand.append(tuple(x0[k]+h*n[k] for k in range(3)));cand.append(tuple(x0[k]-h*n[k] for k in range(3)))
 return [unit(x) for x in cand]
def max_scan(axes):
 cand=scan_candidates(axes);best=-1;bestv=None;ties=0
 for x in cand:
  k=sum(abs(dot(x,a))>=C-1e-12 for a in axes)
  if k>best:best,bestv,ties=k,x,1
  elif k==best:ties+=1
 l=math.degrees(math.atan2(bestv[1],bestv[0]))%360;b=math.degrees(math.asin(bestv[2]))
 return {'max_count':best,'direction_l_deg':l,'direction_b_deg':b,'candidate_count':len(cand),'ties':ties}
def max_scan_numpy(axes):
 try:import numpy as np
 except Exception:return max_scan(axes)
 A=np.asarray(axes,float);cand=[*A];n=len(A)
 for i in range(n):
  a=A[i]
  for j in range(i):
   b=A[j];cr=np.cross(a,b);nn=np.linalg.norm(cr)
   if nn<1e-12:continue
   z=cr/nn;ab=float(a@b);det=1-ab*ab
   if det<1e-12:continue
   for sa,sb in itertools.product((-1,1),repeat=2):
    al=(C*sa-ab*C*sb)/det;be=(C*sb-ab*C*sa)/det;x0=al*a+be*b;q=float(x0@x0)
    if q>1+1e-10:continue
    h=math.sqrt(max(0.0,1.0-q));cand.append(x0+h*z);cand.append(x0-h*z)
 X=np.asarray(cand,float);X/=np.linalg.norm(X,axis=1)[:,None];counts=(np.abs(X@A.T)>=C-1e-12).sum(axis=1);best=int(counts.max());idx=int(np.flatnonzero(counts==best)[0]);v=tuple(float(x) for x in X[idx])
 return {'max_count':best,'direction_l_deg':math.degrees(math.atan2(v[1],v[0]))%360,'direction_b_deg':math.degrees(math.asin(v[2])),'candidate_count':len(cand),'ties':int((counts==best).sum())}
def bin_tail(n,k,p=.2):return sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))
def count_fixed(axes):return sum(abs(dot(a,TARGET))>=C-1e-12 for a in axes)
def report_set(label,records):
    axes=[axis_record(r) for r in records];fixed=count_fixed(axes);scan=max_scan(axes)
    w=vec_lb(scan['direction_l_deg'],scan['direction_b_deg'])
    return {'label':label,'n':len(records),'fixed_count':fixed,'fixed_binomial_tail_p':bin_tail(len(records),fixed) if records else None,'scan':scan,'fixed_hit_names':[r['name'] for r,a in zip(records,axes) if abs(dot(a,TARGET))>=C-1e-12],'scan_hit_names':[r['name'] for r,a in zip(records,axes) if abs(dot(a,w))>=C-1e-12]}
def merged_records(records):
 used=set();out=[]
 for group in MERGE_GROUPS:
  q=[r for r in records if r['name'] in group]
  if not q:continue
  base=axis_record(q[0]);s=list(base)
  for r in q[1:]:
   z=axis_record(r);sg=1 if dot(base,z)>=0 else -1;s=[s[k]+sg*z[k] for k in range(3)]
  z=unit(s);l=math.degrees(math.atan2(z[1],z[0]))%360;b=math.degrees(math.asin(z[2]));x=dict(q[0]);x['name']='+'.join(sorted(group));x['l']=str(l);x['b']=str(b);out.append(x);used.update(r['name'] for r in q)
 for r in records:
  if r['name'] not in used:out.append(r)
 return out
def rotate_small(v,sigma_deg,rng):
 if sigma_deg<=0:return v
 z=(0.0,0.0,1.0) if abs(v[2])<.9 else (1.0,0.0,0.0);e1=unit(cross(z,v));e2=cross(v,e1);a=rng.gauss(0,math.radians(sigma_deg));b=rng.gauss(0,math.radians(sigma_deg));return unit(tuple(v[k]+a*e1[k]+b*e2[k] for k in range(3)))
def propagated_baseline(rows,draws,seed):
 rng=random.Random(seed);result=[]
 for r in rows:
  if r['name']=='Sagittarius':result.append({'name':r['name'],'draws':0,'hits':0,'p_hit':0.0});continue
  hits=0;dtheta=float(r['dtheta'] or 0)
  for _ in range(draws):
   e1=rotate_small(icrs(float(r['ra1']),float(r['dec1'])),dtheta,rng);e2=rotate_small(icrs(float(r['ra2']),float(r['dec2'])),dtheta,rng)
   def p_from_icrs(e,d):
    g=tuple(sum(MAT[i][j]*e[j] for j in range(3)) for i in range(3));return (-R_SUN+d*g[0],d*g[1],d*g[2]+Z_SUN)
   d1=max(1e-6,rng.gauss(float(r['d1']),float(r['d1_sigma'] or 0)));d2=max(1e-6,rng.gauss(float(r['d2']),float(r['d2_sigma'] or 0)));axis=unit(cross(p_from_icrs(e1,d1),p_from_icrs(e2,d2)))
   if abs(dot(axis,TARGET))>=C:hits+=1
  result.append({'name':r['name'],'draws':draws,'hits':hits,'p_hit':hits/draws})
 p=[x['p_hit'] for x in result];return {'seed':seed,'draws_per_anchor_pair':draws,'sum_p_hit':sum(p),'n_p_gt_half':sum(x>.5 for x in p),'members':result}
def propagated_current(records,draws,seed):
 rng=random.Random(seed);out=[]
 for r in records:
  sigma=max(.5,abs(fnum(r.get('width_phi2')) or 0.0));hits=0;e1=icrs(float(r['end_o.ra']),float(r['end_o.dec']));e2=icrs(float(r['end_f.ra']),float(r['end_f.dec']));d1=float(r['end_o.distance']);d2=float(r['end_f.distance'])
  for _ in range(draws):
   a=rotate_small(e1,sigma,rng);b=rotate_small(e2,sigma,rng)
   def p_from_icrs(e,d):
    g=tuple(sum(MAT[i][j]*e[j] for j in range(3)) for i in range(3));return (-R_SUN+d*g[0],d*g[1],d*g[2]+Z_SUN)
   aa=p_from_icrs(a,max(1e-6,rng.gauss(d1,.1*d1)));bb=p_from_icrs(b,max(1e-6,rng.gauss(d2,.1*d2)))
   if abs(dot(unit(cross(aa,bb)),TARGET))>=C:hits+=1
  out.append({'name':r['name'],'draws':draws,'hits':hits,'p_hit':hits/draws,'sigma_angle_deg':sigma,'distance_sigma_fraction':.1})
 return {'seed':seed,'draws_per_stream':draws,'distance_prior':'normal sigma=0.10*d (stress test; not a published posterior)','sum_p_hit':sum(x['p_hit'] for x in out),'n_p_gt_half':sum(x['p_hit']>.5 for x in out),'members':out}
def isotropic_calibration(ns,reps,seed):
 if reps<=0:return {'available':False,'reps':0}
 try:import numpy as np
 except Exception:return {'available':False,'reason':'numpy unavailable'}
 rng=np.random.default_rng(seed);vals=[]
 for _ in range(reps):
  a=rng.normal(size=(ns,3));a/=np.linalg.norm(a,axis=1)[:,None];vals.append(max_scan_numpy([tuple(x) for x in a])['max_count'])
 return {'available':True,'n':ns,'reps':reps,'seed':seed,'min':min(vals),'median':statistics.median(vals),'max':max(vals),'mean':statistics.mean(vals),'tail_ge_25':sum(v>=25 for v in vals)/reps,'tail_ge_46':sum(v>=46 for v in vals)/reps,'histogram':{str(k):vals.count(k) for k in sorted(set(vals))}}
def selection_strata(records):
 def gb(ra,dec):
  g=gal_from_icrs(float(ra),float(dec));return math.degrees(math.asin(g[2]))
 specs=[('min_endpoint_d<10_kpc',lambda r:min(float(r['end_o.distance']),float(r['end_f.distance']))<10),('min_endpoint_d>=10_kpc',lambda r:min(float(r['end_o.distance']),float(r['end_f.distance']))>=10),('any_endpoint_|b|<30deg',lambda r:min(abs(gb(r['end_o.ra'],r['end_o.dec'])),abs(gb(r['end_f.ra'],r['end_f.dec'])))<30),('both_endpoints_|b|>=30deg',lambda r:min(abs(gb(r['end_o.ra'],r['end_o.dec'])),abs(gb(r['end_f.ra'],r['end_f.dec'])))>=30)]
 out=[]
 for label,fn in specs:
  q=[r for r in records if fn(r)];k=count_fixed([axis_record(r) for r in q]);out.append({'label':label,'n':len(q),'fixed_count':k,'fixed_binomial_tail_p':bin_tail(len(q),k) if q else None})
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--mc64',type=int,default=50);ap.add_argument('--mc141',type=int,default=20);ap.add_argument('--uncertainty-draws',type=int,default=2000);ap.add_argument('--out',default=str(ROOT/'results.json'));args=ap.parse_args();t0=time.time()
 base=read_csv(DATA/'baseline_streams.csv');cur=read_csv(DATA/'current_catalog.csv');sets=[]
 sets.append(report_set('Riley-Strigari central published axes (64)',base));sets.append(report_set('galstreams v1.2 all enabled unique names (141)',cur));sets.append(report_set('all enabled excluding explicit disk/warp names',[r for r in cur if r['name'] not in DISK_NAMES]));sets.append(report_set('earliest discovery <=2020 (baseline-era)',[r for r in cur if fnum(r.get('earliest_ref_year')) is not None and fnum(r['earliest_ref_year'])<=2020]));sets.append(report_set('earliest discovery >=2021 (new-discovery holdout)',[r for r in cur if fnum(r.get('earliest_ref_year')) is not None and fnum(r['earliest_ref_year'])>=2021]));sets.append(report_set('strict InfoFlags distance+PM+RV (111)',[r for r in cur if r.get('infoflags','')[1:4]=='111']));sets.append(report_set('non-disk earliest<=2020 merged sensitivity',merged_records([r for r in cur if r['name'] not in DISK_NAMES and fnum(r.get('earliest_ref_year')) is not None and fnum(r['earliest_ref_year'])<=2020])));sets.append(report_set('non-disk all merged sensitivity',merged_records([r for r in cur if r['name'] not in DISK_NAMES])))
 pub=baseline_axes(base,True);rec=baseline_axes(base,False);errs=[math.degrees(math.acos(max(-1,min(1,abs(dot(a,b)))))) for a,b in zip(pub,rec)];propb=propagated_baseline(base,args.uncertainty_draws,4766001);propc=propagated_current(cur,args.uncertainty_draws,4766002)
 out={'generated_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'threshold':{'dot':C,'angle_deg':THETA,'axis_is_undirected':True,'target_l_deg':180.0,'target_b_deg':-60.0},'source_data':{'baseline_csv':'data/baseline_streams.csv','current_csv':'data/current_catalog.csv','galstreams_revision':'6a304c05bea7f774390a11082ea127719e99b70a'},'baseline_coordinate_audit':{'max_axis_error_deg':max(errs),'median_axis_error_deg':statistics.median(errs),'n_axis_error_lt_1deg':sum(e<1 for e in errs),'recomputed_fixed_count':count_fixed(rec),'published_fixed_count':count_fixed(pub),'errors_deg':dict(zip([r['name'] for r in base],errs))},'sets':sets,'selection_strata':selection_strata(cur),'uncertainty_propagation':{'baseline':propb,'current_stress':propc},'isotropic_scan_calibration':{'n64':isotropic_calibration(64,args.mc64,4766601),'n141':isotropic_calibration(141,args.mc141,4766602)},'runtime_seconds':time.time()-t0}
 Path(args.out).write_text(json.dumps(out,indent=2,ensure_ascii=False));
 with (ROOT/'results_table.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['set','n','fixed_count','fixed_tail_p','scan_max','scan_l_deg','scan_b_deg'])
  for s in sets:w.writerow([s['label'],s['n'],s['fixed_count'],s['fixed_binomial_tail_p'],s['scan']['max_count'],s['scan']['direction_l_deg'],s['scan']['direction_b_deg']])
 print(json.dumps({'out':args.out,'runtime_seconds':out['runtime_seconds'],'sets':[(s['label'],s['n'],s['fixed_count'],s['scan']['max_count']) for s in sets],'baseline_sum_p':propb['sum_p_hit'],'current_stress_sum_p':propc['sum_p_hit']},indent=2))
if __name__=='__main__':main()
