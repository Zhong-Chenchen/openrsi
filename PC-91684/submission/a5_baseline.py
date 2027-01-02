#!/usr/bin/env python3
"""Exact crossing of 4^4 invariants in Rep(A5), using only stdlib."""
from itertools import permutations, product
from fractions import Fraction as Q
from math import prod

n=5
P=list(permutations(range(n)))
def parity(g):
 return sum(g[i]>g[j] for i in range(n) for j in range(i+1,n))%2
def comp(g,h): return tuple(g[h[i]] for i in range(n))
def inv(g): return tuple(g.index(i) for i in range(n))
G=[g for g in P if parity(g)==0]
c=(1,2,3,4,0)
C={comp(comp(g,c),inv(g)) for g in G}
def order(g):
 h=tuple(range(n))
 for k in range(1,7):
  h=comp(g,h)
  if h==tuple(range(n)): return k
 raise ValueError(g)
# doubled characters, each entry a+b sqrt(5)
def chars(g):
 o=order(g)
 if o==1: return [(2,0),(6,0),(6,0),(8,0),(10,0)]
 if o==2: return [(2,0),(-2,0),(-2,0),(0,0),(2,0)]
 if o==3: return [(2,0),(0,0),(0,0),(2,0),(-2,0)]
 s=1 if g in C else -1
 return [(2,0),(1,s),(1,-s),(-2,0),(0,0)]
assert len(G)==60 and len(C)==12
for a in range(5):
 total_a = sum((sum(i == g[i] for i in range(5))-1)**2 * chars(g)[a][0] for g in G)
 total_b = sum((sum(i == g[i] for i in range(5))-1)**2 * chars(g)[a][1] for g in G)
 assert (total_a, total_b)==(120, 0), (a,total_a,total_b)
idx=list(product(range(5),repeat=4)); d=[1,3,3,4,5]
# Projector on irrep a on V tensor V, V=sum-zero subspace of permutation rep.
# P_a[ij,kl]=d_a/60 sum chi_a(g) (delta_i,g(k)-1/5)(delta_j,g(l)-1/5).
A=[{} for _ in d]
for i,j,k,l in idx:
 for a in range(5):
  x=y=0
  for g in G:
   u,v=chars(g)[a]; f=(5*(i==g[k])-1)*(5*(j==g[l])-1)
   x+=u*f; y+=v*f
  A[a][i,j,k,l]=(Q(d[a]*x,3000),Q(d[a]*y,3000))
def mul(x,y): return (x[0]*y[0]+5*x[1]*y[1], x[0]*y[1]+x[1]*y[0])
def add(x,y): return (x[0]+y[0],x[1]+y[1])
def value(x): return str(x[0])+' + ('+str(x[1])+') sqrt(5)'
print('A5 order',len(G),'five-cycle class size',len(C))
print('dimensions',d,'sum',sum(d))
print('F_ab = C_ab / sqrt(dim(a)*dim(b)), C_ab in Q(sqrt(5))')
Cmatrix=[]
for a in range(5):
 row=[]
 for b in range(5):
  v=(Q(0),Q(0))
  for i,j,k,l in idx:
   v=add(v,mul(A[a][i,j,k,l], A[b][j,k,i,l]))
  row.append(v)
  square=mul(v,v); square=tuple(t/Q(d[a]*d[b]) for t in square)
  print(a,b,'C =',value(v),'F^2 =',value(square))
 Cmatrix.append(row)
for a in range(5):
 for b in range(5):
  result=(Q(0),Q(0))
  for c in range(5):
   t=mul(Cmatrix[a][c],Cmatrix[b][c]); result=add(result,(t[0]/d[c],t[1]/d[c]))
  assert result == (Q(d[a] if a==b else 0),Q(0)), (a,b,result)
print('PASS exact orthogonality C D^-1 C^T = D')
