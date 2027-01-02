import math
import random

a=1.3608021083178212

def G(s):
    k=math.floor(s+1e-12); r=max(0.0,s-k)
    return k+r**a

def g(s): return G(s)**(1/a)

best=(-1,None)
for _ in range(2000000):
    H=random.random()
    # 2-5 branches, choose p
    n=random.randint(2,5)
    ws=[random.expovariate(1) for _ in range(n)]; z=sum(ws); ws=[w/z for w in ws]
    xs=[2.999*random.random() for _ in range(n)]
    S=H+sum(p*x for p,x in zip(ws,xs))
    if S>4: continue
    lhs=H**a+(sum(p*g(x) for p,x in zip(ws,xs)))**a
    gap=lhs-G(S)
    if gap>best[0]: best=(gap,(H,ws,xs,S,lhs,G(S)))
print(best)

