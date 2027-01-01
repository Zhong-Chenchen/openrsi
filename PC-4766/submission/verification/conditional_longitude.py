#!/usr/bin/env python3
"""Independent longitude randomization preserving each observed projective |b|.

This is an auxiliary null for the fixed original direction. It is not a fitted
survey selection function: each observed absolute latitude is held fixed while
longitude is independently uniform.
"""
import csv,json,math,random
from pathlib import Path
from longitude_null import poisson_binomial_tail, prob_hit
ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((ROOT/'data/current_catalog.csv').open()))
C=.8; B0=math.radians(60.0); N=len(rows); OBS=32; REPS=2000; SEED=4766603
beta_deg=[abs(float(r['b'])) for r in rows]; br=[math.radians(x) for x in beta_deg]
A=[math.cos(q)*math.cos(B0) for q in br]; B=[-math.sin(q)*math.sin(B0) for q in br]
p=[prob_hit(a,b,C) for a,b in zip(A,B)]
exact_tail=poisson_binomial_tail(p,OBS);expected=sum(p)
# Regularized incomplete beta and bisection quantile, standard-library only.
def betacf(a,b,x):
 qab=a+b;qap=a+1;qam=a-1;c=1.0;d=1-qab*x/qap
 if abs(d)<3e-30:d=3e-30
 d=1/d;h=d
 for m in range(1,200):
  m2=2*m;aa=m*(b-m)*x/((qam+m2)*(a+m2));d=1+aa*d
  if abs(d)<3e-30:d=3e-30
  c=1+aa/c
  if abs(c)<3e-30:c=3e-30
  d=1/d;h*=d*c;aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2));d=1+aa*d
  if abs(d)<3e-30:d=3e-30
  c=1+aa/c
  if abs(c)<3e-30:c=3e-30
  d=1/d;delta=d*c;h*=delta
  if abs(delta-1)<3e-14:break
 return h
def betai(a,b,x):
 if x<=0:return 0.0
 if x>=1:return 1.0
 bt=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log1p(-x))
 if x<(a+1)/(a+b+2):return bt*betacf(a,b,x)/a
 return 1-bt*betacf(b,a,1-x)/b
def beta_ppf(q,a,b):
 if q<=0:return 0.0
 if q>=1:return 1.0
 lo,hi=0.0,1.0
 for _ in range(90):
  mid=(lo+hi)/2
  if betai(a,b,mid)<q:lo=mid
  else:hi=mid
 return (lo+hi)/2
rng=random.Random(SEED);exceed=0;counts=[]
for _ in range(REPS):
 k=0
 for a,b in zip(A,B):
  l=rng.random()*2*math.pi;x=a*math.cos(l-math.pi)+b
  if abs(x)>=C-1e-12:k+=1
 counts.append(k);exceed += k>=OBS
lo=0.0 if exceed==0 else beta_ppf(.025,exceed,REPS-exceed+1)
hi=1.0 if exceed==REPS else beta_ppf(.975,exceed+1,REPS-exceed)
out={'n':N,'repetitions':REPS,'seed':SEED,'kept_quantity':'projective absolute pole latitude |b|; longitude randomized iid U(0,2pi)','observed_fixed_count':OBS,'conditional_expected_count':expected,'poisson_binomial_exact_tail_ge_observed':exact_tail,'mc_exceed_count':exceed,'mc_exceed_fraction':exceed/REPS,'mc_clopper_pearson_95':[lo,hi],'count_min':min(counts),'count_max':max(counts),'count_mean':sum(counts)/REPS,'count_median':sorted(counts)[REPS//2],'count_histogram':{str(k):counts.count(k) for k in sorted(set(counts))}}
print(json.dumps(out,indent=2));(ROOT/'verification/conditional_longitude_2000.json').write_text(json.dumps(out,indent=2))
