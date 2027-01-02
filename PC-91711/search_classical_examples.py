import math
import numpy as np
from scan import reduced, entropy, concurrence, eof_from_c

def eval_seed(seed):
 rng=np.random.default_rng(seed); probs=np.array([.4,.3,.2,.1,0,0,0,0]); X=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8)); Q,R=np.linalg.qr(X); phases=np.diag(R)/np.maximum(np.abs(np.diag(R)),1e-300); U=Q@np.diag(np.conj(phases)); psi=np.concatenate([math.sqrt(p)*U[:,x] if p else np.zeros(8,dtype=complex) for x,p in enumerate(probs)])
 dims=(2,)*6; E=entropy(reduced(psi,dims,(0,1,2))); es=np.array([[eof_from_c(concurrence(reduced(psi,dims,(i,3+j)))) for j in range(3)] for i in range(3)]); a=1.3608021083178212; lhs=float(np.sum(es**a)); rhs=math.floor(E)+(E-math.floor(E))**a; return lhs,E,es,psi,U
best=(-1,None)
for seed in range(1000):
 lhs,E,es,psi,U=eval_seed(seed); score=np.count_nonzero(es>1e-6)+lhs
 if score>best[0]: best=(score,(seed,lhs,E,es))
print(best)

