#!/usr/bin/env python3
from fractions import Fraction as F
from decimal import Decimal
from math import exp, factorial, sqrt
from pathlib import Path
import json, datetime
labels=[f'A{i}' for i in range(1,30)]
yt=['4797338','6490144','4801693','6494841','670994334.606','2466061413187.035','2466061413187.018','616520931626.8','2922743278665.79','770649350012.0','770649504450.0','770649561584.2','770859041245.7','770859195701.8','770859252849.5','799191710472.7','799191727403.7','799409168038.0','799409184966.8','4197604','4699099','2922743278671.5','770649561570.9','4664269','6035373','1057862','1057845.0','9911200','1057829.8']
st=['10','24','20','41','0.015','0.010','0.011','2.3','0.72','8.6','8.3','6.4','6.9','6.3','5.9','9.4','7.0','8.6','6.8','21','10','2.6','2.0','15','10','20','9.0','12','3.2']
y=[F(s) for s in yt]; sig=[F(s) for s in st]; states=[]
def col(a,l):
 k=f'{a}:{l}'
 if k not in states: states.append(k)
 return states.index(k)
def add(d,k,v):
 if v:d[k]=d.get(k,F(0))+v
 if d.get(k)==0:d.pop(k,None)
def tr(a,i,f):
 d={}; add(d,col(a,f),F(1)); add(d,col(a,i),F(-1)); return d
def plus(*ds):
 o={}
 for d in ds:
  for k,v in d.items():add(o,k,v)
 return o
def scale(d,q):return {k:v*q for k,v in d.items() if v*q}
def expr(*terms):
 o={}
 for q,a,i,f in terms:o=plus(o,scale(tr(a,i,f),F(q)))
 return o
rows=[]
rows += [expr((1,'H','2S','4S'),(-F(1,4),'H','1S','2S')),expr((1,'H','2S','4D5/2'),(-F(1,4),'H','1S','2S')),expr((1,'D','2S','4S'),(-F(1,4),'D','1S','2S')),expr((1,'D','2S','4D5/2'),(-F(1,4),'D','1S','2S'))]
rows += [plus(tr('D','1S','2S'),scale(tr('H','1S','2S'),-1)),tr('H','1S','2S'),tr('H','1S','2S')]
rows += [expr((F(1,3),'H','2S','4P1/2'),(F(2,3),'H','2S','4P3/2')),tr('H','1S','3S'),tr('H','2S','8S'),tr('H','2S','8D3/2'),tr('H','2S','8D5/2')]
rows += [tr('D','2S','8S'),tr('D','2S','8D3/2'),tr('D','2S','8D5/2'),tr('H','2S','12D3/2'),tr('H','2S','12D5/2'),tr('D','2S','12D3/2'),tr('D','2S','12D5/2')]
rows += [expr((1,'H','2S','6S'),(-F(1,4),'H','1S','3S')),expr((1,'H','2S','6D5/2'),(-F(1,4),'H','1S','3S')),tr('H','1S','3S'),tr('H','2S','8D5/2')]
rows += [expr((1,'H','2S','4P1/2'),(-F(1,4),'H','1S','2S')),expr((1,'H','2S','4P3/2'),(-F(1,4),'H','1S','2S')),tr('H','2P1/2','2S'),tr('H','2P1/2','2S'),tr('H','2S','2P3/2'),tr('H','2P1/2','2S')]
assert len(rows)==29
n=len(rows);p=len(states);M=[[F(0) for _ in range(p)] for __ in range(n)]
for i,d in enumerate(rows):
 for j,v in d.items():M[i][j]=v
def rref(A):
 A=[r[:] for r in A];m=len(A);q=len(A[0]) if m else 0;piv=[];rr=0
 for c in range(q):
  k=next((k for k in range(rr,m) if A[k][c]),None)
  if k is None:continue
  A[rr],A[k]=A[k],A[rr];z=A[rr][c];A[rr]=[x/z for x in A[rr]]
  for i in range(m):
   if i!=rr and A[i][c]:
    z=A[i][c];A[i]=[a-z*b for a,b in zip(A[i],A[rr])]
  piv.append(c);rr+=1
  if rr==m:break
 return A,piv
RT,pivT=rref([[M[i][j] for i in range(n)] for j in range(p)])
free=[j for j in range(n) if j not in pivT];null=[]
for f in free:
 z=[F(0)]*n;z[f]=F(1)
 for r,c in enumerate(pivT):z[c]=-RT[r][f]
 null.append(z)
rhos={}
def sr(a,b,v):rhos[(a,b)]=F(v)
pairs=[('A1','A2','0.1049'),('A1','A3','0.2095'),('A1','A4','0.0404'),('A2','A3','0.0271'),('A2','A4','0.0467'),('A3','A4','0.0110'),('A6','A7','0.7069'),('A10','A11','0.3478'),('A10','A12','0.4532'),('A10','A13','0.1225'),('A10','A14','0.1335'),('A10','A15','0.1419'),('A10','A16','0.0899'),('A10','A17','0.1206'),('A10','A18','0.0980'),('A10','A19','0.1235'),('A10','A20','0.0225'),('A10','A21','0.0448'),('A11','A12','0.4696'),('A11','A13','0.1273'),('A11','A14','0.1387'),('A11','A15','0.1475'),('A11','A16','0.0934'),('A11','A17','0.1253'),('A11','A18','0.1019'),('A11','A19','0.1284'),('A11','A20','0.0234'),('A11','A21','0.0466'),('A12','A13','0.1648'),('A12','A14','0.1795'),('A12','A15','0.1908'),('A12','A16','0.1209'),('A12','A17','0.1622'),('A12','A18','0.1319'),('A12','A19','0.1662'),('A12','A20','0.0303'),('A12','A21','0.0602'),('A13','A14','0.5699'),('A13','A15','0.6117'),('A13','A16','0.1127'),('A13','A17','0.1512'),('A13','A18','0.1229'),('A13','A19','0.1548'),('A13','A20','0.0282'),('A13','A21','0.0561'),('A14','A15','0.6667'),('A14','A16','0.1228'),('A14','A17','0.1647'),('A14','A18','0.1339'),('A14','A19','0.1687'),('A14','A20','0.0307'),('A14','A21','0.0612'),('A15','A16','0.1305'),('A15','A17','0.1750'),('A15','A18','0.1423'),('A15','A19','0.1793'),('A15','A20','0.0327'),('A15','A21','0.0650'),('A16','A17','0.4750'),('A16','A18','0.0901'),('A16','A19','0.1136'),('A16','A20','0.0207'),('A16','A21','0.0412'),('A17','A18','0.1209'),('A17','A19','0.1524'),('A17','A20','0.0278'),('A17','A21','0.0553'),('A18','A19','0.5224'),('A18','A20','0.0226'),('A18','A21','0.0449'),('A19','A20','0.0284'),('A19','A21','0.0566'),('A20','A21','0.1412'),('A24','A25','0.0834')]
for a,b,v in pairs:sr(a,b,v)
C=[[F(0) for _ in range(n)] for __ in range(n)]
for i in range(n):C[i][i]=sig[i]*sig[i]
for (a,b),r in rhos.items():
 i=labels.index(a);j=labels.index(b);C[i][j]=C[j][i]=r*sig[i]*sig[j]
def mm(A,B):return [[sum((A[i][k]*B[k][j] for k in range(len(B))),F(0)) for j in range(len(B[0]))] for i in range(len(A))]
def trn(A):return [list(x) for x in zip(*A)]
def mv(A,v):return [sum((a*x for a,x in zip(row,v)),F(0)) for row in A]
def qf(v,A):return sum((v[i]*A[i][j]*v[j] for i in range(len(v)) for j in range(len(v))),F(0))
def inv(A):
 m=len(A);X=[A[i][:]+[F(int(i==j)) for j in range(m)] for i in range(m)]
 for c in range(m):
  k=next((k for k in range(c,m) if X[k][c]),None)
  if k is None:raise ValueError('singular')
  X[c],X[k]=X[k],X[c];z=X[c][c];X[c]=[a/z for a in X[c]]
  for i in range(m):
   if i!=c and X[i][c]:
    z=X[i][c];X[i]=[a-z*b for a,b in zip(X[i],X[c])]
 return [r[m:] for r in X]
def dec(q):return format(Decimal(q.numerator)/Decimal(q.denominator),'f')
def pchi(q,df):
 x=float(q)/2
 if df%2==0:return exp(-x)*sum(x**k/factorial(k) for k in range(df//2))
 try:
  import mpmath as mp
  return float(mp.gammainc(df/2,x,mp.inf)/mp.gamma(df/2))
 except Exception:return float('nan')
N=null;V=mm(mm(N,C),trn(N));rr=mv(N,y);Q=qf(rr,inv(V))
# Exact LDL^T pivots certify positive definiteness of the supplied covariance.
def ldl_pivots(A):
    m=len(A); L=[[F(0) for _ in range(m)] for __ in range(m)]; d=[]
    for i in range(m):
        L[i][i]=F(1)
        di=A[i][i]-sum((L[i][k]*L[i][k]*d[k] for k in range(i)),F(0)); d.append(di)
        for j in range(i+1,m): L[j][i]=(A[j][i]-sum((L[j][k]*L[i][k]*d[k] for k in range(i)),F(0)))/di
    return d
cov_piv=ldl_pivots(C)
rel_stats=[]
for lab,z in zip([labels[i] for i in free],N):
    var=qf(z,C); resid=sum((z[i]*y[i] for i in range(n)),F(0)); sd=sqrt(float(var)); rel_stats.append({'basis':lab,'residual_kHz':dec(resid),'sigma_kHz':sd,'z':float(resid)/sd})
def minq(fr,scale=F(1)):
 X=[M[i][:]+[F(int(i==j)) for j in fr] for i in range(n)]
 Ci=inv([[scale*scale*x for x in row] for row in C]);
 # Drop linearly dependent columns before forming normal equations (gauge and free offsets can overlap).
 _,pc=rref(X); X=[ [X[i][j] for j in pc] for i in range(n)]
 Xt=trn(X);H=mm(mm(Xt,Ci),X);b=mv(mm(Xt,Ci),y);return qf(y,Ci)-qf(b,inv(H)),n-len(pc)
special=[F(0)]*n;special[7]=1;special[5]=-F(1,4);special[23]=-F(1,3);special[24]=-F(2,3)
q6,df6=minq([11,12,13,14,21,22])
out={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n_rows':n,'n_state_columns':p,'state_columns':states,'rank':len(pivT),'left_nullity':len(null),'left_nullspace_free_row_indices':free,'left_nullspace_labels':[labels[i] for i in free],'left_nullspace_basis':[[str(x) for x in z] for z in null],'relation_stats':rel_stats,'covariance_positive_definite':all(x>0 for x in cov_piv),'covariance_ldl_min_pivot':dec(min(cov_piv)),'Q_full':dec(Q),'df_full':len(null),'p_full':pchi(Q,len(null)),'Q_full_scale_1p7':dec(Q/F('1.7')**2),'p_full_scale_1p7':pchi(Q/F('1.7')**2,len(null)),'Q_free_six_A12_A15_A22_A23':dec(q6),'df_free_six_A12_A15_A22_A23':df6,'p_free_six_A12_A15_A22_A23':pchi(q6,df6),'special_relation':[str(x) for x in special],'special_relation_design_product':[str(sum(special[i]*M[i][j] for i in range(n))) for j in range(p)]}
output_dir = Path(__file__).resolve().parent
matrix = {
    'labels': labels,
    'y_kHz': [str(x) for x in y],
    'sigma_kHz': [str(x) for x in sig],
    'states': states,
    'design_matrix': [[str(x) for x in row] for row in M],
    'correlations': {f'{a},{b}': str(r) for (a,b),r in rhos.items()},
}
(output_dir / 'tablexi_matrix.json').write_text(json.dumps(matrix, indent=2))
(output_dir / 'tablexi_results.json').write_text(json.dumps(out, indent=2))
print(json.dumps({k:v for k,v in out.items() if k!='left_nullspace_basis'},indent=2))
