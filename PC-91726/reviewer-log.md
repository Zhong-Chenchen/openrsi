# Independent reviewer log — PC-91726

All timestamps UTC. Work restricted to PC-91726, with read-only access to the specified shared inputs. No delegation, external posting, contacts, Git commits or pushes. Retain the native session.

## 2027-01-01T17:29:26Z–17:30:34Z

Commands run from the PC-91726 project root:

- `pwd && ls -la && cat submission/baseline.md && cat ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt` (output truncated at 7000 tokens, but baseline read).
- `rg -n -i -C 4 '91726|cutoff|lower bound|Wasserstein' ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91726.html ../research/submission-refresh/round17/sources/2612.45645v1.txt | head -200` (output truncated at 8000 tokens).
- `date -u '+%Y-%m-%dT%H:%M:%SZ'`.
- An initial attempt to write this log via an exec JavaScript string failed with a syntax error before executing a shell command.

Finding communicated to manager. Gaussian smoothing can erase a high-dimensional Wasserstein gap even for the identity gradient map. Fix ε in (0,1), σ>0, let μ=N(0,1) and ν have density `(1+ε sin(kx))` with respect to μ, and take d-fold products. The 1-Lipschitz test `sin(kx)/k` and tensorization show

`W2²(μ^⊗d,ν^⊗d) ≥ d ε²(1-exp(-2k²))²/(4k²)`.

Under common Gaussian N(0,σ²I) smoothing the one-dimensional density ratio to N(0,1+σ²) is exactly

`1+ε exp(-σ²k²/[2(1+σ²)]) sin(ky/(1+σ²))`.

Thus product TV is at most `d ε exp(-σ²k²/[2(1+σ²)])/2`. At `k²=4(1+σ²)log(d)/σ²`, this tends to zero while the squared Wasserstein distance is Ω(d/log d). The map F=identity is the gradient of a strongly convex quadratic and has all singular values one. The example does not assert that these measures arise as iterates of one ULA chain. It disproves a generic transfer of such a W2 gap through Gaussian smoothing without further structural assumptions.

A separate variance-order warning in one dimension: let `F(x)=m x+(L-m)(x-a)_+` for `0<m<L`, and X~N(0,2), Y~N(a,1). As a→∞, `Var F(X)→2m²` and `Var F(Y)=Var(mZ+(L-m)Z_+)`, where Z~N(0,1). For L/m sufficiently large, the latter exceeds the former even though Var X>Var Y. The map may be smoothed while keeping derivative in [m,L]. Adding the same independent Gaussian noise to both outputs preserves the variance reversal. This rules out propagation of variance ordering based only on co-Lipschitzness when the input laws differ in location.

## 2027-01-01T17:31:25Z

An exact dimension-order W2² gap can coexist with vanishing TV before and after common smoothing. Take μ=N(0,I_d), ν=(1-p)μ+p N((√d/p)e₁,I_d), with p→0. Their mean difference has norm √d, so W2²≥d, while their TV is at most p. This construction uses rare remote mass and lacks a dimension-independent concentration bound. Both counterexamples work for strict contraction `F(x)=a x`, fixed 0<a<1. The oscillatory measures have uniform Poincaré constants by bounded density comparison with Gaussian measure and tensorization, but their log-density curvature grows with k. These findings were sent to the manager.

Command `ls -l reviewer-log.md && cat reviewer-log.md`, from the required work directory, verified the initial log was written.

## 2027-01-01T17:33:12Z–17:34:02Z — candidate counterexample review

Manager supplied a proposed construction involving a finite sequence of sorted-quantile jets, smooth bounded density perturbations with Hermite cancellation, a zero-gradient ball around the Gaussian quantile, diagonalization, and a slow independent scalar coordinate. I checked the algebra without running code. No contradiction identified so far.

The claimed jet condition is equivalent to the known finite-data convex C1,1 interpolation condition after replacing G by G+(M/2)||x||², whose gradient Lipschitz bound is 2M. For a fixed pair of jets, the permutation-dependent expression reduces to a negative inner product of the vectors Mx_i±g_i and Mx_j∓g_j, so if both vectors are coordinatewise increasing, the rearrangement inequality shows the sorted matching is worst.

For a=3/4 and η tending to zero, the proposed coefficient satisfies b→(1−a)t/(a+t²), t=tan θ, with maximum (1−a)/(2√a)=0.144338.... If b≤0.16, ||k||≤0.12 and ||D||=a², giving c≤a²√(1+0.16²)<0.57. These calculations check the numerical slack.

Outstanding proof obligations: interpolation inequalities for all jet pairs and all points in the claimed zero-gradient ball, with approximation errors included; control of escaping that ball over the entire logarithmic time horizon; invariant-law comparison; dimension-uniform empirical quantile estimates; and an explicit diagonal choice. The extreme smallness of the final radius is consistent with fixing m and N first and taking d sufficiently large. No conclusion about the full construction until those estimates have been checked.

## 2027-01-01T17:34:46Z — bounds towards all-pair interpolation

For ideal rotating jets, write the larger radius r_i=1 and r_j=ρ≤0.6^(j−i), with ||k||≤K<M and k_i perpendicular to u_i. If successive u and k change by at most Cη, then ||dx||≥1−ρ, ||dg||≤K(1−ρ)+Cρ(j−i)η and |⟨g_i+g_j,dx⟩|≤2Kρ(j−i)η. The latter follows from the two orthogonality identities. Since sup_n n 0.6^n is finite, all η errors are uniformly bounded, and the ideal η=0 interpolation margin is at least (M²−K²)(1−0.6)². This gives a route to all-pair bounds, assuming uniform approximations and adjacent variation estimates.

For a jet paired with the zero-gradient ball, first consider radii r_end/r_i≤δ. A small fixed δ gives strict slack from K<M by the triangle inequality. For r_end/r_i>δ only a bounded number of preceding steps are possible, and k=O(η) near the last endpoint. The prefix-to-rotation case admits the same split: the prefix has zero gradient, and pairs of comparable radii meet only during a bounded number of initial steps, where k=O(η). Both arguments need explicit constants and inclusion of errors. These observations were sent to the manager.

## 2027-01-01T17:35:21Z–17:36:03Z — revised finite construction

Manager revised the construction to m=ceil(sqrt(log d)), J=10000 steps per quadrant, N=200m initial Gaussian steps, and an equilibrium zero-gradient jet only. The independent scalar relaxation time is T=8(J+201)m. This removes the previous zero-gradient-ball and high-Hermite-tail requirements. Review is ongoing.

The invariant-law comparison is valid provided the Gaussian order-statistic estimate and C1,1 extension assumptions hold. For L=a+M, z_d the sorted Gaussian quantile vector, and ∇G(z_d)=0, couple a Gaussian stationary AR(1) step and a ULA step synchronously and use ||∇G(x)||≤M||x−z_d||. This yields W2(π̂,γ^⊗d)≤M(1−L)^−1(E||Z−z_d||²)^1/2=O(sqrt(log d)). If the endpoint law has this same Wasserstein bound, m more contractive steps and one Gaussian smoothing step yield TV→0. The prefix deviation is r_N=(1−sqrt(1−a^(2N)))=exp(−115.07m+O(1)), providing room for a bounded Hermite approximation growing as e^(20m).

Correction at 2027-01-01T17:39:21Z: the preceding displayed estimate requires sorting Z. As written, E||Z−z_d||² is Θ(d). The interpolation includes every permutation Pz_d as an equilibrium jet, so ||∇G(Z)||≤M min_P||Z−Pz_d||=M||sort(Z)−z_d||. The Gaussian order-statistic bound applies to this sorted norm. The correction was sent to the manager.

I checked a minor bound: c can exceed a^(j+1) because ||u+bv||>1. Nevertheless c≤a^(j+1)sqrt(1+0.16²)<a^j, so multiplying over all J(m−1) steps gives the proposed r_end≤a^{Jm(m−1)/2}. Findings and assumptions were sent to the manager. No conceptual contradiction found to date.

## 2027-01-01T17:38:06Z–17:38:51Z — mollification and numerical diagnostic

Mollifying G and subtracting its gradient at zero ensures the origin is the minimizer but generally perturbs the equilibrium-quantile gradient anchor. The synchronous invariant-law estimate should include this residual. Dimension-dependent mollification can make it and accumulated proxy errors arbitrarily small while preserving strict curvature slack. This point was sent to the manager.

Two attempted commands failed before shell execution because JavaScript strings had invalid quoting. The successful command, run in the project root, was:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -c 'import math; a=.75; J=10000; e=math.pi/(2*J); b=lambda t:(math.cos(t)*math.sin(t+e)-a*math.sin(t)*math.cos(t+e))/(a*math.cos(t)*math.cos(t+e)+math.sin(t)*math.sin(t+e)); vals=[b(k*e) for k in range(J)]; db=max(abs(vals[k+1]-vals[k]) for k in range(J-1)); print("eta",e,"b range",min(vals),max(vals),"max delta b",db,"max delta k bound",a*(db+max(vals)*e),"c maximum bound",a*a*math.sqrt(1+max(vals)**2))'
```

The sampled bounds were η=0.00015707963267948965, b between 0.00015707963397146782 and 0.144497922450069, maximum within-quadrant |Δb| 0.000052359871100188975, corresponding |Δk| bound 0.000056293163761196394, and c≤0.568342063927034. This is a numerical diagnostic, not an analytic proof of the inequalities.

## 2027-01-01T17:40:52Z — review status

For m≈sqrt(log d), the Gaussian cell projection error e^{O(m)} sqrt(log d/d) and errors e^{−5m} are asymptotically smaller than the fixed interpolation margins, while the short final contraction m dominates log log d. This scale check does not replace verifying the analytic bounds on each approximation. The reviewer requested a finished draft from the manager for line-by-line review. In particular, the Gaussian empirical-W2 estimate, clipped Hermite quantile expansion, precise all-pairs interpolation, and smoothing of the extension remain unverified as a complete proof.

## 2027-01-01T17:43:48Z–17:45:32Z — independent review of complete submission

At the manager's request, read the complete files using the shell commands cat submission/solution.md and cat submission/baseline.md, and obtained the clock with date -u '+%Y-%m-%dT%H:%M:%SZ'. Subsequently inspected the problem statement with sed -n '60,77p' on the supplied local problem HTML, and searched the supplied source for Conjecture 5.1 using rg. Searched this log for absolute home-directory paths with rg; exit status 1 means none remained after redaction. All shell commands used the project root as workdir. No network, delegation, Git operation, or change to the manuscript occurred.

Verdict to date: no concrete error or counterexample found. The mathematical argument is intricate and this is an independent manual review, not a machine-checked proof or a literature priority search. Specific checks follow.

- Sections 1–2: the chosen update has σ²=1−a², prefix radii satisfy r_(i+1)/r_i≤a², plane endpoints are consistently indexed, and the expression for b makes D(u+bv) proportional to u_next. The b and c bounds agree with the diagnostic above. The final radius estimate follows from c≤a^j and the sum 1+...+(m−1).
- Section 3: for bounded centered B, the Gaussian tail ratios imply uniform |Q−z|=O(δ), |Q²−z²|=O(δ) outside a compact set, and φ(Q)/φ(z)=1+O(δ). Substitution into the quantile identity yields the stated absolute O(δ²) error and Q'=1+O(δ). The Hermite lowering identity and integration-by-parts contraction for T check. The OU adjoint identity follows from exchangeability of the two Gaussian coordinates. The clipping tail envelope implies the asserted exponentially small L² error, and dividing by c≥a^(m+1) still leaves an exponentially small relative error. The construction uses first-order expansions with a uniform second-order remainder, rather than unproved higher-order expansions.
- Section 4: the beta moments of U_(l) yield the stated logarithmic means and variances. Coupling with one independent uniform point in each cell and summing the resulting harmonic bounds gives the Gaussian ordered-sample estimate O(log d). Uniformly Lipschitz clipped Hermites and the normal cell estimate give the required relative projection errors after the common center cancels. The finite-d estimates are asymptotic and may require very large d, as allowed by the theorem.
- Section 5: for sorted representatives, the published estimates follow from ||u_i||=1, k_i perpendicular to u_i, geometric radii and successive increments. Explicitly, the constants give 0.12+0.00375/0.4=0.129375<0.13 and 2·0.12·0.001·3.75/0.4²=0.005625<0.006. The residual margin is 0.04−(0.13²+0.4·0.006)=0.0207. I expanded the signed matching expression and confirmed its rearrangement sign. The convex conjugate construction has the claimed data values and gradients, and strong convexity gives the Lipschitz gradient bound. Taking the entire permutation orbit makes the max construction invariant. Gaussian mollification and subtraction of the gradient at zero give the claimed 2M/sqrt(d) residual, including at the equilibrium anchor.
- Section 6: the ordered sample is compared with the permuted jet, and applying the same noise couples to the specified product law. Symmetry is essential for the invariant comparison and is used correctly: the error depends on sort(Z)−A_d z, not on the unsorted difference. The O(sqrt(log d)) one-step errors form a geometric series under the L=19/20 contraction. At the last ideal time sqrt(d) r_end→0, while L^m sqrt(log d)→0. Gaussian translation and Pinsker give the last TV bound.
- Sections 7–8: the independent slow coordinate has the declared Hessian, its time scale T is an integer multiple of four, and T/4 exceeds the fast-block bound. Its limiting variance at sT is 1−e^(−2s). The affinity estimates establish the claimed inequalities at T/4 and T/2, so monotonicity yields the asserted mixing-time ratio. Spatial scaling for other prescribed h is consistent with the noise and Hessian transformations.
- Baseline: independently checked the Gaussian affinity formula, coefficient and lower-bound constants, and the contraction/Poincaré calculation for the window. They are consistent with the stated step restriction and discrete invariant law.

Residual limitations: I did not build an independent proof assistant formalization, numerically construct the enormous finite-dimensional convex conjugate, independently check literature novelty, or replace every asymptotic big-O statement by explicit constants. The estimates above were checked analytically against the manuscript and the small deterministic b diagnostic, and no overall correctness certification beyond that scope is claimed.

## 2027-01-01T17:46:00Z–17:46:20Z — mixing profile supplement

At the manager's request, ran cat submission/profile.md from the project root and reviewed the additional argument. For p rotation steps, summing the plane labels gives p²/(2J)+O(p+1), and the constants yield the stated τ=200+sqrt(J/|log a|). When s<τ, the signal sqrt(d)r_n dominates sqrt(log d). The distance to the permutation orbit is 1-Lipschitz, sorting realizes the minimum, and the manuscript's product-proxy and invariant W2 estimates give the two second-moment estimates needed for the separating event. For s>τ, choosing τ<s'<min(s,200+J) leaves O(m) contraction steps after the product-proxy distance becomes o(1), proving the fast-block upper bound.

For the slow coordinate, I independently solved the density-crossing equation and obtained c²=−q log(q)/(1−q). The formula for G, its strict decrease, and the inverse-level bracketing argument check, including levels at the jump. For nonreversibility, mixed derivatives of the detailed-balance identity yield ∂_i F_j(x)=∂_j F_i(y) for all x,y, hence DF is constant. This contradicts the baseline lower bound for a quadratic fast block along an infinite dimension subsequence. I found no concrete error in the supplement. The same limitations on formalization, explicit asymptotic constants, and independent literature priority stated above apply.
