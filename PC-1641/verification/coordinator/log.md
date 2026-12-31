# PC-1641 independent verification log

All times are UTC on 2026-12-29. Run commands from the workspace root containing both `PC-1641/` and `research/`. Both independent scripts use the Python standard library. The separate reference check reads the existing project script and JSON.

## Reproduction

~~~sh
python3 -B research/verification/PC-1641/phase_words.py
python3 -B research/verification/PC-1641/direct_sum.py
python3 -B research/verification/PC-1641/direct_sum.py --positive
~~~

[phase_words.py](phase_words.py) enumerates signed frequency multisets. [direct_sum.py](direct_sum.py) evaluates the quartic exports by summing the 1,420 ordered closed quintets. The standalone files retain the original arithmetic and ordering, with formatting, comments, explicit assertions for the counts and signs, and a command-line switch for the second experiment. The three original inline programs and their console output are preserved below.

## Findings and scope

- The mode labels are `e,D,d,T,t,R,r` and their negatives. Each lowercase high label denotes the primed wavevector. Each signed wavevector is `(n*b_x + d, n*b_y)`, where the offset has magnitude at most two. Every word of length at most five has total offset of magnitude at most ten. Hence for every integer n ≥ 16, closure is equivalent to the three integer sums of leading coordinates and offset all vanishing. The phase enumeration is exact for this entire range.
- The degree-one through degree-four counts are 0, 7, 2, 28. Every closed word through degree four has zero phase exponents. Translation averaging selects these words, and time lags contribute phase-independent multipliers. A force coefficient is linear plus quadratic in the vorticity, so two-point force moments at arbitrary lags agree across the phases. At degree five there are 14 phase-neutral multisets and just four phase-sensitive multisets, the two expected patterns and their negatives.
- The direct sum uses the proposed inverse prescription for the input coefficients. It then obtains exports from the Fourier definition. For a closed word `(i,j,t,p,q)`, multiply the real part of the five coefficients by the negative symmetrized kernel `−(p_y q_x − p_x q_y)(1/|p|² − 1/|q|²)/2`. The C, B and S factors are respectively `4 G(i) G(j) G(t) G(p+q)`, `4 G(i+j)²` and `G(p+q) + 3 G(i)`. The sum includes every ordering, with conjugates paired by taking the real part. The B factor includes both filters because `i+j = −(t+p+q)`. No project routines are imported into the independent scripts.
- Both motion choices passed all 46 sharp-cutoff checks at K = 2 with maximum absolute error below 10⁻³⁰ in each case. The first run covered (β, σ) = (2, −3) and the four corners of the claimed rectangle at n = 16, 64, 256, 1024. The second covered (2, 3) at n = 16, 32, 64. These finite checks complement the all-n argument in [the stationary note](../../../PC-1641/notes/stationary.md).
- In the printed Gaussian rows, the columns are n, s, filter label, C, B, S and maximum absolute difference from the low-harmonic formula `(−1.5 G(1)⁴, β G(2)², σ G(1))`. The Gaussian has K = √n. At n = 16, s = 1 and target σ = 3 the measured S export is −9.990965516638898. At n = 32, 64 it is +2.829004959942837 and +2.976653593709704. A finite Gaussian cutoff can reverse the sign. On the theorem’s windows, the high-mode factors are at most `exp(−(n−4)²/(2K²))`, and this bound tends to zero even after multiplication by any fixed power of n. The low gains tend to one. This is consistent with the asymptotic claim for fixed targets.
- The direct calculation uses 52 significant decimal digits, and only the displayed Gaussian columns are converted to binary floats. The printed `max high-tail error` includes cancellation and rounding, especially at n = 256 and 1024. At those scales rounding can dominate the measured difference. The finite tests cover the manufactured stationary family described in the note.

## Original commands and outputs

### Existing project check and byte comparison

~~~sh
python3 -B -c 'import subprocess,pathlib,sys,json,datetime; print(datetime.datetime.now(datetime.timezone.utc)); out=subprocess.check_output([sys.executable,"-B","PC-1641/src/phase_check.py"]); print("exact stored output", out==pathlib.Path("PC-1641/results/phase_check.json").read_bytes()); print([(r["n"],r["c"],r["closed_multisets_by_degree"],r["force_mode_count"]) for r in json.loads(out)["cases"]]); print(datetime.datetime.now(datetime.timezone.utc))'
~~~

~~~text
2026-12-29 17:02:15.621029+00:00
exact stored output True
[(16, ['0', '0'], [0, 7, 2, 28], 90), (16, ['1', 'sqrt(2)'], [0, 7, 2, 28], 90), (17, ['0', '0'], [0, 7, 2, 28], 90), (17, ['1', 'sqrt(2)'], [0, 7, 2, 28], 90), (257, ['0', '0'], [0, 7, 2, 28], 90), (257, ['1', 'sqrt(2)'], [0, 7, 2, 28], 90), (65537, ['0', '0'], [0, 7, 2, 28], 90), (65537, ['1', 'sqrt(2)'], [0, 7, 2, 28], 90)]
2026-12-29 17:02:19.724373+00:00
~~~

### Available numerical packages

~~~sh
python3 -B -c 'import importlib.util as u,datetime; print(datetime.datetime.now(datetime.timezone.utc)); print([(k,u.find_spec(k) is not None) for k in ["numpy","sympy","mpmath"]])'
~~~

~~~text
2026-12-29 17:02:15.636759+00:00
[('numpy', False), ('sympy', False), ('mpmath', False)]
~~~

### Integer enumeration for all n ≥ 16

~~~sh
python3 -B - <<'PY'
from datetime import datetime, timezone
from collections import Counter
from itertools import combinations_with_replacement as words
print(datetime.now(timezone.utc))
letters={'e':(0,0,1,0,0),'D':(1,1,0,0,0),'d':(1,1,1,0,0),'T':(0,1,0,0,0),'t':(0,-2,2,1,0),'R':(2,-1,0,0,0),'r':(-6,3,1,0,1)}
letters.update({'-'+k:tuple(-a for a in v) for k,v in letters.items()})
for size in range(1,6):
    closed=Counter()
    twisted=[]
    for word in words(letters,size):
        i,j,offset,theta,psi=map(sum,zip(*(letters[k] for k in word)))
        assert abs(offset)<16
        if (i,j,offset)==(0,0,0):
            closed[theta,psi]+=1
            if theta or psi: twisted.append(word)
    print(size,dict(closed),twisted)
PY
~~~

~~~text
2026-12-29 17:02:42.760412+00:00
1 {} []
2 {(0, 0): 7} []
3 {(0, 0): 2} []
4 {(0, 0): 28} []
5 {(0, 0): 14, (-1, 0): 1, (0, -1): 1, (1, 0): 1, (0, 1): 1} [('e', 'e', '-T', '-T', '-t'), ('e', '-R', '-R', '-R', '-r'), ('T', 'T', 't', '-e', '-e'), ('R', 'R', 'R', 'r', '-e')]
~~~

### 52-digit direct sum and rectangle corners

~~~sh
python3 -B - <<'PY'
from itertools import combinations_with_replacement,permutations
from decimal import Decimal as Q, getcontext
from datetime import datetime,timezone
getcontext().prec=52
print(datetime.now(timezone.utc))
labels=[(0,0,1),(1,1,0),(1,1,1),(0,1,0),(0,-2,2),(2,-1,0),(-6,3,1)]
labels += [tuple(-z for z in k) for k in labels]
words=[p for w in combinations_with_replacement(range(14),5) if all(sum(k)==0 for k in zip(*(labels[i] for i in w))) for p in sorted(set(permutations(w)))]
print('ordered closed quintets',len(words))
def audit(n,s,beta,sigma):
    a=Q(2*(2*n*n+2*n+1))/(2*n+1)
    md=(4*n*n+(1+s)*a*a)/2
    U=-Q(n*n*(3*n*n+4))/(8*(n*n+1))
    W=16*n**3*(-Q(3)/5+Q(3*n*n)/(45*n*n-12*n+1))
    ct=(beta+1)/U
    cp=(sigma+Q(3)/4+9*md/4+51*n*n-Q(3)*(beta+1)/4)/W
    assert abs(ct)<=1 and abs(cp)<=1
    re=[Q(-1)/2,Q(n),a/2,Q(n)/2,n*ct/2,2*Q(n),2*n*cp]*2
    im=[Q(0),Q(0),-s*a/2,Q(0),n*(1-ct**2).sqrt()/2,Q(0),2*n*(1-cp**2).sqrt()]
    im += [-z for z in im]
    k=[(n*b+d,n*c) for b,c,d in labels]
    norm=[x*x+y*y for x,y in k]
    def kp(i,j):return (k[i][0]+k[j][0])**2+(k[i][1]+k[j][1])**2
    rows=[]
    for w in words:
        i,j,t,p,q=w
        z,y=Q(1),Q(0)
        for u in w: z,y=z*re[u]-y*im[u],z*im[u]+y*re[u]
        h=Q(k[p][1]*k[q][0]-k[p][0]*k[q][1])*(Q(1)/norm[p]-Q(1)/norm[q])/2
        if z*h: rows.append((-z*h,norm[i],norm[j],norm[t],kp(p,q),kp(i,j)))
    for K2 in (0,n):
        freq={r for row in rows for r in row[1:]}
        g={r:(-Q(r)/(2*K2)).exp() if K2 else Q(r<=4) for r in freq|{1,4}}
        C=B=S=Q(0)
        for c,i,j,t,pq,ij in rows:
            C+=4*c*g[i]*g[j]*g[t]*g[pq]
            B+=4*c*g[ij]*g[ij]
            S+=c*(g[pq]+3*g[i])
        err=max(abs(C+Q('1.5')*g[1]**4),abs(B-beta*g[4]**2),abs(S-sigma*g[1]))
        if K2==0: assert err<Q('1e-30'),err
        elif beta==2:print(n,s,'Gaussian K=sqrt(n) actual',*[float(x) for x in (C,B,S)],'max high-tail error',float(err))
for n in [16,64,256,1024]:
    for s in [0,1]:
        audit(n,s,2,-3)
        for i in [-1,1]:
            for j in [-1,1]: audit(n,s,-1+i*Q(3*n*n)/8,j*(8*n**3-68*n*n))
print('All 40 sharp cases incl. 32 corners OK',datetime.now(timezone.utc))
PY
~~~

~~~text
2026-12-29 17:03:16.228377+00:00
ordered closed quintets 1420
16 0 Gaussian K=sqrt(n) actual -1.3238257064326442 1.5484272040391431 -16.648660700692332 max high-tail error 13.7409609972633
16 1 Gaussian K=sqrt(n) actual -1.3238257064375947 1.5484272040389462 -15.806364923497188 max high-tail error 12.898665220068155
64 0 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 -2.976654035851757 max high-tail error 2.2107102664191595e-07
64 1 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 -2.976654035851757 max high-tail error 2.2107102664078482e-07
256 0 Gaussian K=sqrt(n) actual -1.4883269073903653 1.968992874010817 -2.9941463433224262 max high-tail error 6.069498409825e-39
256 1 Gaussian K=sqrt(n) actual -1.4883269073903653 1.968992874010817 -2.9941463433224262 max high-tail error 3.3930501590175e-38
1024 0 Gaussian K=sqrt(n) actual -1.4970731716612131 1.992202738940235 -2.998535513819668 max high-tail error 2.143201553977553e-36
1024 1 Gaussian K=sqrt(n) actual -1.4970731716612131 1.992202738940235 -2.998535513819668 max high-tail error 8.785679844602245e-35
All 40 sharp cases incl. 32 corners OK 2026-12-29 17:03:17.229129+00:00
~~~

### Gaussian sign check for positive S target

~~~sh
python3 -B - <<'PY'
from itertools import combinations_with_replacement,permutations
from decimal import Decimal as Q, getcontext
from datetime import datetime,timezone
getcontext().prec=52
print(datetime.now(timezone.utc))
labels=[(0,0,1),(1,1,0),(1,1,1),(0,1,0),(0,-2,2),(2,-1,0),(-6,3,1)]
labels += [tuple(-z for z in k) for k in labels]
words=[p for w in combinations_with_replacement(range(14),5) if all(sum(k)==0 for k in zip(*(labels[i] for i in w))) for p in sorted(set(permutations(w)))]
print('ordered closed quintets',len(words))
def audit(n,s,beta,sigma):
    a=Q(2*(2*n*n+2*n+1))/(2*n+1)
    md=(4*n*n+(1+s)*a*a)/2
    U=-Q(n*n*(3*n*n+4))/(8*(n*n+1))
    W=16*n**3*(-Q(3)/5+Q(3*n*n)/(45*n*n-12*n+1))
    ct=(beta+1)/U
    cp=(sigma+Q(3)/4+9*md/4+51*n*n-Q(3)*(beta+1)/4)/W
    assert abs(ct)<=1 and abs(cp)<=1
    re=[Q(-1)/2,Q(n),a/2,Q(n)/2,n*ct/2,2*Q(n),2*n*cp]*2
    im=[Q(0),Q(0),-s*a/2,Q(0),n*(1-ct**2).sqrt()/2,Q(0),2*n*(1-cp**2).sqrt()]
    im += [-z for z in im]
    k=[(n*b+d,n*c) for b,c,d in labels]
    norm=[x*x+y*y for x,y in k]
    def kp(i,j):return (k[i][0]+k[j][0])**2+(k[i][1]+k[j][1])**2
    rows=[]
    for w in words:
        i,j,t,p,q=w
        z,y=Q(1),Q(0)
        for u in w: z,y=z*re[u]-y*im[u],z*im[u]+y*re[u]
        h=Q(k[p][1]*k[q][0]-k[p][0]*k[q][1])*(Q(1)/norm[p]-Q(1)/norm[q])/2
        if z*h: rows.append((-z*h,norm[i],norm[j],norm[t],kp(p,q),kp(i,j)))
    for K2 in (0,n):
        freq={r for row in rows for r in row[1:]}
        g={r:(-Q(r)/(2*K2)).exp() if K2 else Q(r<=4) for r in freq|{1,4}}
        C=B=S=Q(0)
        for c,i,j,t,pq,ij in rows:
            C+=4*c*g[i]*g[j]*g[t]*g[pq]
            B+=4*c*g[ij]*g[ij]
            S+=c*(g[pq]+3*g[i])
        err=max(abs(C+Q('1.5')*g[1]**4),abs(B-beta*g[4]**2),abs(S-sigma*g[1]))
        if K2==0: assert err<Q('1e-30'),err
        elif beta==2:print(n,s,'Gaussian K=sqrt(n) actual',*[float(x) for x in (C,B,S)],'max high-tail error',float(err))
for n in [16,32,64]:
    for s in [0,1]:
        audit(n,s,2,3)

print('6 sharp cases OK',datetime.now(timezone.utc))
PY
~~~

~~~text
2026-12-29 17:04:30.506687+00:00
ordered closed quintets 1420
16 0 Gaussian K=sqrt(n) actual -1.3238257064326442 1.5484272040391431 -10.833261293834042 max high-tail error 13.740960997263073
16 1 Gaussian K=sqrt(n) actual -1.3238257064375947 1.5484272040389462 -9.990965516638898 max high-tail error 12.89866522006793
32 0 Gaussian K=sqrt(n) actual -1.4091195942578172 1.7649937894097552 2.82900208988488 max high-tail error 0.12448722113134529
32 1 Gaussian K=sqrt(n) actual -1.4091195942578172 1.7649937894097552 2.829004959942837 max high-tail error 0.12448435107338818
64 0 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 2.976653593709704 max high-tail error 2.2107102664191595e-07
64 1 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 2.976653593709704 max high-tail error 2.2107102664078482e-07
6 sharp cases OK 2026-12-29 17:04:30.660033+00:00
~~~

### Interpreter, platform, decimal and libmpdec versions

~~~sh
python3 -B -c 'import datetime,sys,platform,decimal; print(datetime.datetime.now(datetime.timezone.utc)); print(sys.version,platform.system(),platform.release(),platform.machine(),decimal.__version__,decimal.__libmpdec_version__)'
~~~

~~~text
2026-12-29 17:06:29.050889+00:00
3.10.12 (main, Jul 29 2024, 16:56:48) [GCC 11.4.0] Linux 5.15.0-119-generic x86_64 1.70 2.5.1
~~~

## Failures and setup

All numerical commands above exited 0. The initial package probe found NumPy, SymPy and mpmath unavailable in this interpreter. The independent checks rely on integers and the standard-library decimal module. The n = 16 Gaussian sign reversal is an observed discrepancy from a finite-scale sharp sign, and the positive-target experiment records that outcome explicitly.

At 17:06:29 UTC the setup probes `ls -la research/verification/PC-1641` and `ls -la research/verification` each returned status 2 with `No such file or directory`. The workspace instruction search `rg --files -g AGENTS.md -g '!datasets/**' -g '!**/.git/**'` returned status 1 with no matches. The output directory was created with `mkdir -p research/verification/PC-1641`. These were the only nonzero command statuses during the verification and setup.

## Local replay at 17:07 UTC

All nine commands exited 0. The outputs matched the initial run after replacing UTC timestamps. The replay included the six original commands above, plus the three standalone commands. The reference check again gave `exact stored output True`. These are the independent standalone console outputs.

### Standalone enumeration

~~~sh
python3 -B research/verification/PC-1641/phase_words.py
~~~

~~~text
2026-12-29 17:07:38.853677+00:00
1 {} []
2 {(0, 0): 7} []
3 {(0, 0): 2} []
4 {(0, 0): 28} []
5 {(0, 0): 14, (-1, 0): 1, (0, -1): 1, (1, 0): 1, (0, 1): 1} [('e', 'e', '-T', '-T', '-t'), ('e', '-R', '-R', '-R', '-r'), ('T', 'T', 't', '-e', '-e'), ('R', 'R', 'R', 'r', '-e')]
~~~

### Standalone direct sum

~~~sh
python3 -B research/verification/PC-1641/direct_sum.py
~~~

~~~text
2026-12-29 17:07:39.114606+00:00
ordered closed quintets 1420
16 0 Gaussian K=sqrt(n) actual -1.3238257064326442 1.5484272040391431 -16.648660700692332 max high-tail error 13.7409609972633
16 1 Gaussian K=sqrt(n) actual -1.3238257064375947 1.5484272040389462 -15.806364923497188 max high-tail error 12.898665220068155
64 0 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 -2.976654035851757 max high-tail error 2.2107102664191595e-07
64 1 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 -2.976654035851757 max high-tail error 2.2107102664078482e-07
256 0 Gaussian K=sqrt(n) actual -1.4883269073903653 1.968992874010817 -2.9941463433224262 max high-tail error 6.069498409825e-39
256 1 Gaussian K=sqrt(n) actual -1.4883269073903653 1.968992874010817 -2.9941463433224262 max high-tail error 3.3930501590175e-38
1024 0 Gaussian K=sqrt(n) actual -1.4970731716612131 1.992202738940235 -2.998535513819668 max high-tail error 2.143201553977553e-36
1024 1 Gaussian K=sqrt(n) actual -1.4970731716612131 1.992202738940235 -2.998535513819668 max high-tail error 8.785679844602245e-35
All 40 sharp cases incl. 32 corners OK 2026-12-29 17:07:40.625207+00:00
~~~

### Standalone Gaussian sign check

~~~sh
python3 -B research/verification/PC-1641/direct_sum.py --positive
~~~

~~~text
2026-12-29 17:07:39.166185+00:00
ordered closed quintets 1420
16 0 Gaussian K=sqrt(n) actual -1.3238257064326442 1.5484272040391431 -10.833261293834042 max high-tail error 13.740960997263073
16 1 Gaussian K=sqrt(n) actual -1.3238257064375947 1.5484272040389462 -9.990965516638898 max high-tail error 12.89866522006793
32 0 Gaussian K=sqrt(n) actual -1.4091195942578172 1.7649937894097552 2.82900208988488 max high-tail error 0.12448722113134529
32 1 Gaussian K=sqrt(n) actual -1.4091195942578172 1.7649937894097552 2.829004959942837 max high-tail error 0.12448435107338818
64 0 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 2.976653593709704 max high-tail error 2.2107102664191595e-07
64 1 Gaussian K=sqrt(n) actual -1.4538498517145162 1.8788261256269516 2.976653593709704 max high-tail error 2.2107102664078482e-07
6 sharp cases OK 2026-12-29 17:07:39.364773+00:00
~~~

The six verbatim command replays used the original commands from the preceding section. The output timestamps below are the only differences from their original console records.

| Replay | UTC timestamps printed by the command |
| --- | --- |
| Project byte comparison | 17:07:38.982123, 17:07:43.098196 |
| Package probe | 17:07:38.777330 |
| Integer enumeration | 17:07:39.050298 |
| 52-digit direct sum | 17:07:39.100919, 17:07:40.649072 |
| Positive S target | 17:07:39.195947, 17:07:39.436449 |
| Interpreter and platform | 17:07:39.226516 |
