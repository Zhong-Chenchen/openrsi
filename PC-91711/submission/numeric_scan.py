#!/usr/bin/env python3
import argparse, json, math, platform, sys, time
from pathlib import Path
import numpy as np
ALPHA_W = math.log(2.0) / (-math.log(-((2-math.sqrt(2))/4)*math.log2((2-math.sqrt(2))/4) - (1-(2-math.sqrt(2))/4)*math.log2(1-(2-math.sqrt(2))/4)))
xw=(2-math.sqrt(2))/4
hw=-xw*math.log2(xw)-(1-xw)*math.log2(1-xw)
ALPHA_W=math.log(2.0)/(-math.log(hw))
Y=np.array([[0,-1j],[1j,0]],complex); YY=np.kron(Y,Y)
def entropy(rho):
 vals=np.linalg.eigvalsh((rho+rho.conj().T)/2); vals=np.clip(vals.real,0,1); vals=vals[vals>1e-14]; return float(-np.sum(vals*np.log2(vals)))
def eof_two_qubit(rho):
 rho=(rho+rho.conj().T)/2; rt=rho@YY@rho.conj()@YY; ev=np.linalg.eigvals(rt)
 roots=np.sort(np.sqrt(np.clip(ev.real,0,None)))[::-1]; roots=np.pad(roots,(0,max(0,4-len(roots))))[:4]
 C=float(np.clip(roots[0]-np.sum(roots[1:]),0,1)); z=(1+math.sqrt(max(0,1-C*C)))/2
 return (float(-z*math.log2(z)-(1-z)*math.log2(1-z)) if z<1-1e-15 else 0.0), C
def pure_random(rng,dim):
 v=rng.normal(size=dim)+1j*rng.normal(size=dim); return v/np.linalg.norm(v)
def haar_unitary_columns(rng,d,k=2):
 z=rng.normal(size=(d,k))+1j*rng.normal(size=(d,k)); q,r=np.linalg.qr(z); phase=np.diag(r); phase=np.where(np.abs(phase)>0,phase/np.abs(phase),1); return q*phase.conj()
def reduced_pair(psi,N,i,j):
 t=psi.reshape([2]*N); rest=[q for q in range(N) if q not in (i,j)]; mat=np.transpose(t,[i,j]+rest).reshape(4,-1); return mat@mat.conj().T
def reduced_A(psi,m,n):
 mat=psi.reshape(2**m,2**n); return mat@mat.conj().T
def metrics(psi,m,n):
 E=entropy(reduced_A(psi,m,n)); es=[]; cs=[]
 for i in range(m):
  for j in range(m,m+n):
   e,c=eof_two_qubit(reduced_pair(psi,m+n,i,j)); es.append(e); cs.append(c)
 rows=[]
 for alpha in (ALPHA_W,2.0):
  rhs=math.floor(E)+(E-math.floor(E))**alpha; lhs=float(np.sum(np.array(es)**alpha)); rows.append(dict(alpha=alpha,lhs=lhs,rhs=rhs,margin=lhs-rhs))
 return dict(E=E,e=list(map(float,es)),concurrence=list(map(float,cs)),rows=rows)
def state_haar(rng,m,n): return pure_random(rng,2**(m+n))
def state_dicke(m,n,k):
 N=m+n; out=np.zeros(2**N,complex); inds=[x for x in range(2**N) if x.bit_count()==k]; out[inds]=1/math.sqrt(len(inds)); return out
def state_ghz(m,n):
 out=np.zeros(2**(m+n),complex); out[0]=out[-1]=1/math.sqrt(2); return out
def state_graph(m,n,kind):
 N=m+n; out=np.ones(2**N,complex)/math.sqrt(2**N); edges=[]
 if kind=='path': edges=[(q,q+1) for q in range(N-1)]
 elif kind=='cycle': edges=[(q,(q+1)%N) for q in range(N)]
 elif kind=='complete_bipartite': edges=[(i,m+j) for i in range(m) for j in range(n)]
 for x in range(2**N):
  phase=0
  for i,j in edges: phase ^= ((x>>(N-1-i))&1)&((x>>(N-1-j))&1)
  if phase: out[x]*=-1
 return out
def state_schmidt2(rng,m,n,p=None):
 if p is None: p=float(rng.uniform(.001,.999))
 a=haar_unitary_columns(rng,2**m,2); b=haar_unitary_columns(rng,2**n,2); psi=math.sqrt(p)*np.kron(a[:,0],b[:,0])+math.sqrt(1-p)*np.kron(a[:,1],b[:,1]); return psi/np.linalg.norm(psi),p
def state_paired(m,n,k=None):
 k=min(m,n) if k is None else min(k,m,n); N=m+n; out=np.zeros(2**N,complex)
 for x in range(2**N):
  ok=True
  for i in range(m):
   ai=(x>>(N-1-i))&1
   if i>=k and ai: ok=False
   if i<k and ai!=((x>>(N-1-(m+i)))&1): ok=False
  for j in range(k,n):
   if (x>>(N-1-(m+j)))&1: ok=False
  if ok: out[x]=1/math.sqrt(2**k)
 return out
def state_paired_product(m,n,probs):
 # Product of partially entangled cross-cut pairs. This family has an exact
 # reference E=sum h2(p_r) and e_{rr}=h2(p_r), useful near integer E.
 k=min(m,n); N=m+n; out=np.zeros(2**N,complex)
 for x in range(2**N):
  amp=1.0; ok=True
  for i in range(m):
   ai=(x>>(N-1-i))&1
   if i>=k:
    if ai: ok=False
   else:
    bj=(x>>(N-1-(m+i)))&1
    if ai!=bj: ok=False
    else:
     p=probs[i]; amp*=math.sqrt(p if ai==0 else 1-p)
  for j in range(k,n):
   if (x>>(N-1-(m+j)))&1: ok=False
  if ok: out[x]=amp
 return out/np.linalg.norm(out)
def add_sample(records,family,m,n,idx,psi,extra=None):
 rec=metrics(psi,m,n); rec.update(family=family,m=m,n=n,index=idx); rec.update(extra or {}); records.append(rec)
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--seed',type=int,default=91711); ap.add_argument('--haar',type=int,default=3000); ap.add_argument('--schmidt',type=int,default=1500); ap.add_argument('--out',default='numeric_scan_output.json'); args=ap.parse_args()
 started=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()); rng=np.random.default_rng(args.seed); records=[]; failures=[]; dims=[(2,2),(2,3),(3,2),(3,3)]
 for m,n in dims:
  for s in range(args.haar):
   try: add_sample(records,'haar',m,n,s,state_haar(rng,m,n))
   except Exception as exc: failures.append(dict(family='haar',m=m,n=n,index=s,error=repr(exc)))
 for m,n in dims:
  N=m+n
  for k in range(N+1): add_sample(records,'dicke',m,n,k,state_dicke(m,n,k))
  add_sample(records,'ghz',m,n,0,state_ghz(m,n))
  for kind in ('path','cycle','complete_bipartite'): add_sample(records,'graph_'+kind,m,n,0,state_graph(m,n,kind))
  for k in range(1,min(m,n)+1): add_sample(records,'paired',m,n,k,state_paired(m,n,k),dict(k=k))
  for s in range(max(100,args.schmidt//4)):
   probs=rng.beta(.35,.35,size=min(m,n)); add_sample(records,'paired_product',m,n,s,state_paired_product(m,n,probs),dict(probs=list(map(float,probs))))
  for s in range(args.schmidt):
   try:
    psi,p=state_schmidt2(rng,m,n); add_sample(records,'schmidt2',m,n,s,psi,dict(p=p))
   except Exception as exc: failures.append(dict(family='schmidt2',m=m,n=n,index=s,error=repr(exc)))
  for s in range(max(100,args.schmidt//10)):
   try:
    p=float(rng.beta(.35,.35)); psi,_=state_schmidt2(rng,m,n,p); add_sample(records,'schmidt2_extreme',m,n,s,psi,dict(p=p))
   except Exception as exc: failures.append(dict(family='schmidt2_extreme',m=m,n=n,index=s,error=repr(exc)))
 max_by={}; counter=[]
 for r in records:
  for row in r['rows']:
   key=(r['family'],r['m'],r['n'],row['alpha'])
   if key not in max_by or row['margin']>max_by[key]['margin']: max_by[key]=dict(margin=row['margin'],record=r,row=row)
   if row['margin']>2e-10: counter.append(dict(record=r,row=row))
 summary=[]
 for key,v in sorted(max_by.items(),key=lambda kv:str(kv[0])):
  summary.append(dict(family=key[0],m=key[1],n=key[2],alpha=key[3],max_margin=v['margin'],E=v['record']['E'],e=v['record']['e'],index=v['record']['index'],p=v['record'].get('p'),k=v['record'].get('k')))
 result=dict(started_utc=started,finished_utc=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),python=sys.version,numpy=np.__version__,platform=platform.platform(),seed=args.seed,alpha_W=ALPHA_W,dimensions=dims,haar_per_dim=args.haar,schmidt_per_dim=args.schmidt,records=len(records),failures=failures,counterexamples=counter,summary=summary)
 Path(args.out).write_text(json.dumps(result,indent=2,sort_keys=True)); print(json.dumps({k:result[k] for k in ('started_utc','finished_utc','python','numpy','seed','alpha_W','records','failures','counterexamples')},indent=2)); print('TOP_MAX_MARGINS')
 for row in sorted(summary,key=lambda z:z['max_margin'],reverse=True)[:40]: print(json.dumps(row,sort_keys=True))
if __name__=='__main__': main()
