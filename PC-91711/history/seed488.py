"""Historical example, superseded. From PC-91711 use PYTHONPATH=. python -B history/seed488.py."""
import math
import numpy as np
from scan import reduced, entropy, concurrence, eof_from_c

def state(seed=488):
    rng=np.random.default_rng(seed)
    # Non-factorizable rank-four Schmidt spectrum on A's computational basis.
    probs=np.array([0.4,0.3,0.2,0.1,0,0,0,0.0])
    X=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8))
    Q,R=np.linalg.qr(X)
    phases=np.diag(R)/np.maximum(np.abs(np.diag(R)),1e-300)
    U=Q @ np.diag(np.conj(phases))
    # columns U|x> are Bob Schmidt vectors
    psi=np.zeros(64,dtype=complex)
    for x,p in enumerate(probs):
        if p:
            # A basis index x, B amplitudes are column x
            psi[x*8:(x+1)*8]+=math.sqrt(p)*U[:,x]
    return psi,probs,U

def main():
    psi,p,U=state(); dims=(2,)*6
    E=entropy(reduced(psi,dims,(0,1,2))); es=np.zeros((3,3))
    for i in range(3):
      for j in range(3): es[i,j]=eof_from_c(concurrence(reduced(psi,dims,(i,3+j))))
    a=math.log(2)/(-math.log((-((2-math.sqrt(2))/4)*math.log2((2-math.sqrt(2))/4)-(1-(2-math.sqrt(2))/4)*math.log2(1-(2-math.sqrt(2))/4))))
    k=math.floor(E); rhs=k+(E-k)**a; lhs=float(np.sum(es**a))
    print('E',repr(E),'lhs',repr(lhs),'rhs',repr(rhs),'gap',repr(lhs-rhs))
    print('e matrix\n',np.array2string(es,precision=12))
    print('A spectrum',p)
    print('state amplitudes real/imag')
    for idx,z in enumerate(psi):
      if abs(z)>1e-12: print(idx,repr(float(z.real)),repr(float(z.imag)))

if __name__=='__main__': main()
