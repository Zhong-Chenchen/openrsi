import math,numpy as np
from scan import reduced,entropy,concurrence,eof_from_c
p=np.array([.4375,.4125,.1125,.0375]); bells=[np.array([1,0,0,1],complex)/math.sqrt(2),np.array([1,0,0,-1],complex)/math.sqrt(2),np.array([0,1,1,0],complex)/math.sqrt(2),np.array([0,1,-1,0],complex)/math.sqrt(2)]
def eval_seed(seed):
 rng=np.random.default_rng(seed); X=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4));Q,R=np.linalg.qr(X);ph=np.diag(R)/np.maximum(np.abs(np.diag(R)),1e-300);U=Q@np.diag(np.conj(ph)); psi=np.zeros(32,complex)
 for k in range(4):
  v=U[:,k]
  for a,amp in enumerate(bells[k]):
   for bnew,coef in enumerate(v): psi[(a<<3)|(bnew<<1)] += math.sqrt(p[k])*amp*coef
 dims=(2,)*5;E=entropy(reduced(psi,dims,(0,1)));es=np.array([[eof_from_c(concurrence(reduced(psi,dims,(i,2+j)))) for j in range(3)] for i in range(2)]);return int(np.count_nonzero(es>1e-6))+float(np.sum(es)),seed,E,es,psi
best=(-1,None)
for s in range(3000):
 r=eval_seed(s)
 if r[0]>best[0]:best=(r[0],r)
print('score',best[0],'seed',best[1][1],'E',best[1][2]);print(best[1][3])

