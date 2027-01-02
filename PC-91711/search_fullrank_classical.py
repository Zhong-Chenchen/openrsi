import math
import numpy as np
from scan import reduced, entropy, concurrence, eof_from_c

def eval_seed(seed):
 rng=np.random.default_rng(seed); raw=rng.random(8); probs=raw/raw.sum(); X=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8)); Q,R=np.linalg.qr(X); phases=np.diag(R)/np.maximum(np.abs(np.diag(R)),1e-300); U=Q@np.diag(np.conj(phases)); psi=np.concatenate([math.sqrt(p)*U[:,x] for x,p in enumerate(probs)]); dims=(2,)*6; E=entropy(reduced(psi,dims,(0,1,2))); es=np.array([[eof_from_c(concurrence(reduced(psi,dims,(i,3+j)))) for j in range(3)] for i in range(3)]); a=1.3608021083178212; lhs=float(np.sum(es**a)); rhs=math.floor(E)+(E-math.floor(E))**a; return np.count_nonzero(es>1e-6)+lhs,seed,E,lhs,rhs,es,probs,psi
best=(-1,None)
for seed in range(2000):
 r=eval_seed(seed)
 if r[0]>best[0]: best=(r[0],r)
print('score',best[0]); print('seed,E,lhs,rhs',best[1][1:5]); print('e',best[1][5]); print('p',best[1][6]);

