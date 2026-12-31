"""Exact finite checks for weighted all-spanning-tree edge-ratio mixtures.

The script deliberately checks both the valid claims (normalization and node
marginals) and the common overclaim that an input edge pair table remains the
mixture's final pair table.
"""
from itertools import combinations, product
import numpy as np


def pair_mass(pu, pv, p11):
    return np.array([[1-pu-pv+p11, pv-p11], [pu-p11, p11]], float)


def trees(vertices, edges):
    out=[]
    for es in combinations(edges, len(vertices)-1):
        seen={vertices[0]}
        changed=True
        while changed:
            changed=False
            for i,j in es:
                if i in seen and j not in seen:
                    seen.add(j); changed=True
                elif j in seen and i not in seen:
                    seen.add(i); changed=True
        if len(seen)==len(vertices): out.append(es)
    return out


def tau(vertices, edges, edge_values):
    n=len(vertices); root=vertices[-1]
    idx={v:i for i,v in enumerate(vertices if root is None else [v for v in vertices if v != root])}
    L=np.zeros((n-1,n-1))
    for i,j in edges:
        a=edge_values[(i,j)]
        if i != root: L[idx[i],idx[i]] += a
        if j != root: L[idx[j],idx[j]] += a
        if i != root and j != root:
            L[idx[i],idx[j]] -= a; L[idx[j],idx[i]] -= a
    return float(np.linalg.det(L))

# Three binary cities. Each edge ratio has unit p_i and p_j marginals.
vertices=[0,1,2]
p=[.5,.5,.5]
P={(0,1):pair_mass(.5,.5,.30),(1,2):pair_mass(.5,.5,.25),(0,2):pair_mass(.5,.5,.40)}
R={e:P[e]/.25 for e in P}
edges=list(P)
w={e:1.0 for e in edges}
Ts=trees(vertices,edges)
assert len(Ts)==3
rows=[]
for x in product([0,1], repeat=3):
    base=np.prod([p[i] for i in vertices])
    tree_vals=[]
    for T in Ts:
        val=base
        for i,j in T: val *= R[(i,j)][x[i],x[j]]
        tree_vals.append(val)
    numerator=sum(np.prod([w[e] for e in T])*v for T,v in zip(Ts,tree_vals))
    denominator=sum(np.prod([w[e] for e in T]) for T in Ts)
    rows.append((x, numerator/denominator))
assert abs(sum(prob for _,prob in rows)-1) < 1e-14
for i in vertices:
    assert abs(sum(prob for x,prob in rows if x[i]==1)-p[i]) < 1e-14
print('3-node normalization=1 and all three node marginals preserved')
for i,j in edges:
    got=sum(prob for x,prob in rows if x[i]==1 and x[j]==1)
    print('edge', (i,j), 'input_P11=%.12f mixture_P11=%.12f delta=%.12f' % (P[(i,j)][1,1],got,got-P[(i,j)][1,1]))

# A sparse four-node graph. Check determinant equals explicit spanning-tree sum.
vertices4=[0,1,2,3]
edges4=[(0,1),(1,2),(2,3),(0,3),(0,2)]
w4={(0,1):.7,(1,2):1.2,(2,3):.8,(0,3):.9,(0,2):.5}
Ts4=trees(vertices4,edges4)
for edge_values in [w4, {e:w4[e]*(1+0.1*idx) for idx,e in enumerate(edges4)}]:
    enum=sum(np.prod([edge_values[e] for e in T]) for T in Ts4)
    det=tau(vertices4,edges4,edge_values)
    assert abs(enum-det) < 1e-12
print('4-node sparse graph determinant matches explicit spanning-tree polynomial')
