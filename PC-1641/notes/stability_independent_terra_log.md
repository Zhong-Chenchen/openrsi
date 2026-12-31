# Independent stability review command log

Bootstrap UTC 2026-12-30T05:28:47.589238+00:00

Working directory for all commands is `<local-home>/code/openrsi/PC-1641`. Commands are read-only unless stated otherwise. This bootstrap created this log and the notes directory if needed.

### UTC 2026-12-30T05:28:47.589299+00:00

Command: `pwd`

Exit status: 0

```text
<local-home>/code/openrsi/PC-1641
```

### UTC 2026-12-30T05:28:47.592132+00:00

Command: `date -u +%Y-%m-%dT%H:%M:%SZ`

Exit status: 0

```text
2026-12-30T05:28:47Z
```

### UTC 2026-12-30T05:28:47.593805+00:00

Command: `ls -la`

Exit status: 0

```text
total 104
drwxrwxr-x  9 <user> <group>  4096 Dec 30 12:13 .
drwxrwxr-x 19 <user> <group>  4096 Dec 30 13:28 ..
drwxrwxr-x  8 <user> <group>  4096 Dec 30 13:28 .git
-rw-rw-r--  1 <user> <group>    53 Dec 30 00:23 .gitignore
drwxrwxr-x  9 <user> <group>  4096 Dec 30 01:14 .private
-rw-rw-r--  1 <user> <group>  8236 Dec 30 12:36 README.md
-rw-rw-r--  1 <user> <group>  8552 Dec 30 12:47 issue.md
-rw-rw-r--  1 <user> <group> 36509 Dec 30 12:42 log.md
drwxrwxr-x  2 <user> <group>  4096 Dec 30 13:28 notes
drwxrwxr-x  2 <user> <group>  4096 Dec 30 12:55 results
drwxrwxr-x  3 <user> <group>  4096 Dec 30 12:54 src
drwxrwxr-x  2 <user> <group>  4096 Dec 30 12:50 trace
drwxrwxr-x  3 <user> <group>  4096 Dec 30 01:17 verification
```

### UTC 2026-12-30T05:28:47.597396+00:00

Command: `rg --files -g AGENTS.md -g stability.py -g *stability* -g *travell* -g *moving*`

Exit status: 0

```text
results/stability_n16_L48.json
results/stability_abscissa_n32_legacy_real_moving.json
results/stability_force_check.json
results/stability_abscissa_n32.json
results/stability_n16_L32_legacy_real_moving.json
results/stability_abscissa_n16.json
results/stability_abscissa_n16_legacy_real_moving.json
results/stability_n16_L32.json
results/stability_force_check_pre_fix.json
results/stability_n16_L48_legacy_real_moving.json
src/stability.py
src/stability_abscissa.py
src/stability_force_check.py
notes/stability_independent_terra_log.md
notes/stability.md
```

### UTC 2026-12-30T05:28:47.604487+00:00

Command: `ls -la ../research/verification/PC-1641-growth`

Exit status: 0

```text
total 24
drwxrwxr-x  2 <user> <group> 4096 Dec 30 12:58 .
drwxrwxr-x 15 <user> <group> 4096 Dec 30 13:24 ..
-rw-rw-r--  1 <user> <group> 2890 Dec 30 12:53 finite.py
-rw-rw-r--  1 <user> <group> 1230 Dec 30 12:57 finite.txt
-rw-rw-r--  1 <user> <group> 1643 Dec 30 12:54 jacobi.py
-rw-rw-r--  1 <user> <group>  493 Dec 30 12:58 jacobi.txt
```

### UTC 2026-12-30T05:28:47.608563+00:00

Command: `ls -la notes`

Exit status: 0

```text
total 296
drwxrwxr-x 2 <user> <group>  4096 Dec 30 13:28 .
drwxrwxr-x 9 <user> <group>  4096 Dec 30 12:13 ..
-rw-rw-r-- 1 <user> <group>  3217 Dec 30 00:43 attempts.md
-rw-rw-r-- 1 <user> <group>  9876 Dec 30 00:45 bowman_figure.md
-rw-rw-r-- 1 <user> <group>  7382 Dec 30 00:47 bowman_figure_log.md
-rw-rw-r-- 1 <user> <group>  6775 Dec 30 12:02 dns_resolution_audit_terra.md
-rw-rw-r-- 1 <user> <group>  1175 Dec 30 12:03 dns_resolution_audit_terra_log.md
-rw-rw-r-- 1 <user> <group>  9418 Dec 30 01:36 dns_states.md
-rw-rw-r-- 1 <user> <group>  5964 Dec 30 01:31 dns_states_audit.md
-rw-rw-r-- 1 <user> <group>  8407 Dec 30 01:36 dns_states_log.md
-rw-rw-r-- 1 <user> <group>  9492 Dec 30 02:00 endpoint.md
-rw-rw-r-- 1 <user> <group> 30325 Dec 30 02:12 endpoint_audit.md
-rw-rw-r-- 1 <user> <group>  5092 Dec 30 02:12 endpoint_audit_log.md
-rw-rw-r-- 1 <user> <group>  4780 Dec 30 01:29 gaussian.md
-rw-rw-r-- 1 <user> <group>  4189 Dec 30 01:04 grid.md
-rw-rw-r-- 1 <user> <group>  9635 Dec 30 02:01 locality.md
-rw-rw-r-- 1 <user> <group>  8046 Dec 30 01:49 sharp.md
-rw-rw-r-- 1 <user> <group> 16565 Dec 30 02:02 sharp_audit.md
-rw-rw-r-- 1 <user> <group>  5926 Dec 30 13:01 stability.md
-rw-rw-r-- 1 <user> <group>  2639 Dec 30 13:28 stability_independent_terra_log.md
-rw-rw-r-- 1 <user> <group> 16349 Dec 30 00:55 stationary.md
-rw-rw-r-- 1 <user> <group> 13429 Dec 30 00:58 steady_audit.md
-rw-rw-r-- 1 <user> <group> 13457 Dec 30 02:03 steady_audit_log.md
-rw-rw-r-- 1 <user> <group>  8184 Dec 30 01:08 truncation.md
-rw-rw-r-- 1 <user> <group> 10876 Dec 30 01:20 truncation_audit.md
-rw-rw-r-- 1 <user> <group> 15930 Dec 30 01:43 white.md
-rw-rw-r-- 1 <user> <group> 16306 Dec 30 01:43 white_audit.md
```

### UTC 2026-12-30T05:28:47.612467+00:00

Command: `sh -c "for f in /home/AGENTS.md <local-home>/AGENTS.md <local-home>/code/AGENTS.md <local-home>/code/openrsi/AGENTS.md AGENTS.md src/AGENTS.md notes/AGENTS.md; do if [ -f \"$f\" ]; then printf \"\n--- %s ---\n\" \"$f\"; cat \"$f\"; fi; done"`

Exit status: 0

```text
```

### UTC 2026-12-30T05:29:03.130829+00:00

Command: `nl -ba src/stability.py`

Exit status: 0

```text
     1	"""Finite-Galerkin linear stability audit for the jointly forced stationary family.
     2
     3	The force is held fixed while perturbations evolve.  The matrix is the exact
     4	Fourier linearization of N(w) + d(w), projected to a disk of radius Lambda.
     5	The optional travelling calculation adds c dot grad in the co-moving frame.
     6	"""
     7	import argparse
     8	import json
     9	import math
    10	from pathlib import Path
    11
    12	import numpy as np
    13	from scipy import sparse
    14	from scipy.sparse.linalg import eigs
    15
    16	from steady import norm2
    17
    18
    19	def modes(Lambda):
    20	    out = []
    21	    for x in range(-Lambda, Lambda + 1):
    22	        for y in range(-Lambda, Lambda + 1):
    23	            if x or y:
    24	                k2 = x*x + y*y
    25	                if k2 <= Lambda*Lambda:
    26	                    out.append((x, y))
    27	    return out
    28
    29
    30	def base_profile(n, theta_sign=1, psi_sign=1, moving=False):
    31	    """Numerical travelling or stationary profile with conjugate partners."""
    32	    a = 2 * (2*n*n + 2*n + 1) / (2*n + 1)
    33	    positive = {
    34	        (-1, 0): -0.5,
    35	        (n, n): complex(n),
    36	        (n+1, n): a*(1-1j)/2 if moving else a/2,
    37	        (0, n): complex(n/2),
    38	        (2, -2*n): complex(theta_sign*n/2),
    39	        (2*n, -n): complex(2*n),
    40	        (1-6*n, 3*n): complex(2*n*psi_sign),
    41	    }
    42	    result = dict(positive)
    43	    for (x, y), value in positive.items():
    44	        result[-x, -y] = value.conjugate()
    45	    return result
    46
    47
    48	def matrix(n, Lambda, theta_sign=1, psi_sign=1, moving=False):
    49	    base = base_profile(n, theta_sign, psi_sign, moving)
    50	    ks = modes(Lambda)
    51	    index = {k: i for i, k in enumerate(ks)}
    52	    rows, cols, data = [], [], []
    53	    nu = 1/n**4
    54	    for q, j in index.items():
    55	        q2 = norm2(q)
    56	        rows.append(j); cols.append(j)
    57	        data.append(-(nu*q2 + (1-nu)*(q2 == 1)))
    58	        if moving:
    59	            rows.append(j); cols.append(j)
    60	            data.append(1j*(q[0] + math.sqrt(2)*q[1]))
    61	        for p, amp in base.items():
    62	            k = p[0] + q[0], p[1] + q[1]
    63	            i = index.get(k)
    64	            if i is None:
    65	                continue
    66	            p2 = norm2(p)
    67	            coeff = (p[1]*q[0] - p[0]*q[1])*(1/p2 - 1/q2)
    68	            rows.append(i); cols.append(j); data.append(complex(coeff)*amp)
    69	    mat = sparse.coo_matrix((data, (rows, cols)), shape=(len(ks), len(ks))).tocsr()
    70	    return mat, ks, base
    71
    72
    73	def symmetry_residual(mat, ks, base, direction):
    74	    vec = np.zeros(len(ks), dtype=complex)
    75	    index = {k: i for i, k in enumerate(ks)}
    76	    for k, amp in base.items():
    77	        if k not in index:
    78	            continue
    79	        vec[index[k]] = 1j*(k[direction])*amp
    80	    denom = np.linalg.norm(vec)
    81	    return float(np.linalg.norm(mat @ vec)/denom) if denom else 0.0
    82
    83
    84	def run_case(n, Lambda, moving, theta_sign=1, psi_sign=1, nev=8):
    85	    mat, ks, base = matrix(n, Lambda, theta_sign, psi_sign, moving)
    86	    vals = eigs(mat, k=nev, which='LR', return_eigenvectors=False,
    87	                tol=1.e-9, maxiter=max(2000, 20*len(ks)))
    88	    vals = sorted(vals, key=lambda z: (z.real, abs(z.imag)), reverse=True)
    89	    positive = [z for z in vals if z.real > 1e-8]
    90	    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
    91	                max_real=float(vals[0].real), leading=[dict(real=float(z.real), imag=float(z.imag)) for z in vals],
    92	                positive_count=len(positive),
    93	                translation_residual_x=symmetry_residual(mat, ks, base, 0),
    94	                translation_residual_y=symmetry_residual(mat, ks, base, 1))
    95
    96
    97	def main():
    98	    parser = argparse.ArgumentParser()
    99	    parser.add_argument('--n', nargs='+', type=int, default=[16])
   100	    parser.add_argument('--Lambda', nargs='+', type=int)
   101	    parser.add_argument('--nev', type=int, default=8)
   102	    parser.add_argument('--output', type=Path, default=Path('results/stability.json'))
   103	    args = parser.parse_args()
   104	    cases = []
   105	    for n in args.n:
   106	        radii = args.Lambda or [7*n]
   107	        for Lambda in radii:
   108	            for moving in (False, True):
   109	                cases.append(run_case(n, Lambda, moving, nev=args.nev))
   110	    args.output.write_text(json.dumps({'cases': cases}, indent=2)+'\n')
   111	    print(json.dumps({'cases': cases}, indent=2))
   112
   113
   114	if __name__ == '__main__':
   115	    main()
```

### UTC 2026-12-30T05:29:03.132541+00:00

Command: `nl -ba src/stability_abscissa.py`

Exit status: 0

```text
     1	"""Numerical-abscissa audit for the full finite Galerkin stability matrix."""
     2	import argparse
     3	import json
     4	from pathlib import Path
     5
     6	import numpy as np
     7	from scipy.sparse.linalg import eigsh
     8
     9	from stability import matrix
    10
    11
    12	def run_case(n, Lambda, moving, nev):
    13	    mat, ks, base = matrix(n, Lambda, moving=moving)
    14	    herm = (mat + mat.getH()) * 0.5
    15	    vals, vecs = eigsh(herm, k=nev, which='LA', return_eigenvectors=True,
    16	                       tol=1.e-9, maxiter=max(1000, 10*len(ks)))
    17	    order = np.argsort(vals)[::-1]
    18	    vals = [float(vals[i]) for i in order]
    19	    residual = float(np.linalg.norm(herm @ vecs[:, order[0]] - vals[0] * vecs[:, order[0]]))
    20	    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
    21	                numerical_abscissa=vals[0], leading=vals, leading_residual=residual)
    22
    23
    24	def main():
    25	    p = argparse.ArgumentParser()
    26	    p.add_argument('--n', type=int, default=16)
    27	    p.add_argument('--Lambda', type=int, default=112)
    28	    p.add_argument('--nev', type=int, default=4)
    29	    p.add_argument('--output', type=Path, default=Path('results/stability_abscissa_n16.json'))
    30	    a = p.parse_args()
    31	    out = {'cases': [run_case(a.n, a.Lambda, moving, a.nev) for moving in (False, True)]}
    32	    a.output.write_text(json.dumps(out, indent=2)+'\n')
    33	    print(json.dumps(out, indent=2))
    34
    35
    36	if __name__ == '__main__':
    37	    main()
```

### UTC 2026-12-30T05:29:03.133899+00:00

Command: `nl -ba src/stability_force_check.py`

Exit status: 0

```text
     1	"""Independent check of the low-frequency force cancellation."""
     2	import argparse
     3	import json
     4	import math
     5	from pathlib import Path
     6
     7	from stability import base_profile, norm2
     8
     9
    10	def nonlinear(w):
    11	    out = {}
    12	    for p, wp in w.items():
    13	        p2 = norm2(p)
    14	        for q, wq in w.items():
    15	            k = p[0] + q[0], p[1] + q[1]
    16	            coeff = (p[1]*q[0] - p[0]*q[1]) / p2
    17	            out[k] = out.get(k, 0j) + coeff*wp*wq
    18	    return {k: v for k, v in out.items() if abs(v) > 1e-12}
    19
    20
    21	def check(n, moving):
    22	    w = base_profile(n, 1, 1, moving)
    23	    c = (1, math.sqrt(2)) if moving else (0., 0.)
    24	    nu = n**-4
    25	    N = nonlinear(w)
    26	    force = {}
    27	    for k in set(w) | set(N):
    28	        k2 = norm2(k)
    29	        value = -1j*(c[0]*k[0] + c[1]*k[1])*w.get(k, 0j) - N.get(k, 0j)
    30	        value += (nu*k2 + (1-nu)*(k2 == 1))*w.get(k, 0j)
    31	        if abs(value) > 1e-12:
    32	            force[k] = value
    33	    threshold = (n-4)**2
    34	    low = {k: v for k, v in force.items() if norm2(k) < threshold}
    35	    return dict(n=n, moving=moving, force_modes=len(force), nonlinear_modes=len(N),
    36	                max_low_abs=max((abs(v) for k,v in low.items()), default=0.),
    37	                low_modes_above_tolerance=len(low),
    38	                min_force_radius=min((norm2(k)**.5 for k in force), default=0.),
    39	                max_force_radius=max((norm2(k)**.5 for k in force), default=0.),
    40	                low_examples=[dict(k=k, abs=abs(v)) for k,v in sorted(low.items())[:8]])
    41
    42
    43	def main():
    44	    p=argparse.ArgumentParser()
    45	    p.add_argument('--n',nargs='+',type=int,default=[16,32])
    46	    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
    47	    a=p.parse_args()
    48	    out={'cases':[check(n,m) for n in a.n for m in (False,True)]}
    49	    a.output.write_text(json.dumps(out,indent=2)+'\n')
    50	    print(json.dumps(out,indent=2))
    51
    52
    53	if __name__=='__main__':
    54	    main()
```

### UTC 2026-12-30T05:29:03.135062+00:00

Command: `nl -ba notes/stability.md`

Exit status: 0

```text
     1	# Linear stability of the jointly designed steady profiles
     2
     3	The exact family in stationary.md prescribes the force together with the profile. This stability continuation was checked under GPT-6.1 Terra ultra, while the earlier exact-family work remains recorded under GPT-6.3 Astra persistent. For this audit the force is held fixed after the profile is constructed. A perturbation therefore evolves under the linearization of the Navier–Stokes drift plus the prescribed drag and viscosity. The calculation is separate from the white-noise trajectories and does not claim stability of a randomly forced attractor.
     4
     5	For a base Fourier field w* the linearized nonlinear coefficient on a perturbation mode q is assembled exactly as
     6
     7	$$
     8	\delta N_{p+q}=(p_yq_x-p_xq_y)\left(|p|^{-2}-|q|^{-2}\right)w^*_p\,\delta w_q .
     9	$$
    10
    11	The matrix is projected to the disk |k| <= Lambda. The stationary version adds the diagonal damping -nu|k|^2-(1-nu)1_{|k|=1}. The travelling version adds c dot grad in the co-moving frame, which is skew-Hermitian in the Fourier L2 inner product. Its base profile uses the positive-frequency coefficient a(1-i)/2 at (n+1,n), followed by the complex-conjugate coefficient at the negative frequency. The stationary base uses a/2 at both conjugate partners. src/stability.py builds this sparse matrix. src/stability_abscissa.py computes the largest eigenvalue of its Hermitian part
    12
    13	$$
    14	\omega(A)=\lambda_{\max}\frac{A+A^*}{2},
    15	$$
    16
    17	which is the instantaneous maximum growth rate of the perturbation L2 norm. A positive value proves that the fixed-force linearized flow is not contractive in that norm. It does not by itself prove a positive spectral eigenvalue.
    18
    19	At n=16 the occupied base profile reaches radius 106.44, so Lambda=112 includes every base mode. The full projected matrix has dimension 39,380 and 486,472 nonzero entries. Its numerical abscissa is
    20
    21	| motion | largest Hermitian-part eigenvalue | residual |
    22	| --- | ---: | ---: |
    23	| stationary | 2283.237723467673 | 2.12e-12 |
    24	| travelling, c=(1,sqrt(2)) | 2291.882022588652 | 1.64e-12 |
    25
    26	The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.
    27
    28	Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.
    29
    30	A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.
    31
    32	The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That old output is preserved with legacy_real_moving in its filename. The corrected full Arnoldi calculation was not rerun because the Hermitian-part audit gives the required stability check. It was interrupted after several minutes without output. The failed attempt is retained in the log. The Hermitian-part calculation finished in seconds and gives the reproducible stability statement above.
    33
    34	These results sharpen the scope of the exact stationary construction. It is an algebraically closed solution family with independently controlled quartic transfers, while its fixed-force perturbation dynamics can amplify perturbation energy. The construction therefore supplies a transfer counterexample and a stability diagnostic, not a model of a stable turbulent stationary state.
    35
    36	Reproduce with the Swift environment and one worker.
    37
    38	~~~sh
    39	PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 32 --nev 6 --output results/stability_n16_L32.json
    40	PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 48 --nev 4 --output results/stability_n16_L48.json
    41	PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 16 --Lambda 112 --nev 4 --output results/stability_abscissa_n16.json
    42	PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 32 --Lambda 224 --nev 2 --output results/stability_abscissa_n32.json
    43	PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
    44	~~~
```

### UTC 2026-12-30T05:29:03.136479+00:00

Command: `nl -ba ../research/verification/PC-1641-growth/finite.py`

Exit status: 0

```text
     1	"""Direct Hermitian-part assembly for the stationary and travelling PC-1641 profiles."""
     2	import argparse
     3	import cmath
     4	import math
     5
     6	import numpy as np
     7	from scipy.sparse import coo_matrix
     8	from scipy.sparse.linalg import eigsh
     9
    10
    11	def profile(n, moving, theta, psi):
    12	    a = 2*n + 1 + 1/(2*n + 1)
    13	    positive = {
    14	        (1, 0): -0.5,
    15	        (n, n): n,
    16	        (n+1, n): a*(1-1j*moving)/2,
    17	        (0, n): n/2,
    18	        (2, -2*n): cmath.exp(1j*theta)*n/2,
    19	        (2*n, -n): 2*n,
    20	        (1-6*n, 3*n): cmath.exp(1j*psi)*2*n,
    21	    }
    22	    return positive | {(-x, -y): complex(z).conjugate() for (x, y), z in positive.items()}
    23
    24
    25	def low_force(w, speed):
    26	    # Ordered Euler convolution at (1,0), and the net forcing after advection and drag.
    27	    total = 0j
    28	    for (x, y), a in w.items():
    29	        b = w.get((1-x, -y), 0j)
    30	        total += y*a*b/(x*x+y*y)
    31	    return (1-1j*speed)*w[1, 0]-total
    32
    33
    34	def hermitian(n, w):
    35	    radius = 7*n
    36	    grid = np.arange(-radius, radius+1, dtype=np.int32)
    37	    norm_sq = grid[:, None]**2 + grid[None, :]**2
    38	    x, y = np.nonzero((norm_sq > 0) & (norm_sq <= radius**2))
    39	    x -= radius
    40	    y -= radius
    41	    q2 = x*x + y*y
    42	    side = 2*radius+1
    43	    namespace = np.full((side, side), -1, dtype=np.int32)
    44	    ids = np.arange(len(x), dtype=np.int32)
    45	    namespace[x+radius, y+radius] = ids
    46	    rows, cols = [ids], [ids]
    47	    coeffs = [np.where(q2 == 1, -1., -q2/n**4)]
    48	    for (a, b), amp in w.items():
    49	        tx, ty = x + a, y + b
    50	        k2 = tx*tx + ty*ty
    51	        keep = (k2 > 0) & (k2 <= radius**2)
    52	        rows.append(namespace[tx[keep]+radius, ty[keep]+radius])
    53	        cols.append(ids[keep])
    54	        coeffs.append(0.5*amp*(b*x[keep]-a*y[keep])*(1/k2[keep]-1/q2[keep]))
    55	    h = coo_matrix((np.concatenate(coeffs), (np.concatenate(rows), np.concatenate(cols))),
    56	                   shape=(len(ids), len(ids))).tocsr()
    57	    skew = h - h.getH()
    58	    assert not skew.nnz or abs(skew.data).max() < 1.e-11
    59	    return h
    60
    61
    62	def verify(n, s, theta, psi):
    63	    w = profile(n, s, theta, psi)
    64	    force = low_force(w, s)
    65	    assert abs(force) < 1.e-8
    66	    h = hermitian(n, w)
    67	    rng = np.random.default_rng(1641)
    68	    val, vec = eigsh(h, k=1, which='LA', tol=1.e-11, v0=rng.normal(size=h.shape[0]))
    69	    residual = np.linalg.norm(h@vec[:, 0] - val[0]*vec[:, 0])
    70	    assert residual < 1.e-5
    71	    print(n, s, theta, psi, 'n_modes', h.shape[0], 'force_e_abs', abs(force),
    72	          'abscissa', val[0], 'scaled', val[0]/n**2, 'residual', residual, flush=True)
    73
    74
    75	if __name__ == '__main__':
    76	    parser = argparse.ArgumentParser()
    77	    parser.add_argument('n', type=int, nargs='+')
    78	    args = parser.parse_args()
    79	    for n in args.n:
    80	        assert n >= 16
    81	        print('old steady field with moving derivative, |force_e|',
    82	              abs(low_force(profile(n, 0, 0, 0), 1)), flush=True)
    83	        for s in (0, 1):
    84	            verify(n, s, 0, 0)
    85	            verify(n, s, math.pi/3, -math.pi/5)
```

### UTC 2026-12-30T05:29:03.137798+00:00

Command: `nl -ba ../research/verification/PC-1641-growth/finite.txt`

Exit status: 0

```text
     1	old steady field with moving derivative, |force_e| 0.5
     2	16 0 0 0 n_modes 39380 force_e_abs 0.0 abscissa 2283.2377234676687 scaled 8.918897357295581 residual 7.274938418353949e-12
     3	16 0 1.0471975511965976 -0.6283185307179586 n_modes 39380 force_e_abs 0.0 abscissa 2283.237723471 scaled 8.918897357308595 residual 9.108069268727684e-12
     4	16 1 0 0 n_modes 39380 force_e_abs 0.0 abscissa 2291.8820225886584 scaled 8.952664150736947 residual 9.154537121218738e-12
     5	16 1 1.0471975511965976 -0.6283185307179586 n_modes 39380 force_e_abs 0.0 abscissa 2291.8820225824743 scaled 8.95266415071279 residual 1.457853062822567e-11
     6	old steady field with moving derivative, |force_e| 0.5
     7	32 0 0 0 n_modes 157584 force_e_abs 0.0 abscissa 9175.446885130572 scaled 8.960397348760324 residual 2.411719112008262e-11
     8	32 0 1.0471975511965976 -0.6283185307179586 n_modes 157584 force_e_abs 0.0 abscissa 9175.446885131425 scaled 8.960397348761157 residual 2.947205329573304e-11
     9	32 1 0 0 n_modes 157584 force_e_abs 0.0 abscissa 9206.931003214151 scaled 8.99114355782632 residual 3.6798076596741586e-11
    10	32 1 1.0471975511965976 -0.6283185307179586 n_modes 157584 force_e_abs 0.0 abscissa 9206.931003213114 scaled 8.991143557825307 residual 2.8498150889261955e-11
```

### UTC 2026-12-30T05:29:03.139048+00:00

Command: `rg -n -i stability|travell|moving|oscillat|wave|lineariz|rayleigh|n²|n\^2 issue.md README.md src notes/stability.md`

Exit status: 0

```text
notes/stability.md:1:# Linear stability of the jointly designed steady profiles
notes/stability.md:3:The exact family in stationary.md prescribes the force together with the profile. This stability continuation was checked under GPT-6.1 Terra ultra, while the earlier exact-family work remains recorded under GPT-6.3 Astra persistent. For this audit the force is held fixed after the profile is constructed. A perturbation therefore evolves under the linearization of the Navier–Stokes drift plus the prescribed drag and viscosity. The calculation is separate from the white-noise trajectories and does not claim stability of a randomly forced attractor.
notes/stability.md:5:For a base Fourier field w* the linearized nonlinear coefficient on a perturbation mode q is assembled exactly as
notes/stability.md:11:The matrix is projected to the disk |k| <= Lambda. The stationary version adds the diagonal damping -nu|k|^2-(1-nu)1_{|k|=1}. The travelling version adds c dot grad in the co-moving frame, which is skew-Hermitian in the Fourier L2 inner product. Its base profile uses the positive-frequency coefficient a(1-i)/2 at (n+1,n), followed by the complex-conjugate coefficient at the negative frequency. The stationary base uses a/2 at both conjugate partners. src/stability.py builds this sparse matrix. src/stability_abscissa.py computes the largest eigenvalue of its Hermitian part
notes/stability.md:17:which is the instantaneous maximum growth rate of the perturbation L2 norm. A positive value proves that the fixed-force linearized flow is not contractive in that norm. It does not by itself prove a positive spectral eigenvalue.
notes/stability.md:24:| travelling, c=(1,sqrt(2)) | 2291.882022588652 | 1.64e-12 |
notes/stability.md:26:The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.
notes/stability.md:28:Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.
notes/stability.md:30:A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.
notes/stability.md:32:The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That old output is preserved with legacy_real_moving in its filename. The corrected full Arnoldi calculation was not rerun because the Hermitian-part audit gives the required stability check. It was interrupted after several minutes without output. The failed attempt is retained in the log. The Hermitian-part calculation finished in seconds and gives the reproducible stability statement above.
notes/stability.md:34:These results sharpen the scope of the exact stationary construction. It is an algebraically closed solution family with independently controlled quartic transfers, while its fixed-force perturbation dynamics can amplify perturbation energy. The construction therefore supplies a transfer counterexample and a stability diagnostic, not a model of a stable turbulent stationary state.
notes/stability.md:39:PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 32 --nev 6 --output results/stability_n16_L32.json
notes/stability.md:40:PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 48 --nev 4 --output results/stability_n16_L48.json
notes/stability.md:41:PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 16 --Lambda 112 --nev 4 --output results/stability_abscissa_n16.json
notes/stability.md:42:PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 32 --Lambda 224 --nev 2 --output results/stability_abscissa_n32.json
notes/stability.md:43:PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
issue.md:14:- PCR-656 uses the stress of neighboring Fourier carriers to sustain a shear and varies an amplitude law to match third-order tensors. Here two five-wave correlations independently control the two additional exports at fixed fourth-order tensors and force covariance. https://github.com/OpenRSI-Foundation/physics-commons/issues/656
issue.md:18:For every fixed real pair $(\beta,\sigma)$ and all sufficiently large integers $n$, smooth time-ergodic travelling solutions on the $2\pi$ torus with viscosity $n^{-4}$, lowest-shell drag $1-n^{-4}$ and forcing in $[n-4,14n]$ realize $(\Pi_E,\Pi_Z,\Pi_C,\Pi_B,\Pi_S)=(-1/2,-1/2,-3/2,\beta,\sigma)$ at every sharp cutoff $2\le K<n-4$, using half-quadratic energy and enstrophy. At each $n$ the laws match all space-time velocity tensors through degree four and the force covariance, all net gap transfers involve both widely separated bands, and the fixed targets persist on interior windows in the Gaussian-filter limit. For stationary solutions driven by homogeneous additive white noise, with uniform drag and ordinary viscosity, $H_K=e^{-|k|^2/(2K^2)}$, $G=H_K^2$, noise variance rate $q$ and $M=E\omega^2$, we prove $\max(\Pi_{S_G},-\Pi_{B_{H_K}})\ge c_0 qM$ for some $c_0>0$ along any sufficiently advanced sequence with $q_G/q\to1$, $M_G/M$ uniformly interior to $(0,1)$ and bounded $B_{H_{\sqrt2 K}}/M^2$. In the endpoint regime where the retained fraction tends to one, vanishing B and S exports force a zero-atom plus Gaussian one-point limit for normalized vorticity, with atom mass equal to the limiting fraction of enstrophy flux beyond the cutoff.
issue.md:77:The finite Gaussian filter can reverse the sharp sign. For the moving profile with $(\beta,\sigma)=(2,3)$ at $K=\sqrt n$, the S export is approximately $-9.991$, $+2.829$, $+2.977$ for $n=16,32,64$. For this target and cutoff path an outward-rounded rational certificate gives a negative Gaussian S export exactly for integers $16\le n\le23$ and a positive one for all $n\ge24$, for both motion choices. A separate 52-digit sum over 1,420 ordered quintets checked 46 sharp cases including the parameter rectangle's corners. Original DNS time series from Bowman were unavailable. The comparison with Figs. 4, 5, 9 and 10 measures the printed paths, with reading errors documented in the materials.
issue.md:81:Holding the manufactured force fixed, the Hermitian part of the linearized perturbation operator has numerical abscissa 2283.24 at n=16 and 9175.45 at n=32 after including all occupied base modes. This shows transient L2 amplification in the exact construction and does not assert a positive spectral eigenvalue or stability behavior under white forcing.
README.md:7:An exact family of forced solutions on the torus permits **independent choices of B and S export** on a widening inverse-flux interval. For any two fixed finite real targets, sufficiently separated modes realize both targets, with C export −3/2, energy and enstrophy exports −1/2 each. The velocity moment tensors through order four and force covariance match across the family. An irrationally travelling version is time ergodic. All net transfer comes from mixed low and high modes. Forcing is jointly designed with the solution and can do work of both signs. Generic white-driven turbulence, selection of a local cascade and direct-range asymptotics remain open. [Theorem and derivation](../notes/stationary.md) · [Initial attempts](../notes/attempts.md) · [Fixed-force linear stability audit](../notes/stability.md)
README.md:17:The third command verifies both continuous phase variables by exact Laurent algebra for eight static or travelling cases. An independent physical-space test uses NumPy and SciPy with a single worker. Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B src/grid_check.py` on a platform with extended-precision long double. The first two grids are intentional aliasing controls. [Audit](../notes/steady_audit.md) · [Grid and output-truncation tests](../notes/grid.md)
README.md:67:The input-band locality run uses the same frames and recomputes the nonlinear term after removing each input band. The stride-two result has 501 frames, 21 masks per frame and a maximum unmasked comparison error of $8.35\times10^{-14}$. Its finite-window means show IR-only dominance for $K=8,12,16$ at $\lambda=2$, with structural empty bands in some $\lambda=4$ rows. [Locality derivation and results](../notes/locality.md) · [Comparison results](../results/locality_base_stride2.json)
src/stability_force_check.py:7:from stability import base_profile, norm2
src/stability_force_check.py:21:def check(n, moving):
src/stability_force_check.py:22:    w = base_profile(n, 1, 1, moving)
src/stability_force_check.py:23:    c = (1, math.sqrt(2)) if moving else (0., 0.)
src/stability_force_check.py:35:    return dict(n=n, moving=moving, force_modes=len(force), nonlinear_modes=len(N),
src/stability_force_check.py:46:    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
src/phase_check.py:1:"""Verify the two-phase steady and travelling solutions by exact Fourier algebra.
src/phase_check.py:95:def make_solution(n, moving):
src/phase_check.py:102:    if moving:
src/phase_check.py:105:    # For the travelling wave, dot w = -(partial_x + sqrt(2) partial_y) w.
src/phase_check.py:106:    dt = drift_derivative(w) if moving else {}
src/phase_check.py:139:def check_force(n, moving, force):
src/phase_check.py:159:    if moving:
src/phase_check.py:186:def audit(n, moving):
src/phase_check.py:187:    w, dt, nonlinear, damping, force = make_solution(n, moving)
src/phase_check.py:189:    count = check_force(n, moving, force)
src/phase_check.py:191:    amplitude_factor = 2 if moving else 1
src/phase_check.py:232:    return {'n': n, 'c': ['1', 'sqrt(2)'] if moving else ['0', '0'],
src/phase_check.py:245:        'cases': [audit(n, moving) for n in (16, 17, 257, 65537) for moving in (False, True)],
src/grid_check.py:1:"""Independent physical-space quadrature of the challenge and travelling waves.
src/stability_abscissa.py:1:"""Numerical-abscissa audit for the full finite Galerkin stability matrix."""
src/stability_abscissa.py:9:from stability import matrix
src/stability_abscissa.py:12:def run_case(n, Lambda, moving, nev):
src/stability_abscissa.py:13:    mat, ks, base = matrix(n, Lambda, moving=moving)
src/stability_abscissa.py:20:    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
src/stability_abscissa.py:29:    p.add_argument('--output', type=Path, default=Path('results/stability_abscissa_n16.json'))
src/stability_abscissa.py:31:    out = {'cases': [run_case(a.n, a.Lambda, moving, a.nev) for moving in (False, True)]}
src/steady.py:18:def waves(n, t, r):
src/steady.py:29:    return signed_pairs((x, y, Q(a, 2)) for x, y, a in waves(n, t, r))
src/steady.py:91:    high = [(x, y, a) for x, y, a in waves(n, 1, 1)[1:]]
src/gaussian.py:45:def cosines(n, moving):
src/gaussian.py:48:    md = (4*n*n + (1+moving)*a*a)/2
src/gaussian.py:57:def shells(n, moving):
src/gaussian.py:59:    w, _, nl, _, _ = make_solution(n, moving)
src/gaussian.py:73:    ct, cp = cosines(n, moving)
src/gaussian.py:104:def run(moving):
src/gaussian.py:107:        amplitudes = shells(n, moving)
src/gaussian.py:113:    a = shells(16, moving)
src/gaussian.py:118:    return {'moving': moving, 'signs_negative_at': [n for n, _, h in values if h < 0],
src/stability.py:1:"""Finite-Galerkin linear stability audit for the jointly forced stationary family.
src/stability.py:4:Fourier linearization of N(w) + d(w), projected to a disk of radius Lambda.
src/stability.py:5:The optional travelling calculation adds c dot grad in the co-moving frame.
src/stability.py:30:def base_profile(n, theta_sign=1, psi_sign=1, moving=False):
src/stability.py:31:    """Numerical travelling or stationary profile with conjugate partners."""
src/stability.py:36:        (n+1, n): a*(1-1j)/2 if moving else a/2,
src/stability.py:48:def matrix(n, Lambda, theta_sign=1, psi_sign=1, moving=False):
src/stability.py:49:    base = base_profile(n, theta_sign, psi_sign, moving)
src/stability.py:58:        if moving:
src/stability.py:84:def run_case(n, Lambda, moving, theta_sign=1, psi_sign=1, nev=8):
src/stability.py:85:    mat, ks, base = matrix(n, Lambda, theta_sign, psi_sign, moving)
src/stability.py:90:    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
src/stability.py:102:    parser.add_argument('--output', type=Path, default=Path('results/stability.json'))
src/stability.py:108:            for moving in (False, True):
src/stability.py:109:                cases.append(run_case(n, Lambda, moving, nev=args.nev))
src/truncation.py:44:    # Remove the compensation wave. The nonlinear drift reappears, allowing
```

### UTC 2026-12-30T05:30:17.615237+00:00

Command: `nl -ba src/phase_check.py`

Exit status: 0

```text
     1	"""Verify the two-phase steady and travelling solutions by exact Fourier algebra.
     2
     3	Run from the problem directory with Python 3.10+ (standard library only):
     4	    python3 -B src/phase_check.py > results/phase_check.json
     5
     6	Each coefficient is rational. The monomials carry the spatial frequencies,
     7	the powers of exp(i theta), exp(i psi), and two bits for i and sqrt(2).
     8	No sampling in either angle or time is used.
     9	"""
    10	from collections import defaultdict
    11	from fractions import Fraction as Q
    12	from itertools import combinations_with_replacement
    13	import json
    14	from typing import NamedTuple
    15
    16
    17	class Term(NamedTuple):
    18	    x: int
    19	    y: int
    20	    theta: int = 0
    21	    psi: int = 0
    22	    imag: int = 0
    23	    root: int = 0
    24
    25	    def norm2(self):
    26	        return self.x**2 + self.y**2
    27
    28
    29	def clean(series):
    30	    return {key: value for key, value in series.items() if value}
    31
    32
    33	def combine(*weighted):
    34	    result = defaultdict(Q)
    35	    for weight, series in weighted:
    36	        for key, value in series.items():
    37	            result[key] += weight * value
    38	    return clean(result)
    39
    40
    41	def conjugate(series):
    42	    return {
    43	        Term(-k.x, -k.y, -k.theta, -k.psi, k.imag, k.root): -z if k.imag else z
    44	        for k, z in series.items()
    45	    }
    46
    47
    48	def multiply_terms(p, q):
    49	    # Reduce i^2 = -1 and sqrt(2)^2 = 2 immediately.
    50	    factor = (-1 if p.imag and q.imag else 1) * (2 if p.root and q.root else 1)
    51	    term = Term(p.x + q.x, p.y + q.y, p.theta + q.theta, p.psi + q.psi,
    52	                p.imag ^ q.imag, p.root ^ q.root)
    53	    return term, factor
    54
    55
    56	def product(a, b, *, euler=False):
    57	    result = defaultdict(Q)
    58	    for p, u in a.items():
    59	        for q, v in b.items():
    60	            factor = Q(p.y*q.x - p.x*q.y, p.norm2()) if euler else 1
    61	            if factor:
    62	                term, sign = multiply_terms(p, q)
    63	                result[term] += sign * factor * u * v
    64	    return clean(result)
    65
    66
    67	def mean_product(a, b):
    68	    by_frequency = defaultdict(list)
    69	    for q, value in b.items():
    70	        by_frequency[-q.x, -q.y].append((q, value))
    71	    result = defaultdict(Q)
    72	    for p, u in a.items():
    73	        for q, v in by_frequency[p.x, p.y]:
    74	            term, sign = multiply_terms(p, q)
    75	            result[term] += sign * u * v
    76	    return clean(result)
    77
    78
    79	def scalar(value):
    80	    return {Term(0, 0): value} if value else {}
    81
    82
    83	def angular(constant, theta, psi):
    84	    return combine((1, scalar(constant)), (Q(1, 2), {
    85	        Term(0, 0, 1, 0): theta, Term(0, 0, -1, 0): theta,
    86	        Term(0, 0, 0, 1): psi, Term(0, 0, 0, -1): psi,
    87	    }))
    88
    89
    90	def check(label, actual, expected):
    91	    if actual != expected:
    92	        raise AssertionError((label, actual, expected))
    93
    94
    95	def make_solution(n, moving):
    96	    a = 2*n + 1 + Q(1, 2*n + 1)
    97	    positive = {
    98	        Term(1, 0): Q(-1, 2), Term(n, n): Q(n), Term(n+1, n): a/2,
    99	        Term(0, n): Q(n, 2), Term(2, -2*n, theta=1): Q(n, 2),
   100	        Term(2*n, -n): Q(2*n), Term(1-6*n, 3*n, psi=1): Q(2*n),
   101	    }
   102	    if moving:
   103	        positive[Term(n+1, n, imag=1)] = -a/2
   104	    w = positive | conjugate(positive)
   105	    # For the travelling wave, dot w = -(partial_x + sqrt(2) partial_y) w.
   106	    dt = drift_derivative(w) if moving else {}
   107	    damping = {k: -z if k.norm2() == 1 else -z * Q(k.norm2(), n**4)
   108	               for k, z in w.items()}
   109	    nonlinear = product(w, w, euler=True)
   110	    force = combine((1, dt), (-1, nonlinear), (-1, damping))
   111	    return w, dt, nonlinear, damping, force
   112
   113
   114	def drift_derivative(w):
   115	    result = defaultdict(Q)
   116	    for p, value in w.items():
   117	        for unit, multiplier in [(Term(0, 0, imag=1), -p.x),
   118	                                 (Term(0, 0, imag=1, root=1), -p.y)]:
   119	            term, sign = multiply_terms(p, unit)
   120	            result[term] += sign * multiplier * value
   121	    return clean(result)
   122
   123
   124	def check_closed_words(w):
   125	    # Count each frequency once, regardless of the fixed complex amplitude.
   126	    modes = sorted({k[:4] for k in w})
   127	    counts = []
   128	    for length in range(1, 5):
   129	        closed = 0
   130	        for word in combinations_with_replacement(modes, length):
   131	            x, y, theta, psi = map(sum, zip(*word))
   132	            if x == y == 0:
   133	                check(('translated moment', word), (theta, psi), (0, 0))
   134	                closed += 1
   135	        counts.append(closed)
   136	    return counts
   137
   138
   139	def check_force(n, moving, force):
   140	    check('real force', conjugate(force), force)
   141	    phases = defaultdict(set)
   142	    for k in force:
   143	        if not (n-4)**2 <= k.norm2() <= (14*n)**2:
   144	            raise AssertionError(('force outside band', k))
   145	        phases[k[:2]].add(k[2:4])
   146	    # Every mode has one angle monomial, hence its covariance is independent
   147	    # of both angles. Compare the two bispectra including every coefficient.
   148	    check('phases per force mode', {len(tags) for tags in phases.values()}, {1})
   149
   150	    def mode(x, y):
   151	        return {k: z for k, z in force.items() if k[:2] == (x, y)}
   152
   153	    a = mode(-1, n)
   154	    first = product(product(a, a), mode(2, -2*n))
   155	    second = product(product(mode(2*n-1, -n), mode(2*n, -n)), mode(1-4*n, 2*n))
   156	    r_factor = 4*n**3 * (Q(1, 5*n*n) - Q(1, (1-6*n)**2 + 9*n*n))
   157	    t_prime = {Term(0, 0, theta=1): Q(2*(n*n+1), n**3)}
   158	    r = {Term(0, 0, psi=1): Q(10, n)}
   159	    if moving:
   160	        t_prime[Term(0, 0, theta=1, imag=1)] = -n
   161	        t_prime[Term(0, 0, theta=1, imag=1, root=1)] = n*n
   162	        r[Term(0, 0, psi=1, imag=1)] = -4*n*n
   163	        r[Term(0, 0, psi=1, imag=1, root=1)] = 2*n*n
   164	    check('theta bispectrum', first, combine((Q(n*n-1, 4)**2, t_prime)))
   165	    check('psi bispectrum', second, combine(((Q(1, 5)-n*n)*r_factor, r)))
   166	    return len(phases)
   167
   168
   169	def derivatives(w, rhs, g1, g2):
   170	    # Only 0, 1 and 2 occur below the gap in the filtered inputs.
   171	    # Apply both factors of the filter explicitly in B.
   172	    def low(series):
   173	        weights = {0: Q(1), 1: g1, 4: g2}
   174	        return {k: value * weights[k.norm2()] for k, value in series.items()
   175	                if k.norm2() in weights}
   176
   177	    z = low(w)
   178	    square = product(w, w)
   179	    c = mean_product(product(z, product(z, z)), low(rhs))
   180	    b = mean_product(low(square), low(product(w, rhs)))
   181	    s1 = mean_product(product(w, square), low(rhs))
   182	    s2 = mean_product(product(z, square), rhs)
   183	    return [combine((4, c)), combine((4, b)), combine((1, s1), (3, s2))]
   184
   185
   186	def audit(n, moving):
   187	    w, dt, nonlinear, damping, force = make_solution(n, moving)
   188	    closed = check_closed_words(w)
   189	    count = check_force(n, moving, force)
   190	    a = Q(2*(2*n*n+2*n+1), 2*n+1)
   191	    amplitude_factor = 2 if moving else 1
   192	    md = (4*n*n + amplitude_factor*a*a)/2
   193	    mo = 17*n*n
   194	    m = md + mo
   195	    length2 = 2*n*n + 2*n + 1
   196	    j = (8*n**4 + amplitude_factor*a*a*length2 + n**2*(5*n*n+4)
   197	         + 16*n**2*(50*n*n-12*n+1)) / (2*n**4)
   198	    high = {k: value for k, value in w.items() if k.norm2() > 1}
   199	    check('high viscous enstrophy loss', mean_product(high, damping), scalar(-j))
   200	    check('enstrophy injection', mean_product(w, force), scalar(Q(1, 2) + j))
   201	    energy_gradient = {k: value / k.norm2() for k, value in w.items()}
   202	    check('energy injection', mean_product(energy_gradient, force), scalar(Q(1, 2) + m/n**4))
   203	    work_d = a*(1-Q(1, length2))/4 + Q(2, n*n)
   204	    work_d_prime = -a*(2*n*n-1)/(4*length2) + amplitude_factor*a*a/(2*n**4)
   205	    for length, work in [(2*n*n, work_d), (length2, work_d_prime)]:
   206	        carrier = {k: z for k, z in energy_gradient.items() if k.norm2() == length}
   207	        check('carrier work', mean_product(carrier, force), scalar(work))
   208	    if not work_d_prime < 0 < work_d:
   209	        raise AssertionError(('carrier work signs', work_d, work_d_prime))
   210	    lam = Q(4*n*n+2*n+1, 2*n**4)
   211	    gamma2 = amplitude_factor*(2*n*a)**2
   212	    u = -Q(n*n*(3*n*n+4), 8*(n*n+1))
   213	    v = 16*n**3 * (-Q(3, 5) + Q(3*n*n, (6*n-1)**2 + 9*n*n))
   214	    center = -Q(3, 4) - 9*md/4 - 3*mo
   215	    for g1, g2 in [(Q(1), Q(1)), (Q(2, 3), Q(1, 5))]:
   216	        values = [Q(3, 8)*g1**4, (m+Q(1, 2))**2+g2**2/8+gamma2*g1**2/2,
   217	                  g1*(Q(3, 8)+3*m/2)]
   218	        losses = [-Q(3, 2)*g1**4, -4*((m+Q(1, 2))*(j+Q(1, 2))+g2**2/8+gamma2*lam*g1**2/2),
   219	                  g1*(-Q(3, 2)-3*m-3*j)]
   220	        exports = [scalar(-Q(3, 2)*g1**4), angular(-g2**2, u*g2**2, 0),
   221	                   angular(g1*center, 3*u*g1/4, v*g1)]
   222	        check('values', derivatives(w, w, g1, g2), [scalar(4*x) for x in values])
   223	        check('stationarity', derivatives(w, dt, g1, g2), [{}, {}, {}])
   224	        check('damping', derivatives(w, damping, g1, g2), [scalar(x) for x in losses])
   225	        check('exports', derivatives(w, nonlinear, g1, g2), [combine((-1,x)) for x in exports])
   226	        check('forcing', derivatives(w, force, g1, g2),
   227	              [combine((1,x), (-1,scalar(y))) for x, y in zip(exports, losses)])
   228	        for high in [False, True]:
   229	            part = {k: x for k, x in w.items() if (k.norm2() > 1) == high}
   230	            rhs = product(part, part, euler=True)
   231	            check('one band', derivatives(part, rhs, g1, g2), [{}, {}, {}])
   232	    return {'n': n, 'c': ['1', 'sqrt(2)'] if moving else ['0', '0'],
   233	            'closed_multisets_by_degree': closed, 'force_mode_count': count,
   234	            'M_D': md, 'M_o': mo, 'J': j, 'U': u, 'W': v, 'S_center': center,
   235	            'energy_work_D': work_d, 'energy_work_D_prime': work_d_prime}
   236
   237
   238	def main():
   239	    report = {
   240	        'arithmetic': 'Q(i,sqrt(2))[exp(+-i theta), exp(+-i psi)]',
   241	        'filters_g1_g2': [['1', '1'], ['2/3', '1/5']],
   242	        'checks': ['closed words through degree four', 'force support and covariance',
   243	                   'two force bispectra', 'C B S values, time derivatives, I, D and exports',
   244	                   'single-band exports', 'energy and enstrophy injection', 'signed carrier work'],
   245	        'cases': [audit(n, moving) for n in (16, 17, 257, 65537) for moving in (False, True)],
   246	    }
   247	    print(json.dumps(report, default=str, indent=2))
   248
   249
   250	if __name__ == '__main__':
   251	    main()
```

### UTC 2026-12-30T05:30:17.617062+00:00

Command: `nl -ba src/steady.py`

Exit status: 0

```text
     1	"""Rational Fourier audit for the two-phase stationary family.
     2
     3	Use cosines with phases 0 or pi. Real even Fourier arrays suffice for these
     4	corners. All exports use the full, unprojected Euler quadratic convolution.
     5	"""
     6	import argparse
     7	from fractions import Fraction as Q
     8	from itertools import combinations_with_replacement, product
     9	import json
    10
    11	from baseline import average, clean, conv, euler, low, signed_pairs
    12
    13
    14	def norm2(p):
    15	    return p[0]**2 + p[1]**2
    16
    17
    18	def waves(n, t, r):
    19	    a = Q(2 * (2*n*n + 2*n + 1), 2*n + 1)
    20	    return [
    21	        (1, 0, -1),
    22	        (n, n, 2*n), (n+1, n, a),
    23	        (0, n, n), (2, -2*n, t*n),
    24	        (2*n, -n, 4*n), (1-6*n, 3*n, 4*n*r),
    25	    ]
    26
    27
    28	def field(n, t, r):
    29	    return signed_pairs((x, y, Q(a, 2)) for x, y, a in waves(n, t, r))
    30
    31
    32	def damping(w, n):
    33	    nu = Q(1, n**4)
    34	    return {k: -(nu*norm2(k) + (1-nu)*(norm2(k) == 1))*z for k, z in w.items()}
    35
    36
    37	def add(a, b):
    38	    return clean({k: a.get(k, 0) + b.get(k, 0) for k in set(a) | set(b)})
    39
    40
    41	def gradients(w, k):
    42	    """Fourier gradients from the three polynomial definitions, paired with RHS."""
    43	    z, ww = low(w, k), conv(w, w)
    44	    a = low(conv(z, conv(z, z)), k)
    45	    b = conv(w, low(ww, k))
    46	    s = low(conv(w, ww), k)
    47	    return {
    48	        'C': {p: 4*v for p, v in a.items()},
    49	        'B': {p: 4*v for p, v in b.items()},
    50	        'S': add(s, {p: 3*v for p, v in conv(z, ww).items()}),
    51	        'E': {p: v / norm2(p) for p, v in z.items()},
    52	        'Z': z,
    53	    }
    54
    55
    56	def theory(n, t, r):
    57	    a = Q(2 * (2*n*n + 2*n + 1), 2*n + 1)
    58	    md, mo = Q((2*n)**2 + a*a, 2), 17*n*n
    59	    u = -(Q(2, n) - Q(2*n, 4+4*n*n))*n**3 / 4
    60	    v = (Q(-3, 5*n) + Q(3*n, (6*n-1)**2 + 9*n*n))*(4*n)**4 / 16
    61	    return {'C': -Q(3, 2), 'B': -1 + t*u,
    62	            'S': -Q(3, 4) - 9*md/4 - 3*mo + 3*t*u/4 + r*v,
    63	            'E': -Q(1, 2), 'Z': -Q(1, 2)}
    64
    65
    66	def closed_leading_words():
    67	    """Enumerate short leading-vector resonances independently of n."""
    68	    letters = dict(D=(1, 1), T=(0, 1), U=(0, -2), R=(2, -1), V=(-6, 3))
    69	    letters.update({name.lower(): (-x, -y) for name, (x, y) in letters.items()})
    70	    words = []
    71	    for length in range(1, 5):
    72	        for word in combinations_with_replacement(letters, length):
    73	            if any(letter.swapcase() in word for letter in word):
    74	                continue
    75	            if all(sum(letters[letter][j] for letter in word) == 0 for j in (0, 1)):
    76	                words.append(''.join(word))
    77	    assert sorted(words) == ['RRRV', 'TTU', 'rrrv', 'ttu']
    78	    return words
    79
    80
    81	def check_inputs(n, t, r, f):
    82	    # Distinct third-order force statistics despite identical power spectra.
    83	    assert f[-1, n] == Q(n*n-1, 4)
    84	    assert f[2, -2*n] == Q(2*(1+n*n)*t, n**3)
    85	    assert f[2*n-1, -n] == -n*n + Q(1, 5)
    86	    assert f[2*n, -n] == Q(10, n)
    87	    assert f[1-4*n, 2*n] == 4*n**3*r*(Q(1, 5*n*n) - Q(1, (6*n-1)**2 + 9*n*n))
    88
    89
    90	def check_damping(n, w, table):
    91	    high = [(x, y, a) for x, y, a in waves(n, 1, 1)[1:]]
    92	    m = average(w, w) - Q(1, 2)
    93	    j = sum(Q(a*a*(x*x+y*y), 2*n**4) for x, y, a in high)
    94	    gamma = high[0][2] * high[1][2]
    95	    pair_rate = Q(4*n*n+2*n+1, 2*n**4)
    96	    assert table['C']['value'] == Q(3, 8)
    97	    assert table['C']['D'] == -Q(3, 2)
    98	    assert table['B']['value'] == (m+Q(1, 2))**2 + Q(1, 8) + gamma**2/2
    99	    assert table['S']['value'] == Q(3, 8) + 3*m/2
   100	    assert table['B']['D'] == -4*((m+Q(1, 2))*(j+Q(1, 2)) + Q(1, 8) + gamma**2*pair_rate/2)
   101	    assert table['S']['D'] == -Q(3, 2) - 3*m - 3*j
   102
   103
   104	def audit(n, t, r):
   105	    w = field(n, t, r)
   106	    nonlinear, d = euler(w), damping(w, n)
   107	    f = {k: -v for k, v in add(nonlinear, d).items()}
   108	    assert not add(add(nonlinear, f), d)
   109	    assert low(nonlinear, n//2) == low(w, 1)
   110	    assert min(map(norm2, f)) >= (n-4)**2
   111	    assert max(map(norm2, f)) <= (14*n)**2
   112	    check_inputs(n, t, r, f)
   113	    predicted = theory(n, t, r)
   114	    table = {}
   115	    for k in (2, n//2, 16*n):
   116	        for label, g in gradients(w, k).items():
   117	            export = -average(g, nonlinear)
   118	            pump, loss = average(g, f), average(g, d)
   119	            assert export == pump + loss
   120	            if k == 16*n:
   121	                assert export == 0
   122	            else:
   123	                assert export == predicted[label], (n, t, r, label, export, predicted[label])
   124	            if k == 2:
   125	                degree = 2 if label in ('E', 'Z') else 4
   126	                table[label] = dict(value=average(g, w)/degree, export=export, I=pump, D=loss)
   127	    check_damping(n, w, table)
   128	    # All-high and all-low evaluations keep the velocity-vorticity relation.
   129	    for block in (low(w, 1), {p: v for p, v in w.items() if norm2(p) > 1}):
   130	        nb = euler(block)
   131	        assert all(average(g, nb) == 0 for g in gradients(block, 2).values())
   132	    signature = [{k: a*a for k, a in src.items()} for src in (w, f)]
   133	    signature.extend([{k: w[k]*src.get(k, 0) for k in w} for src in (nonlinear, f)])
   134	    signature.append([(row['value'], row['D']) for row in table.values()])
   135	    return table, signature
   136
   137
   138	def main():
   139	    parser = argparse.ArgumentParser()
   140	    parser.add_argument('n', nargs='*', type=int, default=[16, 32, 64, 257])
   141	    args = parser.parse_args()
   142	    records = {'irreducible_words': closed_leading_words(), 'cases': []}
   143	    for n in args.n:
   144	        if n < 16:
   145	            raise ValueError('Use n >= 16')
   146	        reference = None
   147	        for t, r in product((1, -1), repeat=2):
   148	            table, signature = audit(n, t, r)
   149	            if reference is None:
   150	                reference = signature
   151	            assert reference == signature
   152	            assert t*table['B']['export'] < 0 and r*table['S']['export'] < 0
   153	            records['cases'].append(dict(n=n, cos_theta=t, cos_psi=r, gap=table))
   154	    print(json.dumps(records, default=str, indent=2))
   155
   156
   157	if __name__ == '__main__':
   158	    main()
```

### UTC 2026-12-30T05:30:17.619014+00:00

Command: `rg -n -i "travell|moving|co-moving|c[ =].*sqrt|stationar|forcing|sign|drift|\bN\b|Galerk" notes/stationary.md notes/steady_audit.md log.md`

Exit status: 0

```text
notes/steady_audit.md:3:The calculations below use the revised budgets on the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). They concern a particular family of forced, smooth periodic solutions. All spatial means are normalized on the square torus. The phase test is exact for each integer $n\ge16$. The [independent verifier](../src/phase_check.py) recomputes the Fourier identities in [eight cases](../results/phase_check.json).
notes/steady_audit.md:5:## 1. Testing stationarity, including a moving profile
notes/steady_audit.md:7:Write $e=(1,0)$ and $\omega=\ell+h$, with $\ell=-\cos x$. The table gives the positive-frequency terms of $h$ in the convention $\exp(i k\cdot x)$, with conjugate terms understood. Take $s=0$ for the static solution and $s=1$ for the travelling wave. Set $c=s(1,\sqrt 2)$ and $a=2n+1+1/(2n+1)$.
notes/steady_audit.md:11:| $D$ | $(n,n)$ | $n$ |
notes/steady_audit.md:12:| $D'$ | $(n+1,n)$ | $(1-is)a/2$ |
notes/steady_audit.md:13:| $T$ | $(0,n)$ | $n/2$ |
notes/steady_audit.md:14:| $T'$ | $(2,-2n)$ | $(n/2)e^{i\theta}$ |
notes/steady_audit.md:15:| $R$ | $(2n,-n)$ | $2n$ |
notes/steady_audit.md:18:Let $u=\nabla^\perp\Delta^{-1}\omega$ have zero mean. Write $v=u_x$ for its first component, with Fourier multiplier $i b_k$ for $b_k=k_y/|k|^2$. The damping rate is $\lambda_k=n^{-4}|k|^2+(1-n^{-4})\mathbf1_{|k|=1}$, so $d_k=-\lambda_k\omega_k$. Define a fixed forcing profile by $f=-c\cdot\nabla\omega-N-d$, with $N=-u\cdot\nabla\omega$. Translate all profiles by the same argument $x-ct+X$, where $X$ is uniform on the torus. The force is prescribed once the profile and translation have been chosen.
notes/steady_audit.md:20:Each frequency can be decomposed as $n$ times an integer leading vector plus an offset $j e$ with $|j|\le2$. In products of at most four factors let $[\cdot]_0$ retain zero leading vectors. A nonzero leading vector has length at least $n-8$ after the offsets, hence cannot be paired with a frequency of magnitude at most two. For two factors the stronger bound is $n-4$.
notes/steady_audit.md:25:[v h]_0=F,\qquad [N]_0=-\partial_x F=-H=\ell-s\ell'.
notes/steady_audit.md:28:Indeed the difference interaction of $D,D'$ gives the prefactor $2na(b_D-b_{D'})/2=1$ of $F$. The self-pairs give zero mean for $v h$. The low part of $-c\cdot\nabla\omega-d$ is also $\ell-s\ell'$. Thus the force has no low component, including every unoccupied low mode. Its entire support lies in $n-4\le |k|\le 14n$, using $2\max|k|<14n$ for the quadratic term. The phase shift of $D'$ is essential to the moving construction. Simply translating the static zero-mean velocity produces a spurious force at $e$ when $c_x\ne0$.
notes/steady_audit.md:30:For $s=1$ the flow $X\mapsto X-ct$ is ergodic for Haar measure. Every nonconstant Fourier character has nonzero frequency $k_x+\sqrt2 k_y$. The field and force process inherits this property. For a finite Fourier observable $A(X)$ the absolute error of a time average over length $L$ is bounded by
notes/steady_audit.md:36:The spatially averaged budgets are independent of time for both profiles, so their time-window error is exactly zero. The moving example has discrete temporal spectrum and oscillatory correlations. The static homogeneous ensemble need not be time ergodic.
notes/steady_audit.md:40:In a word in the signed high letters let $d,t,u,r,v_*$ be the signed counts of the leading vectors of $D$ (including $D'$), $T,T',R,R'$ respectively. Put $q=r-3v_*$. Closing the leading vectors gives
notes/steady_audit.md:48:Uniform translation enforces precisely this closure for products at arbitrary points and times. A derivative, a velocity component, a Fourier projection or a fixed time shift only multiplies each Fourier coefficient by a phase-independent factor. The full velocity moment tensors of degrees one through four coincide across all $(\theta,\psi)$ at fixed $n,s$. The same argument covers the force covariance since the prescribed force is a sum of linear and quadratic operations. The work and quadratic transfer spectra also agree mode by mode.
notes/steady_audit.md:56:\widehat f_{T-e}&=(n^2-1)/4, &
notes/steady_audit.md:58:\widehat f_{R-e}&=-n^2+1/5, &
notes/steady_audit.md:64:For example $T-e$ receives the pair $(-e,T)$, while the competing $(-T,-T')$ gives $T-2e$. The sideband $R-e$ receives $(-e,R)$ and $R+R'$ receives $(R,R')$, while $(-R,-R)$ misses by $e$. The modes $T'$ and $R$ have no quadratic source. For distinct inputs the symmetrized multiplier of $N$ is $(p_y q_x-p_x q_y)(|p|^{-2}-|q|^{-2})$, which yields the stated signs. The products
notes/steady_audit.md:86:Here $J$ sums both signs. Define
notes/steady_audit.md:89:U=-\frac{n^2(3n^2+4)}{8(n^2+1)},\qquad
notes/steady_audit.md:103:The $T,T,T'$ terms give $U=-(2b_T+b_{T'})n^3/4$. For the last identity, conditional on $x$ the two carriers $D,D'$ share a single fast phase. For two sinusoids $a_1,b_1$ of that phase, averaging gives $\langle a_1 b_1^3\rangle=(3/2)\langle a_1 b_1\rangle\langle b_1^2\rangle$. The paired terms involving the remaining waves contribute $3M_o F$. The other unpaired quartet is $R,R,R,R'$, giving coefficient $-(3b_R+b_{R'})(4n)^4/8=-2W$. These counting arguments use only leading-vector closure, so no independence assumption on the fast phases is needed.
notes/steady_audit.md:105:For the sharp projection $2\le K<n-4$, write $Q=P_K(\omega^2)=\ell^2+M+\gamma H$. Periodic incompressible advection and integration by parts yield
notes/steady_audit.md:115:Here $Q'=-\sin(2x)-\gamma F$ and $[v\omega^2]_0=-\sin(2x)+s(1+\cos(2x))+U\sin(2x+\theta)$. Their first-harmonic pairing vanishes. In $\Pi_S$, $\langle\ell'F\rangle=1/2$, $\langle\ell'\ell^2 F\rangle=1/8$, and the $\ell'\ell[v h^2]_0$ term gives $3U\cos\theta/4$ after including its sign and multiplicity. This yields
notes/steady_audit.md:135:For $D_B$ use $[\omega d]_0=-\ell^2-J-\bar\lambda\gamma H$. In $D_S$ the potentially phase-dependent term $\langle\ell h^2\Lambda h\rangle$ vanishes because the closed high triple carries offset two. Stationarity gives $I_X=\Pi_X-D_X$ separately. The verifier also evaluates all three forcing derivatives against the prescribed forcing coefficients directly.
notes/steady_audit.md:139:For $n\ge16$, $3n^2/8\le |U|\le n^2/2$ and $|W|>8n^3$. The second estimate uses $45-12/n+1/n^2\ge34$. Also $a<2n+2$ gives $M_D<5n^2$ for $s=0$ and $M_D<7n^2$ for $s=1$. The part of $\Pi_S$ independent of $\psi$ has magnitude below $64n^2$ and $68n^2$ respectively. Write $L_s=64+4s$. Every pair $(\beta,\sigma)$ satisfying
notes/steady_audit.md:142:|\beta+1|\le 3n^2/8,\qquad |\sigma|\le8n^3-L_s n^2
notes/steady_audit.md:152:Thus any fixed finite pair of desired $B,S$ **exports** is realized exactly for every sufficiently large $n$, with $\Pi_C=-3/2$. Finite targets generally require angles varying with $n$. For example, once $\theta$ has fixed $\Pi_B$, an $O(n^{-3})$ error in $\psi$ can change $\Pi_S$ by order one.
notes/steady_audit.md:156:Take a real even radial multiplier $g_j=G(j/K)$ with $g_0=1$ and $|G|\le1$, initially zero on $|k|\ge n-4$. For $B$ the resolved value is the square of the filtered $\omega^2$ averaged in space. Consequently the derivative pairs $G^2\omega^2$ with $4\omega\dot\omega$. The three sharp exports acquire factors $g_1^4,g_2^2,g_1$. The $C,S$ values and damping acquire their corresponding factors, while in $B,D_B$ replace $1/8$ by $g_2^2/8$ and $\Gamma^2$ by $g_1^2\Gamma^2$. This applies even when the low weights differ. The verifier tests $g_1=2/3$, $g_2=1/5$ as well as the sharp weights.
notes/steady_audit.md:158:For a noncompact filter define $\delta=\sup_{z\ge(n-4)/K}|G(z)|$. Truncating only the multiplier tail changes each export and pump by $O(n^5\delta)$, and each damping by $O(n^3\delta)$. Indeed the absolute Fourier sums of $\omega,u,N,f,d$ are $O(n),O(1),O(n^2),O(n^2),O(1)$, and each dropped term has at least one such tail factor. For $B$ place both filters on $\omega^2$ before applying the gap estimate. For a Schwartz multiplier and fixed $0<\varepsilon<1/2$ the errors are superalgebraically small throughout $n^\varepsilon\le K\le n^{1-\varepsilon}$. If $G$ is continuous at zero the three bounded target exports converge uniformly there. The absolute errors of the *separate* large pumping and damping terms can grow when $g_1-1$ is of order $K^{-2}$.
notes/steady_audit.md:160:For the isolated low field the nonlinear term is zero. For the isolated high field the resolved $h$ vanishes, the $B$ export pairs a first harmonic of $[h^2]_0$ with a second harmonic of $[v h^2]_0$, and the $S$ export pairs $-H$ with $[h^3]_0$. All three single-band exports are zero. This proves that the entire **net** transfer in the gap comes from mixed low/high terms. The scale ratio of the two occupied bands grows at least as $n$. Ordered terms before symmetrization may cancel. Gap plateaus here have a concrete nonlocal origin.
notes/steady_audit.md:164:The inverse-gap energy and enstrophy exports for the usual half-quadratic conventions are both $-1/2$. Their total inputs are $1/2+n^{-4}M$ and $1/2+J$. As $n$ increases, $J\to821/2$ for $s=0$ and $829/2$ for $s=1$. The limits of $(D_B/n^2,D_S/n^2)$ are $(-34588,-63)$ and $(-38308,-69)$ respectively. Achieving bounded quartic exports therefore involves large cancellations of forcing and damping.
notes/steady_audit.md:166:A separate cancellation occurs inside the force band. Set $b=|D'|^2=2n^2+2n+1$. The energy work on each signed pair of carriers is
notes/steady_audit.md:169:\mathcal W_D=\frac a4(1-b^{-1})+\frac2{n^2},\qquad
notes/steady_audit.md:173:These are $n/2+O(1)$ and $-n/2+O(1)$, with opposite signs for $n\ge16$. Enstrophy work multiplies these by the corresponding squared wavenumbers. Nonnegative work at every forced mode would require total enstrophy input at least $(n-4)^2$ times the energy input, incompatible with their finite positive limits. The fields have no occupied interval between the carriers and an independent smaller dissipation scale. These examples address constraints from matched statistics and stationary budgets. Turbulent locality, a direct-cascade limit and universality for a specified forcing law remain open.
notes/steady_audit.md:175:[Challenge 4542](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542) exhibits instantaneous disagreement of two functionals. [Titov's steady construction](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/construction.md) balances a shear with neighboring carriers. [The matched version](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/matched.md) provides time-ergodic examples with third-order velocity matching and different higher-order slopes. Here the test is simultaneous phase control of two stationary fourth-Casimir exports with full velocity tensors through degree four and force covariance held fixed. The two-angle argument leaves a third-order force distinction, and the translating example adds no mixing claim.
notes/stationary.md:1:# A stationary inverse-flux interval with independently selectable fourth-Casimir signs
notes/stationary.md:5:Consider the vorticity equation on the square $2\pi$ torus, with area average $\langle\cdot\rangle$, mean-zero velocity $u=\nabla^\perp\Delta^{-1}\omega$, $\nabla^\perp=(-\partial_y,\partial_x)$ and $N=-u\cdot\nabla\omega$. Fix the damping and the admissible forcing support by
notes/stationary.md:8: d=-L\omega,\qquad L=\nu(-\Delta)+(1-\nu)P_1,\qquad \nu=n^{-4},\qquad
notes/stationary.md:9: n-4\le |k|\le 14 n\quad\text{on supp }\widehat f .
notes/stationary.md:12:Here $n\ge16$ is an integer. We work on mean-zero fields. $P_K$ includes the circle $|k|=K$. Denote by $C,B,S$ the three resolved quartics of the [revised problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). The nonlinear export is minus the first variation in direction $N$. Quadratic exports use energy and enstrophy with factor $1/2$.
notes/stationary.md:14:**Theorem.** For each $n$ there is a family of smooth exact, statistically stationary, spatially homogeneous solutions indexed by two phases. A version has ergodic time translations. Every member, at fixed $n$ and version, has the same joint velocity moment tensors through order four at arbitrary space-time arguments and the same force covariance, including at time lags. In particular, energy and enstrophy spectra, all their mean modal nonlinear transfers and work rates, and all three mean quartic functionals and damping terms at *every* cutoff agree. Yet on the whole interval $2\le K<n-4$ the exports can be prescribed simultaneously as
notes/stationary.md:26:In particular take any fixed finite $\beta,\sigma$ as $n\to\infty$. A fixed choice of phases at the corners also realizes all four sign pairs with growing magnitudes. Compact smooth filters with a flat core give the same result on a slightly shorter interval. For a Gaussian multiplier and fixed finite targets, the error tends to zero uniformly for $n^\epsilon\le K\le n^{1-\epsilon}$, $0<\epsilon<1/2$.
notes/stationary.md:28:All of the net sharp-gap transfer comes from interactions involving both the lowest and the forced scales. The families have no occupied intermediate modes and no developed direct enstrophy range. The forcing is manufactured jointly with the solution. The result is an obstruction to inferring a common transfer direction, locality, or a change in low-order statistics from stationary plateaus and spectral support alone. The selected flows do not sample the law of an independently white-driven turbulent attractor.
notes/stationary.md:30:The stationary stress construction is motivated by [Titov, PCR-656, construction §1](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/construction.md). His [matching argument](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/matched.md) varies an amplitude law to separate fourth-order slopes with third-order data fixed. Here two independent five-factor correlations change the exports while fourth-order data agree. [Challenge #4542](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542) gives a single-time Euler test. [Bowman, §§3–6](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) distinguishes the allocation and locality questions in turbulent DNS.
notes/stationary.md:32:## 1. Modes, motion and forcing
notes/stationary.md:34:Choose $s=0$ for the steady version or $s=1$ for the travelling version. Set $c=s(1,\sqrt2)$, $z=(x,y)$ and $e=(1,0)$. The fields below are profiles, evaluated in the solution at $z-ct+X$, where $X$ has uniform Haar law on the torus. Write
notes/stationary.md:44:| $D$ | $(n,n)$ | $2n$ |
notes/stationary.md:45:| $D'$ | $(n+1,n)$ | $a(1-is)$ |
notes/stationary.md:46:| $T$ | $(0,n)$ | $n$ |
notes/stationary.md:47:| $T'$ | $(2,-2n)$ | $n e^{i\theta}$ |
notes/stationary.md:48:| $R$ | $(2n,-n)$ | $4n$ |
notes/stationary.md:54: f=-c\cdot\nabla\omega-N+L\omega . \tag{1}
notes/stationary.md:57:This gives exact smooth solutions, including at modes where $\widehat\omega$ vanishes. The curl can be inverted to give a solenoidal velocity forcing, since all terms have zero spatial average. Translation invariance gives stationarity and homogeneity. For $s=1$, an invariant function of $X$ has Fourier support on $k\cdot c=0$, which here only permits $k=0$. The process as a factor of this rotation is therefore time ergodic. Spatial averages of all translation-invariant diagnostics are constant at every time. There is no sampling error in their exact values. The rotation is not mixing.
notes/stationary.md:61:Each signed high mode is $n b+\delta e$ with integral leading vector $b$ and $|\delta|\le2$. In a product of at most five factors, a nonzero leading sum cannot be cancelled by the offsets (including any low modes), since $n>10$. Write $d_0,t_0,t_1,r_0,r_1$ for the signed counts of the two D carriers combined, $T,T',R,R'$ respectively. For zero leading sum, putting $q=r_0-3r_1$ gives
notes/stationary.md:87:The constant part of $[v h]_0$ vanishes by the odd imaginary multiplier. By incompressibility $N=-\nabla\cdot(u\omega)$. The slow products are independent of $y$, so
notes/stationary.md:90: [N]_0=-F'=l-s l'. \tag{3}
notes/stationary.md:93:Since $Ll=l$, (1) has zero slow part. All other force wavevectors have magnitude at least $n-4$ and at most twice the largest occupied frequency, bounded by $14n$. Thus for any sharp cutoff in the theorem, $P_K\omega=l$, $P_KN=l-sl'$ and $P_K(\omega^2)=Z=l^2+M+H$. This also proves $\Pi_E=\Pi_Z=-1/2$ since both low quadratic gradients reduce to $l$.
notes/stationary.md:97:Define two signed amplitudes
notes/stationary.md:100: U=-\frac{n^3}{4}(2b_T+b_{T'}),\qquad
notes/stationary.md:104:Here $b_T=1/n$, $b_{T'}=-2n/(4+4n^2)$, $b_R=-1/(5n)$ and $b_{R'}=3n/((6n-1)^2+9n^2)$. Short products give
notes/stationary.md:127:For B use $2\omega N=-u\cdot\nabla(\omega^2)$, and for S use $3\omega^2 N=-u\cdot\nabla(\omega^3)$. In S the slow part of $\omega^3$ is $l^3+3l(M+H)+[h^3]_0$. That of $v\omega^3$ is $3l^2 F+3l[vh^2]_0+[vh^3]_0$. In the first term of $-\Pi_S$ the contributions are $3/8$ and $3M/2$. The second term gives $3/8-3U\cos\theta/4+3M_D/4+3M_o/2-W\cos\psi$. Products of the fundamental with a constant or second harmonic integrate to zero. Thus
notes/stationary.md:137:The constants obey $3n^2/8\le -U\le n^2/2$, $-W>8n^3$, and $M_D<7n^2$ for $n\ge16$, by direct substitution. For instance $n b_{R'}<1/10$. The magnitude of the part of $\Pi_S$ excluding $W\cos\psi$ is below $68n^2$. First set $\cos\theta=(\beta+1)/U$. Then set
notes/stationary.md:143:Both are feasible on the claimed rectangle. For fixed bounded targets this entails $\cos\theta=O(n^{-2})$, $\cos\psi=O(n^{-1})$. The fixed phases $0,\pi$ require no such tuning for the sign result.
notes/stationary.md:157:For each row $A$, write $\Pi_A=-A'[N]$, $D_A=A'[d]$ and $I_A=A'[f]$. Translation invariance gives $A'[-c\cdot\nabla\omega]=0$, so (1) inserted into (7) yields $I_A=\Pi_A-D_A$. This holds at every instant. The verification scripts also evaluate $I_A$ directly from all Fourier coefficients of (1).
notes/stationary.md:159:Suppose first that $G$ removes all $|k|\ge n-4$. Set $\lambda_j=\nu|p_j|^2$ for the six high representatives, $J=\sum_j\lambda_j |A_j|^2/2$, $\bar\lambda=(\lambda_D+\lambda_{D'})/2$, $H_2=\gamma^2(1+s^2)/2$ and $Z_0=M+1/2$. Write $P_A$ for the right-hand side of (6) for row $A$. Then
notes/stationary.md:167:Indeed $[\omega L\omega]_0=l^2+J+\bar\lambda H$. In B pair this with $G^2(\omega^2)$, whose first and second harmonics have factors $g_1^2$ and $g_2^2$. The zero harmonic cancels out of the nonlinear transfer because $\langle\omega N\rangle=0$. The first harmonic is orthogonal to the constant and second harmonics of $[v\omega^2]_0$, leaving only $g_2^2$ in the B export. For S, $[h^2 Lh]_0$ has only second harmonics, and $\langle l\omega^2 L\omega\rangle=3/8+M/2+J$. This gives the stated damping without identifying it with that of C. In particular the term $-4Z_0(J+1/2)$ in $D_B$ is essential to the balance even at very small $K$.
notes/stationary.md:169:For the sharp interval the terms are independent of $K$. With $n\to\infty$, $M/n^2\to21+2s^2$, $J\to821/2+4s^2$. Thus $D_S/n^2\to-63-6s^2$ and $D_B/n^2\to-34588$ for $s=0$ or $-38308$ for $s=1$. A bounded B or S flux can be the small signed difference of much larger pump and loss. The quadratic input rates in the full system are $\varepsilon=1/2+\nu M$, $\eta=1/2+J$ by the energy and enstrophy balances.
notes/stationary.md:173:Equal force covariances permit different higher-order forcing statistics. For example, the following coefficients of the force profile follow by substituting the mode list into (1). The representative $p_j$ is abbreviated to its label in Fourier subscripts.
notes/stationary.md:177: \widehat f_{T-e}&=(n^2-1)/4,&
notes/stationary.md:178: \widehat f_{T'}&=(\lambda_{T'}-i c\cdot p_{T'})n e^{i\theta}/2,\\
notes/stationary.md:179: \widehat f_{R-e}&=-n^2+1/5,&
notes/stationary.md:185:In the two off-support differences $T-e,R-e$ the only contributing pairs are the indicated high mode and $-e$. At $R+R'$ use the two orderings of the indicated pair. At $T',R$ the nonlinear convolution vanishes. These checks can also be made by the finite pair enumeration in the code. Products $\widehat f_{T-e}^2\widehat f_{T'}$ and $\widehat f_{R-e}\widehat f_R\widehat f_{R+R'}$ are translation invariant and distinguish the phases. Moreover if every mode did nonnegative mean work, the force band would imply $\eta\ge(n-4)^2\varepsilon$, incompatible with the limits above. The input includes signed cancellation within the band. The comparison therefore leaves open a fixed full drive law, in particular independent additive Gaussian forcing.
notes/stationary.md:189:For a compact smooth radial symbol $g(|k|/K)$ equal to one for arguments through 1 and zero from 2 on, the table reproduces the sharp results exactly on $2\le K\le (n-4)/2$. More generally suppose $|g|\le1$, and define $\delta=\sup_{r\ge(n-4)/K}|g(r)|$. Replacing the symbol by zero on the high modes changes each flux or pump by $O(n^5\delta)$ uniformly in phase. Indeed the Fourier $\ell^1$ norms of $\omega,u,\nabla\omega$ are $O(n),O(1),O(n^2)$, so those of $N,f$ are $O(n^2)$. Expand (7) by multilinearity, changing one filter at a time. Every discarded term contains at least one high multiplier, even when the filter acts on a product. Damping obeys the bound $O(n^3\delta)$ since $\|\widehat {L\omega}\|_1=O(1)$. For the Gaussian $g(r)=\exp(-r^2/2)$, $\delta$ decays faster than any power of $n$ on the stated windows. There $g_1,g_2=1+O(K^{-2})$, giving uniform convergence of the bounded target exports. The individual B and S pump and damping terms can have larger absolute errors, consistent with their $n^2$ scale.
notes/stationary.md:191:For an explicit band test let $\mathcal P(w)$ denote any of the sharp exports calculated with $u$ and $N$ rebuilt from the input $w$. In the gap $\mathcal P(l)=0$ since a shear does not advect itself. For $h$ alone, C vanishes by $P_Kh=0$. In B the first harmonic derivative $H'$ pairs with the second harmonic $[vh^2]_0$. In S the only surviving candidate is the product of $[N(h)]_0=l-sl'$ and $[h^3]_0$, again orthogonal. Quadratic exports also vanish for $h$. Thus the entire net contribution is the mixed term
notes/stationary.md:197:More explicitly for a real amplitude $a_0$, (5) gives the following degree-five polynomials, counting the low inputs even inside $N$:
notes/stationary.md:208:For any fixed separation factor $b>1$, the annulus $[K/b,bK]$ contains no input on $n^\epsilon\le K\le n^{1-\epsilon}$ for sufficiently large $n$. The mixed low–high part therefore accounts for every nonzero net transfer across that interval. Smooth compact filters give the same split, and the Gaussian tail estimate bounds any high leakage. In the direct direction $K\ge14n$ already includes all modes in $\omega,N,\omega^2$, so all three sharp exports are zero. This last fact follows by the exact full Casimir identity, with no inference about turbulent direct cascades.
log.md:22:- https://github.com/OpenRSI-Foundation/physics-commons/issues/4542 — [Challenge] PC-1641: Two low-pass definitions give opposite fourth-Casimir transfer signs on the same Euler field
log.md:33:- Downloaded and read originals with `pdftotext -layout`. [Alexakis and Biferale, p. 118](https://arxiv.org/pdf/1808.06186) (SHA-256 e83a9f64df1619159f6f6fe78aee1af901662cd8410c9ced351ac3b394136b28) poses the non-quadratic transfer question. [Bowman, §§2–6](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) (ff64b64edba8144f26ff1d22a70a7957e9b5450718e9d67ed85a74380b4fc9ab) reports cumulative downscale shell transfer. The text has an inconsistency in the second forcing band, 19.5–20.5 vs captions of Figs. 9–10, 19.5–21.5. No raw DNS identified in the text, [author's directory](https://www.math.ualberta.ca/~bowman/publications/), [Crossref relation](https://api.crossref.org/works/10.1017/jfm.2013.308) or [OpenAlex record](https://api.openalex.org/works/https://doi.org/10.1017/jfm.2013.308). [Cifani et al., pp. 7–8](https://arxiv.org/pdf/2204.11794) (a17d3ff303d0ab580cf9fb9c26effeaff04476736b0f6fd1eaa69965dedf6b19) studies a sphere and explicitly leaves the higher-statistics question open.
log.md:44:The independent [figure audit](../notes/bowman_figure.md) and [timestamped commands](../notes/bowman_figure_log.md) give reference measurements of the printed curves in Figs. 4/5/9/10. On [10,65] and [51,200] respectively the nonlinear enstrophy variations (range divided by log-window mean) are 0.243% and 0.029%, while S variations are 8.47% and 2.72%. The geometric cross-check covers 1,433 columns with discrepancy below 1.64 pixels at 576 dpi. These are reading errors on the published PDF. The forcing seed, time records, pump and damping separately, statistical uncertainty and a direct numerical replay of the original runs are unavailable from these sources. Two byte-identical repeats are documented. The independent checks leave the published positive sign intact on these windows.
log.md:46:## 2026-12-29T16:42–16:56Z · Designed stationary solutions
log.md:49:- 16:45:16 ran `env PYTHONDONTWRITEBYTECODE=1 python3 src/steady.py > .private/work/steady-first.json`. Exact Fraction convolutions at n = 16,32,64,257, independent signs ±1, viscosity n^−4, lower and upper gap tests K=2,n//2, full K=16n. Added direct checks of the force coefficients, resolved values and damping after the independent audit. 16:50:37 `python3 -B src/steady.py > results/steady.json` and 16:51:42 `cmp .private/work/steady-first.json results/steady.json` match. All 16 closures exact. At n=16, (cos θ, cos ψ)=(+1,−1) gives B −97.124514, S +19370.654127, reversing both signs gives B +95.124514, S −50242.906194. C stays at −1.5, E and Z at −0.5. High-only and low-only net exports vanish. No random seed or Galerkin closure used. The two sign controls persist with continuous phases and suitable irrationally translating profiles. [Derivation, scope, and pump/damping table](../notes/stationary.md).
log.md:55:- The [independent review](../notes/steady_audit.md) and [audit log](../notes/steady_audit_log.md) include a separate exact Laurent-polynomial verifier, all values of both angles simultaneously with coefficients in Q(i,√2), n = 16,17,257,65537 static and travelling. Found and checked third-order distinctions of the force law and opposite modal carrier works. `python3 -B src/phase_check.py > results/phase_check.json`, repeated, identical. The initial naive travelling prescription would pump the low mode, fixed using the phase correction in the theorem.
log.md:56:- 16:58:07 and 17:02:55 hosts had 1-minute load 34.97 and 35.14 on 40 CPUs. Ran `nice -n 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.private/tmp" XDG_CACHE_HOME="$PWD/.cache" ~/.conda/envs/swift/bin/python src/grid_check.py > results/grid_check.json`, first to .private/work/first_grid.json, then with stronger assertions to the tracked result. `cmp` equal. No randomness. [Grid tests](../notes/grid.md) give challenge error 3.47e−18, sharp, two-gain and Gaussian checks better than 1.6e−9 on resolved grids. Negative control 318×160 gives S +34772.46 in place of −3 with a 3.1e−10 budget residual. Projection of the exact N onto |k|≤7n gives a different error of order 10^7.
log.md:57:- 17:03:41 exploratory inline Fraction calculation at n=200. Tried a separate fifth-order high-only resonance to cancel the global Galerkin defect. For amplitudes n at P,Q the compensator amplitude 6309118909217191/1429854375000 is large (4412.42). Still the global derivative vanishes exactly with true S approximately −2.97e7 and projected S +1.36e10. Next test scales P,Q to reduce the large coefficient. The original command and outputs are preserved in the local tool records.
log.md:59:## 2026-12-29T17:06–17:24Z · Global-drift control, outside audit and draft
log.md:61:- `python3 -B src/truncation.py > results/truncation.json` (17:06:38 first private run, 17:07:43 new polynomial assertion, 17:10:19 cmp equal). Verified n=200,400,2200,200000 with rational convolutions and retained the earlier gain=1 case. At n=200 a nonzero fourth-order projection error changes S from −8100905.866 to +13623889094.134 at output radius 1400. The global drift is exactly zero. [Proof and bounds](../notes/truncation.md) · [Independent reductions to five and six mode pairs](../notes/truncation_audit.md) · [Independent commands and checks](../notes/steady_audit_log.md). Both systems use their corresponding forces. No conclusion about the error in any published simulation is drawn.
log.md:70:Saved console transcripts as .private/work/replay_{words,sum,positive}.txt. A first regular expression for comparing the logs failed because of a nested newline escape. Retrying with literal quoting found all 6, 11 and 9 lines identical after normalizing timestamps. In total 46 sharp checks including 32 corners pass the 1e−30 threshold at 52-digit precision. The independent code sums 1,420 ordered quintets. For the moving case β=2, σ=3, Gaussian K=√n gives S −9.990965516638898, +2.829004959942837, +2.976653593709704 at n=16,32,64. The finite sign change motivates a separate sign certificate. The local English issue draft follows the cached night-issues.yml. Contributor information, materials URL and consent remain for human review.
log.md:72:A separate single-thread white-noise simulation started as an independent finite-resolution diagnostic, described in the DNS run log when complete. The n and K in the explicit profiles above are unrelated to that simulation. The initial trajectory is excluded from the original-source baseline.
log.md:76:- `nice -n 15 python3 -B src/gaussian.py > results/gaussian.json`. First output .private/work/gaussian-first.json (17:26:22), then added explicit sign assertions and a shell decomposition and repeated (17:27:26). All earlier intervals agree. Integer range 16–95, both motion options, target (B,S)=(2,3), Gaussian K=√n. Exact shell amplitudes from Laurent algebra, Taylor degrees 40/41, 160-bit outward dyadic rounding after each squaring. Both profiles have negative S precisely on 16–23, positive on 24–95. For all n≥96 the analytic high-tail bound is below 0.05 (upper estimate at 96 ≈0.01821). For moving n=16, squared radius 256 contributes −17.27659522, overwhelming the +2.90769970 fundamental. The [certificate](../notes/gaussian.md) credits the separate review that found the finite sign change.
log.md:77:- Separate line started around 17:09 UTC, after the stationary counterexample. For homogeneous additive white forcing, pair S with a positive convolution G and B with its spectral square root. The dissipation of quadratic products admits a positive semidefinite form. Initial Cauchy bound using the measure ν|∇ω|² leaves a mixed-gradient term. Applying the form to X²+Y² and (X−Y)² should include that term exactly. Will verify independently by Itô expansions and compare with the finite Galerkin trajectory, keeping its fourth-moment global defect explicit.
log.md:78:- Fixed preliminary statistical choices before computing the quartic statistics. The generator uses a single thread, zero initial condition, seed 164101, M=40, α=0.04, ν=0.003, dt=0.01, q=2, ring 4.5–5.5, snapshots each 0.5 to 600. Use time ≥100 (four drag times), compare the two 250-unit halves and 10 blocks of length 50, monitor sensitivity to blocks of 25 and 100. Include sharp K=2,3,4,6,8,10,12,16,20,24,32,40 and Gaussian filters, output projection errors and full unfiltered drift. These are diagnostic ranges on a small disk. No presumption of a developed inertial range.
log.md:82:- Recorded [generator history, clocks, failed attempts and controls](../notes/dns_states_log.md), [equations and single-thread commands](../notes/dns_states.md), and [independent frame and forcing audit](../notes/dns_states_audit.md). The 60,000-step run ended at 17:34:14. All three of the integrated kick terms, RK damping and final values are in the run summaries. Its E and Z signed residuals were about 5.24e−7 and 9.82e−5 over 600 time units. SHA-256 b27d0c1231be67e43d1b8f3e890668d16bcf5fd7805a744d1fe67768ac9486e7 for src/dns_states.py. The initial pilot, replay, raw frames, restart files and earlier code versions are retained locally. These are new simulations of a specified finite system.
log.md:86:prlimit --as=536870912 nice -n 12 env BLIS_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.private/tmp" XDG_CACHE_HOME="$PWD/.cache" ~/.conda/envs/swift/bin/python -B src/dns_states.py --name fine60 --duration 600 --interval 0.5 --M 60 --alpha 0.04 --nu 0.003 --dt 0.01 --q 2 --seed 164101 --kmin 4.5 --kmax 5.5
log.md:89:- The first diagnostic reader expected a v1 NPY header. Reading the actual archive showed v2 and the reader was corrected. The 21-frame pilot on a 216² diagnostic grid gave maximum absolute full and solver-projected quartic drifts of about 5.68e−14 and 0.681. At 17:42:25 ran the same calculation on all 1,201 base frames using the numerics environment and 768 MiB address limit, with arguments **src/budgets.py .private/dns/base.npz .private/dns/base_diag.npz**. Retrieved at 17:46:29. The two maximum absolute drifts were 1.115e−13 and 2.96506. Initial code and output SHA-256 9a9c916b7ef65b6aa40a959113af64efd32922e97ff727c17897f593708fc0ae and 9b6c6ced63e461be02f6f1b765ad4964271bf811a012ed9f753e51fd422cde06. Statistical analysis and independent checks follow separately.
log.md:94:The [main derivation](../notes/white.md) gives the three Itô inputs for the same noise, the separate signed losses, the sharp C bounds and a Gram inequality for B and S with matched multipliers. Uniform linear drag and spatially homogeneous additive noise are additional hypotheses. The first mixed-gradient attempt recorded at 17:30 is replaced by an exact form on quadratic products translated together. The [independent derivation and counterexample](../notes/white_audit.md) and its [log](../notes/steady_audit_log.md) reconstruct the coefficients, use the actual Galerkin noise spectrum, strengthen the bound by duality with the signed square of the increment, and give the neighboring-width alternative. At 17:46–17:47 reread both derivations, checked the factor $2A$ in the increment budget, the factor $3$ in the B term, the Gaussian $T$ estimate and the version with $B_{H_{\sqrt 2 K}}$. The conditional consequence and its limits are in README and the V6 draft. A single sharp kernel fails the instantaneous inequality. The profile at carrier 100 has $L_B=-45351/1024$ with $\alpha=0$ and $\nu=1$.
log.md:105:- At 2026-12-30T03:24Z the M=60 archive was read by the same padded diagnostic. It used grid 320 and returned max full nonlinear fourth-moment drift 7.73e-14 and max solver-projected drift 0.3412. The archive then passed the 25, 50, 100 and 250 time-unit block summary. Its mean over t=100–600 is M=6.23673, Z4=122.9673, flatness=3.16138 and A=74.8407. The detailed block output is in results/blocks_fine60.json and its CSV companion.
log.md:108:- The half-step diagnostic finished at 2026-12-30T03:26Z. It used seed 164102, dt=0.005, 2,401 snapshots and grid 216. The maximum full nonlinear fourth-moment drift was 1.71e−13 and the solver-projected drift was 3.611. Its t=100–600 block summary is results/blocks_halfdt.json. The independent seed means this is a time-step plus sample-path sensitivity check, rather than a same-noise temporal Richardson estimate. Its mean M=6.11362, Z4=119.1367, flatness=3.18749 and A=73.3635.
log.md:109:- The M=60 block summary and the half-step summary both passed the 25, 50, 100 and 250 time-unit consistency checks. Their C, B and S trends remain visibly filter dependent. All reported Gram gaps are nonnegative at machine tolerance. Full nonlinear drift remains near roundoff, while the solver-projected fourth-order drift remains a finite-cutoff correction and is carried into each block closure.
log.md:111:- At 2026-12-30T03:28Z the existing locality code and note were re-read. It classifies original input modes in the triad and quintet sums, recomputes N after each retained-band mask and stores both full and P_M N directions. A full 500-unit run at every saved frame would be costly, so the authorized continuation will use every second 0.5-unit frame, giving 1.0-unit sampling and 501 frames. The one-frame and sparse direct-sum controls already agree to 2.22e−14 and 5.55e−16 respectively.
log.md:118:- The current scripts pass git diff --check, Python bytecode compilation, src/budget_check.py and src/compare_runs.py. The budget checker confirms sparse Fourier derivative errors below 3.3e−15, exact stationary OU quadrature balance to about 6.4e−14, and the signed-kernel counterexample values including −45351/1024 at carrier 100.
log.md:122:- Re-ran the local deterministic checks after the Terra continuation. src/dns_states.py --check reported direct-convolution error 2.00e−16, double-grid error 6.21e−17, energy-rate error 3.04e−18, enstrophy-rate error 4.16e−17, and the single-shell OU controls at 3.47e−18 or below. The coordinator replayed phase_words.py and both direct_sum.py modes. The independent 52-digit sum again reported 1,420 ordered closed quintets, all 40 sharp cases including 32 corners, and the selected moving Gaussian values −9.9909655 at n=16, +2.8290050 at n=32 and +2.9766536 at n=64.
log.md:132:- At 2026-12-30T04:15Z an exploratory linear-stability matrix was assembled for the jointly forced exact family. The first Arnoldi run at n=16 and projection radius 112 was interrupted after several minutes because the sparse eigenvalue solve gave no output under the shared-load limit. This is a failed computational attempt, not evidence about stability. The matrix builder remains available in src/stability.py for reduced-radius checks.
log.md:136:- The full n=16, Lambda=112 Arnoldi attempt was stopped after several minutes without output. The failure is retained. A reduced Arnoldi calculation finished for Lambda=32 and 48. The leading real parts were 11.7011 and 19.5799 for the stationary profile, and 7.34112 and 13.6884 for the travelling profile. These are compressed-operator eigenvalues only.
log.md:137:- A Hermitian-part calculation on the full Lambda=112 matrix finished quickly. The matrix dimension is 39,380 with 486,472 nonzeros. The numerical abscissa is 2283.237723467673 for both stationary and travelling cases, with residuals 2.12e−12 and 2.65e−12. The travelling c dot grad term is skew-Hermitian, so it leaves the numerical abscissa unchanged. This proves the fixed-force linearized flow is not L2 contractive and demonstrates transient perturbation growth. It does not prove a positive eigenvalue of the full matrix.
log.md:140:- At 2026-12-30T04:23Z the n=32, Lambda=224 Hermitian-part audit completed. The matrix has dimension 157,584 and 1,947,716 nonzeros. Numerical abscissae are 9175.446885130588 for the stationary profile and 9175.446885130630 for travelling, with residuals 1.14e−11 and 6.58e−6. The ratio to n=16 is 4.019, an O(n^2)-consistent growth over these two manufactured profiles. This is a transient L2-growth scale, not a spectral-instability theorem.
```

### UTC 2026-12-30T05:30:17.635477+00:00

Command: `cat results/stability_force_check_pre_fix.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "moving": false,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 16.0,
      "max_force_radius": 142.21462653327893,
      "low_examples": []
    },
    {
      "n": 16,
      "moving": true,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 16.0,
      "max_force_radius": 142.21462653327893,
      "low_examples": []
    },
    {
      "n": 32,
      "moving": false,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 32.0,
      "max_force_radius": 285.3226244096321,
      "low_examples": []
    },
    {
      "n": 32,
      "moving": true,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 32.0,
      "max_force_radius": 285.3226244096321,
      "low_examples": []
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.636956+00:00

Command: `cat results/stability_force_check.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "moving": false,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 16.0,
      "max_force_radius": 142.21462653327893,
      "low_examples": []
    },
    {
      "n": 16,
      "moving": true,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 16.0,
      "max_force_radius": 142.21462653327893,
      "low_examples": []
    },
    {
      "n": 32,
      "moving": false,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 32.0,
      "max_force_radius": 285.3226244096321,
      "low_examples": []
    },
    {
      "n": 32,
      "moving": true,
      "force_modes": 90,
      "nonlinear_modes": 84,
      "max_low_abs": 0.0,
      "low_modes_above_tolerance": 0,
      "min_force_radius": 32.0,
      "max_force_radius": 285.3226244096321,
      "low_examples": []
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.638167+00:00

Command: `cat results/stability_abscissa_n16_legacy_real_moving.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 112,
      "moving": false,
      "dimension": 39380,
      "nnz": 486472,
      "numerical_abscissa": 2283.237723467673,
      "leading": [
        2283.237723467673,
        2283.2377234676683,
        1709.2527566835527,
        1709.252756683546
      ],
      "leading_residual": 2.1198585602354608e-12
    },
    {
      "n": 16,
      "Lambda": 112,
      "moving": true,
      "dimension": 39380,
      "nnz": 486472,
      "numerical_abscissa": 2283.237723467673,
      "leading": [
        2283.237723467673,
        2283.2377234676696,
        1709.2527566835497,
        1709.252756683541
      ],
      "leading_residual": 2.653660325955014e-12
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.639824+00:00

Command: `cat results/stability_abscissa_n16.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 112,
      "moving": false,
      "dimension": 39380,
      "nnz": 486472,
      "numerical_abscissa": 2283.237723467673,
      "leading": [
        2283.237723467673,
        2283.2377234676683,
        1709.2527566835527,
        1709.252756683546
      ],
      "leading_residual": 2.1198585602354608e-12
    },
    {
      "n": 16,
      "Lambda": 112,
      "moving": true,
      "dimension": 39380,
      "nnz": 486472,
      "numerical_abscissa": 2291.882022588652,
      "leading": [
        2291.882022588652,
        2291.8820225886484,
        1709.262792729526,
        1709.262792729517
      ],
      "leading_residual": 1.639989645430692e-12
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.641260+00:00

Command: `cat results/stability_abscissa_n32_legacy_real_moving.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 32,
      "Lambda": 224,
      "moving": false,
      "dimension": 157584,
      "nnz": 1947716,
      "numerical_abscissa": 9175.446885130588,
      "leading": [
        9175.446885130588,
        9175.446885130581
      ],
      "leading_residual": 1.1376340903837867e-11
    },
    {
      "n": 32,
      "Lambda": 224,
      "moving": true,
      "dimension": 157584,
      "nnz": 1947716,
      "numerical_abscissa": 9175.44688513063,
      "leading": [
        9175.44688513063,
        9175.446885130585
      ],
      "leading_residual": 6.576953055509613e-06
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.642764+00:00

Command: `cat results/stability_abscissa_n32.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 32,
      "Lambda": 224,
      "moving": false,
      "dimension": 157584,
      "nnz": 1947716,
      "numerical_abscissa": 9175.446885130588,
      "leading": [
        9175.446885130588,
        9175.446885130581
      ],
      "leading_residual": 1.1376340903837867e-11
    },
    {
      "n": 32,
      "Lambda": 224,
      "moving": true,
      "dimension": 157584,
      "nnz": 1947716,
      "numerical_abscissa": 9206.93100321417,
      "leading": [
        9206.93100321417,
        9206.931003214153
      ],
      "leading_residual": 4.383851488567216e-12
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.644133+00:00

Command: `cat results/stability_n16_L32_legacy_real_moving.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 32,
      "moving": false,
      "dimension": 3208,
      "nnz": 25560,
      "max_real": 11.701127732670505,
      "leading": [
        {
          "real": 11.701127732670505,
          "imag": -6.471062724234574
        },
        {
          "real": 11.701127732670477,
          "imag": 6.471062724234559
        },
        {
          "real": 11.535391427702148,
          "imag": -7.687857675942346
        },
        {
          "real": 11.53539142735361,
          "imag": 7.687857675067965
        },
        {
          "real": 11.53539142735318,
          "imag": -7.687857675067649
        },
        {
          "real": 11.53539142734684,
          "imag": 7.687857675050264
        }
      ],
      "positive_count": 6,
      "translation_residual_x": 12.777552208654425,
      "translation_residual_y": 20.63205114512477
    },
    {
      "n": 16,
      "Lambda": 32,
      "moving": true,
      "dimension": 3208,
      "nnz": 25560,
      "max_real": 7.341115679167669,
      "leading": [
        {
          "real": 7.341115679167669,
          "imag": -4.440892098500626e-15
        },
        {
          "real": 6.973343008565879,
          "imag": -1.4662754897663095
        },
        {
          "real": 6.973343008565199,
          "imag": 1.4662754897661276
        },
        {
          "real": 6.375008118840057,
          "imag": -3.1086442769266225
        },
        {
          "real": 6.375008118839947,
          "imag": 3.1086442769266114
        },
        {
          "real": 6.063665707738202,
          "imag": 28.98664783968448
        }
      ],
      "positive_count": 6,
      "translation_residual_x": 41.20764168448915,
      "translation_residual_y": 42.98775565702354
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.645308+00:00

Command: `cat results/stability_n16_L32.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 32,
      "moving": false,
      "dimension": 3208,
      "nnz": 25560,
      "max_real": 11.701127732670505,
      "leading": [
        {
          "real": 11.701127732670505,
          "imag": -6.471062724234574
        },
        {
          "real": 11.701127732670477,
          "imag": 6.471062724234559
        },
        {
          "real": 11.535391427702148,
          "imag": -7.687857675942346
        },
        {
          "real": 11.53539142735361,
          "imag": 7.687857675067965
        },
        {
          "real": 11.53539142735318,
          "imag": -7.687857675067649
        },
        {
          "real": 11.53539142734684,
          "imag": 7.687857675050264
        }
      ],
      "positive_count": 6,
      "translation_residual_x": 12.777552208654425,
      "translation_residual_y": 20.63205114512477
    },
    {
      "n": 16,
      "Lambda": 32,
      "moving": true,
      "dimension": 3208,
      "nnz": 25560,
      "max_real": 6.62504739868728,
      "leading": [
        {
          "real": 6.62504739868728,
          "imag": -1.0595431416970689
        },
        {
          "real": 6.625047398687241,
          "imag": 1.0595431416970307
        },
        {
          "real": 6.264717954353895,
          "imag": -1.4720832849249175
        },
        {
          "real": 6.264717954348591,
          "imag": 1.4720832849449486
        },
        {
          "real": 6.2328710495602255,
          "imag": -33.767571677177266
        },
        {
          "real": 6.23287104954528,
          "imag": 33.7675716771745
        }
      ],
      "positive_count": 6,
      "translation_residual_x": 45.98262717802539,
      "translation_residual_y": 46.76714435208015
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.646618+00:00

Command: `cat results/stability_n16_L48_legacy_real_moving.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 48,
      "moving": false,
      "dimension": 7212,
      "nnz": 69068,
      "max_real": 19.579851325884782,
      "leading": [
        {
          "real": 19.579851325884782,
          "imag": 1.7763568394002505e-14
        },
        {
          "real": 19.24860157272876,
          "imag": 7.541792990641293e-11
        },
        {
          "real": 19.248601572669074,
          "imag": 1.199499440422465e-15
        },
        {
          "real": 18.58872980022987,
          "imag": -2.0772661559103194e-14
        }
      ],
      "positive_count": 4,
      "translation_residual_x": 30.27063043119263,
      "translation_residual_y": 37.757691208921436
    },
    {
      "n": 16,
      "Lambda": 48,
      "moving": true,
      "dimension": 7212,
      "nnz": 69068,
      "max_real": 13.688364223211773,
      "leading": [
        {
          "real": 13.688364223211773,
          "imag": -19.387386423017976
        },
        {
          "real": 13.49571016173662,
          "imag": 14.975864928396028
        },
        {
          "real": 13.495710161641263,
          "imag": -14.975864928329791
        },
        {
          "real": 13.457454822610995,
          "imag": -45.968604770892235
        }
      ],
      "positive_count": 4,
      "translation_residual_x": 34.34534017732298,
      "translation_residual_y": 46.686187689003546
    }
  ]
}
```

### UTC 2026-12-30T05:30:17.647768+00:00

Command: `cat results/stability_n16_L48.json`

Exit status: 0

```text
{
  "cases": [
    {
      "n": 16,
      "Lambda": 48,
      "moving": false,
      "dimension": 7212,
      "nnz": 69068,
      "max_real": 19.579851325884782,
      "leading": [
        {
          "real": 19.579851325884782,
          "imag": 1.7763568394002505e-14
        },
        {
          "real": 19.24860157272876,
          "imag": 7.541792990641293e-11
        },
        {
          "real": 19.248601572669074,
          "imag": 1.199499440422465e-15
        },
        {
          "real": 18.58872980022987,
          "imag": -2.0772661559103194e-14
        }
      ],
      "positive_count": 4,
      "translation_residual_x": 30.27063043119263,
      "translation_residual_y": 37.757691208921436
    },
    {
      "n": 16,
      "Lambda": 48,
      "moving": true,
      "dimension": 7212,
      "nnz": 69068,
      "max_real": 14.450249916327564,
      "leading": [
        {
          "real": 14.450249916327564,
          "imag": 18.19855224887126
        },
        {
          "real": 13.662196139736047,
          "imag": 52.8531783271189
        },
        {
          "real": 13.66219613973427,
          "imag": -52.85317832711136
        },
        {
          "real": 13.407243022275262,
          "imag": 50.13065669928066
        }
      ],
      "positive_count": 4,
      "translation_residual_x": 36.33169164486974,
      "translation_residual_y": 51.38002748844623
    }
  ]
}
```

### UTC 2026-12-30T05:30:43.741388+00:00

Command: `sed -n 1,115p notes/steady_audit.md`

Exit status: 0

```text
# Independent audit of the two-phase construction

The calculations below use the revised budgets on the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). They concern a particular family of forced, smooth periodic solutions. All spatial means are normalized on the square torus. The phase test is exact for each integer $n\ge16$. The [independent verifier](../src/phase_check.py) recomputes the Fourier identities in [eight cases](../results/phase_check.json).

## 1. Testing stationarity, including a moving profile

Write $e=(1,0)$ and $\omega=\ell+h$, with $\ell=-\cos x$. The table gives the positive-frequency terms of $h$ in the convention $\exp(i k\cdot x)$, with conjugate terms understood. Take $s=0$ for the static solution and $s=1$ for the travelling wave. Set $c=s(1,\sqrt 2)$ and $a=2n+1+1/(2n+1)$.

| Letter | Wavevector | Fourier coefficient |
| --- | --- | --- |
| $D$ | $(n,n)$ | $n$ |
| $D'$ | $(n+1,n)$ | $(1-is)a/2$ |
| $T$ | $(0,n)$ | $n/2$ |
| $T'$ | $(2,-2n)$ | $(n/2)e^{i\theta}$ |
| $R$ | $(2n,-n)$ | $2n$ |
| $R'$ | $(1-6n,3n)$ | $2n e^{i\psi}$ |

Let $u=\nabla^\perp\Delta^{-1}\omega$ have zero mean. Write $v=u_x$ for its first component, with Fourier multiplier $i b_k$ for $b_k=k_y/|k|^2$. The damping rate is $\lambda_k=n^{-4}|k|^2+(1-n^{-4})\mathbf1_{|k|=1}$, so $d_k=-\lambda_k\omega_k$. Define a fixed forcing profile by $f=-c\cdot\nabla\omega-N-d$, with $N=-u\cdot\nabla\omega$. Translate all profiles by the same argument $x-ct+X$, where $X$ is uniform on the torus. The force is prescribed once the profile and translation have been chosen.

Each frequency can be decomposed as $n$ times an integer leading vector plus an offset $j e$ with $|j|\le2$. In products of at most four factors let $[\cdot]_0$ retain zero leading vectors. A nonzero leading vector has length at least $n-8$ after the offsets, hence cannot be paired with a frequency of magnitude at most two. For two factors the stronger bound is $n-4$.

With $F=\sin x-s\cos x$ and $H=\cos x+s\sin x$ one has

$$
[v h]_0=F,\qquad [N]_0=-\partial_x F=-H=\ell-s\ell'.
$$

Indeed the difference interaction of $D,D'$ gives the prefactor $2na(b_D-b_{D'})/2=1$ of $F$. The self-pairs give zero mean for $v h$. The low part of $-c\cdot\nabla\omega-d$ is also $\ell-s\ell'$. Thus the force has no low component, including every unoccupied low mode. Its entire support lies in $n-4\le |k|\le 14n$, using $2\max|k|<14n$ for the quadratic term. The phase shift of $D'$ is essential to the moving construction. Simply translating the static zero-mean velocity produces a spurious force at $e$ when $c_x\ne0$.

For $s=1$ the flow $X\mapsto X-ct$ is ergodic for Haar measure. Every nonconstant Fourier character has nonzero frequency $k_x+\sqrt2 k_y$. The field and force process inherits this property. For a finite Fourier observable $A(X)$ the absolute error of a time average over length $L$ is bounded by

$$
\frac{2}{L}\sum_{k\ne0}\frac{|\widehat A_k|}{|k_x+\sqrt2 k_y|}.
$$

The spatially averaged budgets are independent of time for both profiles, so their time-window error is exactly zero. The moving example has discrete temporal spectrum and oscillatory correlations. The static homogeneous ensemble need not be time ergodic.

## 2. Excluding hidden phase dependence below degree five

In a word in the signed high letters let $d,t,u,r,v_*$ be the signed counts of the leading vectors of $D$ (including $D'$), $T,T',R,R'$ respectively. Put $q=r-3v_*$. Closing the leading vectors gives

$$
d=-2q,\qquad t-2u=3q.
$$

If $q\ne0$, the number of high letters is at least $2|q|+\lceil 3|q|/2\rceil+\lceil |q|/3\rceil\ge5$. If $q=0$, a nonzero $u$ requires at least three letters and carries offset $\pm2e$ at degree three. A single remaining low letter cannot close that offset, and a $D,D'$ difference requires two additional letters. A nonzero $v_*$ costs four letters and leaves offset $\pm e$. Hence every closed word of length at most four has zero powers of both phase variables.

Uniform translation enforces precisely this closure for products at arbitrary points and times. A derivative, a velocity component, a Fourier projection or a fixed time shift only multiplies each Fourier coefficient by a phase-independent factor. The full velocity moment tensors of degrees one through four coincide across all $(\theta,\psi)$ at fixed $n,s$. The same argument covers the force covariance since the prescribed force is a sum of linear and quadratic operations. The work and quadratic transfer spectra also agree mode by mode.

### A force-law distinction at order three

Two translation-invariant Fourier bispectra reveal the angles. In the unshifted profile the required nonzero coefficients are

$$
\begin{aligned}
\widehat f_{T-e}&=(n^2-1)/4, &
\widehat f_{T'}&=(\lambda_{T'}-ic\cdot T')\frac n2e^{i\theta},\\
\widehat f_{R-e}&=-n^2+1/5, &
\widehat f_R&=(\lambda_R-ic\cdot R)2n,\\
\widehat f_{R+R'}&=4n^3\big[(5n^2)^{-1}-|R'|^{-2}\big]e^{i\psi}.
\end{aligned}
$$

For example $T-e$ receives the pair $(-e,T)$, while the competing $(-T,-T')$ gives $T-2e$. The sideband $R-e$ receives $(-e,R)$ and $R+R'$ receives $(R,R')$, while $(-R,-R)$ misses by $e$. The modes $T'$ and $R$ have no quadratic source. For distinct inputs the symmetrized multiplier of $N$ is $(p_y q_x-p_x q_y)(|p|^{-2}-|q|^{-2})$, which yields the stated signs. The products

$$
\widehat f_{T-e}^{\,2}\widehat f_{T'},\qquad
\widehat f_{R-e}\widehat f_R\widehat f_{R+R'}
$$

have zero total wavevector and are nonzero known factors times $e^{i\theta},e^{i\psi}$ respectively. Thus equality of force covariances coexists with distinct third-order force statistics.

## 3. Independent derivation of the three balances

Use the abbreviations

$$
\begin{aligned}
\gamma&=2na, & M_D&=(4n^2+(1+s^2)a^2)/2, & M_o&=17n^2, & M&=M_D+M_o,\\
J&=\sum_{k\in\operatorname{supp} h}\lambda_k |\widehat h_k|^2, &
\bar\lambda&=(\lambda_D+\lambda_{D'})/2, &
\Gamma^2&=(1+s^2)\gamma^2.
\end{aligned}
$$

Here $J$ sums both signs. Define

$$
U=-\frac{n^2(3n^2+4)}{8(n^2+1)},\qquad
W=16n^3\left[-\frac35+\frac{3n^2}{(6n-1)^2+9n^2}\right].
$$

The closed-word argument gives the following low-leading-vector identities, where $\Lambda h$ denotes multiplication by $\lambda_k$.

$$
\begin{aligned}
[h^2]_0 &= M+\gamma H, & [h\Lambda h]_0 &= J+\bar\lambda\gamma H,\\
[h^3]_0 &= (3n^3/4)\cos(2x+\theta), & [v h^2]_0 &= U\sin(2x+\theta),\\
[v h^3]_0 &= \tfrac32 (M_D+\gamma H)F+3M_o F-2W\sin(x+\psi).
\end{aligned}
$$

The $T,T,T'$ terms give $U=-(2b_T+b_{T'})n^3/4$. For the last identity, conditional on $x$ the two carriers $D,D'$ share a single fast phase. For two sinusoids $a_1,b_1$ of that phase, averaging gives $\langle a_1 b_1^3\rangle=(3/2)\langle a_1 b_1\rangle\langle b_1^2\rangle$. The paired terms involving the remaining waves contribute $3M_o F$. The other unpaired quartet is $R,R,R,R'$, giving coefficient $-(3b_R+b_{R'})(4n)^4/8=-2W$. These counting arguments use only leading-vector closure, so no independence assumption on the fast phases is needed.

For the sharp projection $2\le K<n-4$, write $Q=P_K(\omega^2)=\ell^2+M+\gamma H$. Periodic incompressible advection and integration by parts yield

$$
\begin{aligned}
\Pi_C&=-4\langle \ell^3(-H)\rangle,\\
\Pi_B&=-2\langle Q' v\omega^2\rangle,\\
\Pi_S&=-\langle(-H)\omega^3\rangle-\langle\ell'v\omega^3\rangle.
\end{aligned}
$$

Here $Q'=-\sin(2x)-\gamma F$ and $[v\omega^2]_0=-\sin(2x)+s(1+\cos(2x))+U\sin(2x+\theta)$. Their first-harmonic pairing vanishes. In $\Pi_S$, $\langle\ell'F\rangle=1/2$, $\langle\ell'\ell^2 F\rangle=1/8$, and the $\ell'\ell[v h^2]_0$ term gives $3U\cos\theta/4$ after including its sign and multiplicity. This yields
```

### UTC 2026-12-30T05:30:43.743233+00:00

Command: `sed -n 126,200p log.md`

Exit status: 0

```text

- At 2026-12-30T04:08Z ran the cached pc_trace.py converter on the visible main, DNS, figure and white-audit records. The export contains 865 events with timestamps and passes pc_trace.py check. It uses the combined model label GPT-6.3 Astra (persistent); GPT-6.1 Terra (ultra), marks omitted hidden prompts, private reasoning, credentials, unrelated sessions and private source files, and stores the result in trace/. The converter removed 94 home-directory strings and 5 email strings. The original private captures remain in .private/traces and are excluded by .gitignore.

- A clean-replay attempt at 2026-12-30T04:09Z used system python3 for src/budget_check.py and failed immediately with ModuleNotFoundError: No module named numpy. This is an environment mismatch, not a code failure. The documented swift interpreter was then used for the successful run, with the same output as results/budget_check.json.

- At 2026-12-30T04:11Z refreshed trace/ after the post-commit checks. pc_trace.py convert now reports 937 events with timestamps and pc_trace.py check passes with 41 messages, 482 tool calls and 414 tool results. The model transition remains explicit in trace/manifest.json, and the trace contains no hidden prompt or private reasoning records.
- At 2026-12-30T04:15Z an exploratory linear-stability matrix was assembled for the jointly forced exact family. The first Arnoldi run at n=16 and projection radius 112 was interrupted after several minutes because the sparse eigenvalue solve gave no output under the shared-load limit. This is a failed computational attempt, not evidence about stability. The matrix builder remains available in src/stability.py for reduced-radius checks.

## 2026-12-30T04:15–04:20Z · Fixed-force stability audit

- The full n=16, Lambda=112 Arnoldi attempt was stopped after several minutes without output. The failure is retained. A reduced Arnoldi calculation finished for Lambda=32 and 48. The leading real parts were 11.7011 and 19.5799 for the stationary profile, and 7.34112 and 13.6884 for the travelling profile. These are compressed-operator eigenvalues only.
- A Hermitian-part calculation on the full Lambda=112 matrix finished quickly. The matrix dimension is 39,380 with 486,472 nonzeros. The numerical abscissa is 2283.237723467673 for both stationary and travelling cases, with residuals 2.12e−12 and 2.65e−12. The travelling c dot grad term is skew-Hermitian, so it leaves the numerical abscissa unchanged. This proves the fixed-force linearized flow is not L2 contractive and demonstrates transient perturbation growth. It does not prove a positive eigenvalue of the full matrix.
- One auxiliary import command first failed because system python could not resolve the local baseline module. Re-running with PYTHONPATH=src and the Swift interpreter succeeded. The failure is an environment issue and is retained in the trace.
- At 2026-12-30T04:21Z refreshed trace/ after the fixed-force stability audit. pc_trace.py reports 1,018 visible events and passes check with 43 messages, 522 tool calls and 453 tool results. The stability construction, failed Arnoldi attempt and numerical-abscissa result are now included in the trace.
- At 2026-12-30T04:23Z the n=32, Lambda=224 Hermitian-part audit completed. The matrix has dimension 157,584 and 1,947,716 nonzeros. Numerical abscissae are 9175.446885130588 for the stationary profile and 9175.446885130630 for travelling, with residuals 1.14e−11 and 6.58e−6. The ratio to n=16 is 4.019, an O(n^2)-consistent growth over these two manufactured profiles. This is a transient L2-growth scale, not a spectral-instability theorem.
```

### UTC 2026-12-30T05:30:43.744792+00:00

Command: `rg -n -i pre.fix|legacy|translation_residual|force.check|symmetry_residual|corrected|low.frequency notes log.md results src`

Exit status: 0

```text
log.md:31:- `python3 ../research/cache/find.py --site ../research/cache --show PC-1641` then queries `vorticity Casimirs enstrophy cascade` (fluid dynamics), `two-dimensional inverse energy cascade vorticity transfer` (results), `higher Casimir flux` (fluid results), `--cites` with PC-1641, #4542, arXiv:2204.11794 and arXiv:1808.06186. The first three citation searches hit only the problem itself or no entries, the review has four accepted-result hits (rotating, stratified or Gibbs applications). No direct accepted solution or record/thread in the 7,759-result snapshot (accepted, results, index and graph read separately). Manifest SHA-256 `1db3f62b73137b59b2a251307758e1be42ef2a00422b3afea5829adabcf2d0a0`. Read PC-1640, 1642, 3132, 3133, 3136, 3526 and 9273. Missing detail shards 156 and 176 led to using founding.json. One revisions probe wrongly assumed a dict, corrected to a list. Used the result summaries and links for PCR-656, 3248 (comparison edge to 656), 11928 (Vlasov model). Full source review continues.
log.md:89:- The first diagnostic reader expected a v1 NPY header. Reading the actual archive showed v2 and the reader was corrected. The 21-frame pilot on a 216² diagnostic grid gave maximum absolute full and solver-projected quartic drifts of about 5.68e−14 and 0.681. At 17:42:25 ran the same calculation on all 1,201 base frames using the numerics environment and 768 MiB address limit, with arguments **src/budgets.py .private/dns/base.npz .private/dns/base_diag.npz**. Retrieved at 17:46:29. The two maximum absolute drifts were 1.115e−13 and 2.96506. Initial code and output SHA-256 9a9c916b7ef65b6aa40a959113af64efd32922e97ff727c17897f593708fc0ae and 9b6c6ced63e461be02f6f1b765ad4964271bf811a012ed9f753e51fd422cde06. Statistical analysis and independent checks follow separately.
src/stability_force_check.py:1:"""Independent check of the low-frequency force cancellation."""
src/stability_force_check.py:46:    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
src/stability.py:73:def symmetry_residual(mat, ks, base, direction):
src/stability.py:93:                translation_residual_x=symmetry_residual(mat, ks, base, 0),
src/stability.py:94:                translation_residual_y=symmetry_residual(mat, ks, base, 1))
notes/steady_audit_log.md:22:- At 16:54:21 ran `python3 -B src/phase_check.py > .private/steady_audit/report-attempt-1.json`. The initial eight cases passed. At 16:55:18 a Python source-edit heredoc failed to parse with an unterminated string literal before writing. Corrected its newline quoting at 16:55:30 and added independent enstrophy-loss, total-input and per-carrier work checks.
notes/steady_audit_log.md:48:- At 18:01:08 wrote `notes/sharp_audit.md`. At 18:01:59 a heredoc meant to clarify the dimensional units failed to parse before writing because of a backslash inside a string. Corrected the quoting at 18:02:10. Checked the leading lines and equation tags using `sed` and `rg`, and at 18:02:41 obtained SHA-256 `b79b3d38ec556cbc4d339f27d9b05a51764f53e2295328e1f1b80a6da0b3c331` with `sha256sum notes/sharp_audit.md`. This stage involved paper estimates and file inspection only. No simulation, numerical experiment, random seed or external retrieval was used.
notes/stability.md:26:The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.
notes/stability.md:28:Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.
notes/stability.md:30:A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.
notes/stability.md:32:The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That old output is preserved with legacy_real_moving in its filename. The corrected full Arnoldi calculation was not rerun because the Hermitian-part audit gives the required stability check. It was interrupted after several minutes without output. The failed attempt is retained in the log. The Hermitian-part calculation finished in seconds and gives the reproducible stability statement above.
notes/stability.md:43:PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
results/stability_n16_L48.json:29:      "translation_residual_x": 30.27063043119263,
results/stability_n16_L48.json:30:      "translation_residual_y": 37.757691208921436
results/stability_n16_L48.json:58:      "translation_residual_x": 36.33169164486974,
results/stability_n16_L48.json:59:      "translation_residual_y": 51.38002748844623
notes/grid.md:19:Across the last three rows the sharp export errors are below $1.6\,10^{-9}$ and the low-frequency force RMS below $2.5\,10^{-15}$. A low filter with distinct gains $g_1=2/3,g_2=1/5$ and a full Gaussian $g=\exp(-|k|^2/8)$ also agree with the low-mode formulas within $1.6\,10^{-9}$. The Gaussian comparison includes a nonzero high-tail error. Here its first high input is already suppressed by at least $e^{-32}$ for occupied vorticity modes. The experiment uses finite-support solutions with constant spatially averaged diagnostics. There is no stochastic error estimate attached to these deterministic checks.
notes/stability_independent_terra_log.md:58:results/stability_abscissa_n32_legacy_real_moving.json
notes/stability_independent_terra_log.md:59:results/stability_force_check.json
notes/stability_independent_terra_log.md:61:results/stability_n16_L32_legacy_real_moving.json
notes/stability_independent_terra_log.md:63:results/stability_abscissa_n16_legacy_real_moving.json
notes/stability_independent_terra_log.md:65:results/stability_force_check_pre_fix.json
notes/stability_independent_terra_log.md:66:results/stability_n16_L48_legacy_real_moving.json
notes/stability_independent_terra_log.md:69:src/stability_force_check.py
notes/stability_independent_terra_log.md:215:    73	def symmetry_residual(mat, ks, base, direction):
notes/stability_independent_terra_log.md:235:    93	                translation_residual_x=symmetry_residual(mat, ks, base, 0),
notes/stability_independent_terra_log.md:236:    94	                translation_residual_y=symmetry_residual(mat, ks, base, 1))
notes/stability_independent_terra_log.md:308:Command: `nl -ba src/stability_force_check.py`
notes/stability_independent_terra_log.md:313:     1	"""Independent check of the low-frequency force cancellation."""
notes/stability_independent_terra_log.md:358:    46	    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
notes/stability_independent_terra_log.md:401:    26	The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.
notes/stability_independent_terra_log.md:403:    28	Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.
notes/stability_independent_terra_log.md:405:    30	A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.
notes/stability_independent_terra_log.md:407:    32	The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That old output is preserved with legacy_real_moving in its filename. The corrected full Arnoldi calculation was not rerun because the Hermitian-part audit gives the required stability check. It was interrupted after several minutes without output. The failed attempt is retained in the log. The Hermitian-part calculation finished in seconds and gives the reproducible stability statement above.
notes/stability_independent_terra_log.md:418:    43	PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
notes/stability_independent_terra_log.md:548:notes/stability.md:26:The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.
notes/stability_independent_terra_log.md:549:notes/stability.md:28:Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.
notes/stability_independent_terra_log.md:550:notes/stability.md:30:A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.
notes/stability_independent_terra_log.md:551:notes/stability.md:32:The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That old output is preserved with legacy_real_moving in its filename. The corrected full Arnoldi calculation was not rerun because the Hermitian-part audit gives the required stability check. It was interrupted after several minutes without output. The failed attempt is retained in the log. The Hermitian-part calculation finished in seconds and gives the reproducible stability statement above.
notes/stability_independent_terra_log.md:557:notes/stability.md:43:PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
notes/stability_independent_terra_log.md:565:src/stability_force_check.py:7:from stability import base_profile, norm2
notes/stability_independent_terra_log.md:566:src/stability_force_check.py:21:def check(n, moving):
notes/stability_independent_terra_log.md:567:src/stability_force_check.py:22:    w = base_profile(n, 1, 1, moving)
notes/stability_independent_terra_log.md:568:src/stability_force_check.py:23:    c = (1, math.sqrt(2)) if moving else (0., 0.)
notes/stability_independent_terra_log.md:569:src/stability_force_check.py:35:    return dict(n=n, moving=moving, force_modes=len(force), nonlinear_modes=len(N),
notes/stability_independent_terra_log.md:570:src/stability_force_check.py:46:    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
notes/stability_independent_terra_log.md:1150:log.md:89:- The first diagnostic reader expected a v1 NPY header. Reading the actual archive showed v2 and the reader was corrected. The 21-frame pilot on a 216² diagnostic grid gave maximum absolute full and solver-projected quartic drifts of about 5.68e−14 and 0.681. At 17:42:25 ran the same calculation on all 1,201 base frames using the numerics environment and 768 MiB address limit, with arguments **src/budgets.py .private/dns/base.npz .private/dns/base_diag.npz**. Retrieved at 17:46:29. The two maximum absolute drifts were 1.115e−13 and 2.96506. Initial code and output SHA-256 9a9c916b7ef65b6aa40a959113af64efd32922e97ff727c17897f593708fc0ae and 9b6c6ced63e461be02f6f1b765ad4964271bf811a012ed9f753e51fd422cde06. Statistical analysis and independent checks follow separately.
notes/stability_independent_terra_log.md:1166:Command: `cat results/stability_force_check_pre_fix.json`
notes/stability_independent_terra_log.md:1223:Command: `cat results/stability_force_check.json`
notes/stability_independent_terra_log.md:1280:Command: `cat results/stability_abscissa_n16_legacy_real_moving.json`
notes/stability_independent_terra_log.md:1366:Command: `cat results/stability_abscissa_n32_legacy_real_moving.json`
notes/stability_independent_terra_log.md:1444:Command: `cat results/stability_n16_L32_legacy_real_moving.json`
notes/stability_independent_terra_log.md:1485:      "translation_residual_x": 12.777552208654425,
notes/stability_independent_terra_log.md:1486:      "translation_residual_y": 20.63205114512477
notes/stability_independent_terra_log.md:1522:      "translation_residual_x": 41.20764168448915,
notes/stability_independent_terra_log.md:1523:      "translation_residual_y": 42.98775565702354
notes/stability_independent_terra_log.md:1572:      "translation_residual_x": 12.777552208654425,
notes/stability_independent_terra_log.md:1573:      "translation_residual_y": 20.63205114512477
notes/stability_independent_terra_log.md:1609:      "translation_residual_x": 45.98262717802539,
notes/stability_independent_terra_log.md:1610:      "translation_residual_y": 46.76714435208015
notes/stability_independent_terra_log.md:1618:Command: `cat results/stability_n16_L48_legacy_real_moving.json`
notes/stability_independent_terra_log.md:1651:      "translation_residual_x": 30.27063043119263,
notes/stability_independent_terra_log.md:1652:      "translation_residual_y": 37.757691208921436
notes/stability_independent_terra_log.md:1680:      "translation_residual_x": 34.34534017732298,
notes/stability_independent_terra_log.md:1681:      "translation_residual_y": 46.686187689003546
notes/stability_independent_terra_log.md:1722:      "translation_residual_x": 30.27063043119263,
notes/stability_independent_terra_log.md:1723:      "translation_residual_y": 37.757691208921436
notes/stability_independent_terra_log.md:1751:      "translation_residual_x": 36.33169164486974,
notes/stability_independent_terra_log.md:1752:      "translation_residual_y": 51.38002748844623
results/stability_n16_L32_legacy_real_moving.json:37:      "translation_residual_x": 12.777552208654425,
results/stability_n16_L32_legacy_real_moving.json:38:      "translation_residual_y": 20.63205114512477
results/stability_n16_L32_legacy_real_moving.json:74:      "translation_residual_x": 41.20764168448915,
results/stability_n16_L32_legacy_real_moving.json:75:      "translation_residual_y": 42.98775565702354
results/stability_n16_L48_legacy_real_moving.json:29:      "translation_residual_x": 30.27063043119263,
results/stability_n16_L48_legacy_real_moving.json:30:      "translation_residual_y": 37.757691208921436
results/stability_n16_L48_legacy_real_moving.json:58:      "translation_residual_x": 34.34534017732298,
results/stability_n16_L48_legacy_real_moving.json:59:      "translation_residual_y": 46.686187689003546
results/stability_n16_L32.json:37:      "translation_residual_x": 12.777552208654425,
results/stability_n16_L32.json:38:      "translation_residual_y": 20.63205114512477
results/stability_n16_L32.json:74:      "translation_residual_x": 45.98262717802539,
results/stability_n16_L32.json:75:      "translation_residual_y": 46.76714435208015
```

### UTC 2026-12-30T05:30:43.756240+00:00

Command: `ls -l <local-home>/.conda/envs/swift/bin/python /usr/bin/python3`

Exit status: 0

```text
lrwxrwxrwx 1 <user> <group> 10 Nov 14  2024 <local-home>/.conda/envs/swift/bin/python -> python3.10
lrwxrwxrwx 1 nobody    nogroup   10 Aug  8  2024 /usr/bin/python3 -> python3.10
```

### UTC 2026-12-30T05:30:43.759165+00:00

Command: `python3 -B -c "import sys; print(sys.version); import numpy, scipy; print(\"numpy\", numpy.__version__, \"scipy\", scipy.__version__)"`

Exit status: 1

```text
3.10.12 (main, Jul 29 2024, 16:56:48) [GCC 11.4.0]
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'numpy'
```
