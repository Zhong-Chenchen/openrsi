import math, numpy as np
from scan import reduced, entropy, concurrence, eof_from_c
indices=[0,1,4,7]
def eval_seed(seed):
 rng=np.random.default_rng(seed); probs=np.array([.4,.3,.2,.1]); X=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8)); Q,R=np.linalg.qr(X); ph=np.diag(R)/np.maximum(np.abs(np.diag(R)),1e-300); U=Q@np.diag(np.conj(ph)); psi=np.zeros(64,dtype=complex)
 for x,p in zip(indices,probs): psi[x*8:(x+1)*8]=math.sqrt(p)*U[:,x]
 dims=(2,)*6; E=entropy(reduced(psi,dims,(0,1,2))); es=np.array([[eof_from_c(concurrence(reduced(psi,dims,(i,3+j)))) for j in range(3)] for i in range(3)]); count=int(np.count_nonzero(es>1e-6)); nonmatch=count>0 and any(np.count_nonzero(es[i]>1e-6)>1 for i in range(3))
 return (count + 10*nonmatch + float(np.sum(es))),seed,E,es,psi
best=(-1,None)
for s in range(5000):
 r=eval_seed(s)
 if r[0]>best[0]: best=(r[0],r)
print('score',best[0],'seed',best[1][1],'E',best[1][2]); print(best[1][3])

