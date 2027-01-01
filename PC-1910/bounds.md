# What can site coverage certify about a whole-crystal error?

## Observable quantities and conditional model

Let $x$ denote the species and the two projected radial sums in [the protocol](protocol.md), with distance $\rho$ Euclidean within a central species and infinite otherwise. On a species, $T$ is the set of descriptors in the actual training subset, assumed nonempty. Let $d(x)=\min_{v\in T}\rho(x,v)$, and let $\mu_C$ give mass $1/N_C$ to every site of $C$, retaining multiplicity. A crystal's coverage statistic at threshold $\theta$ is $p_C(\theta)=\mu_C\{d>\theta\}$. The empirical errors are absolute differences of two totals for the same cell, divided by $N_C$.

Consider how much one could change a whole-structure predictor by adding $\int h\,d\mu_C$ eV per atom, where $h$ is zero on every training descriptor and is $K$-Lipschitz in each central species. This is a restricted model of undetectable changes to a predictor. It supplies no partition of DFT energy among sites. Agreement of training **totals** alone would allow additional changes, as quantified below. There is no postulate that DFT residuals obey this regularity model.

## Exact single and matched sensitivities

For one crystal define $R(C)=\int d\,d\mu_C$. For low and high crystals $A,B$ with the same reduced formula, their species fractions agree exactly. Replicate their sites to $m=\operatorname{lcm}(N_A,N_B)$, giving each copy mass $1/m$. Let $W$ be the minimum over all bijections preserving center species of the mean cost

$$c(x,y)=\min\{\rho(x,y),d(x)+d(y)\}.$$

Write $D$ for the same minimum with direct cost $\rho$. Then

$$\sup_h\left|\int h\,d\mu_C\right|=K R(C),\qquad
\sup_h\left|\int h\,d(\mu_B-\mu_A)\right|=K W(A,B).$$

The first equality follows from $|h|\le Kd$ with equality at $h=Kd$. For the second, collapse the training points of a species to one point. Direct travel and travel through that point give exactly $c$. Each admissible function is $K$-Lipschitz in $c$, proving the upper bound by any matching. A matching attaining the bound and a single attaining function can be constructed together. Here and below take $K=1$ for the proof and scale afterwards.

In each species choose a minimum-cost assignment $\pi$. On the row vertices put an arc $k\to i$ with length $c_{i,\pi(k)}-c_{k,\pi(k)}$. Every cycle has nonnegative total length, otherwise reassigning the matched columns around the cycle lowers the cost. Add a source with zero-length arcs to all vertices. Its shortest distances $u_i$ and $v_{\pi(k)}=u_k-c_{k,\pi(k)}$ satisfy $u_i-v_j\le c_{ij}$, with equality on each matched edge. The function $g(x)=\min_j\{c(x,y_j)+v_j\}$ is 1-Lipschitz in $c$ and takes value $u_i$ on row point $x_i$. It takes value $v_j$ at each column point $y_j$, by its own term for the upper bound and the matched equality and Lipschitz inequality for the lower bound. Subtracting its value at the collapsed point leaves the integral difference unchanged by species balance. This gives one scalar on the union of the supports, including repeated descriptors. The sign can be reversed. The argument gives the same optimum even over fractional couplings, since integrating the dual inequality lower bounds every coupling. Consequently further replication, including a change of supercell, preserves the answer.

This is the finite specieswise application of the relative transport cost, distance to zero and duality already established by Bubenik and Elchesen. Matching periodic structures by cell replication also has a direct precedent. Here the distinguished set is the actual, changing training environment set. [Bubenik and Elchesen, Eq. (6.1), Lemmas 6.2 and 6.15, Thm. 7.6](https://arxiv.org/abs/2411.05678) · [De et al., Sec. II.B and II.D](https://arxiv.org/abs/1601.04077)

**Connection to the task.** If the signed residuals on one formula have the form $r_C=b_f+\int h\,d\mu_C$, an anchor error $|r_A|\le a$ gives $|r_B|\le a+KW$. This upper bound is sharp for a single pair because a maximizing $h$ and a formula offset can align $r_A$ with the increase. A strict hit at $B$ is guaranteed under these assumptions if $a+KW<\tau$. Conversely, an observed difference requires $K\ge|r_B-r_A|/W$ when $W>0$. This is a necessary scale for a pair. The empirical work evaluates this diagnostic after predictions are fixed. No test residual is used as an input to a predictor.

There is a version entirely at crystal level. The function $W$ is a pseudometric on a formula by its expression as a supremum of absolute differences. A scalar crystal residual with Lipschitz constant $K$ in this pseudometric obeys the same pairwise bound. For a finite set of observed crystals, its least possible Lipschitz constant is exactly the maximum pairwise ratio over **all** pairs, with a positive numerator at zero denominator giving infinity. Necessity follows by definition. For sufficiency, take the minimum of $r_j+KW(C,C_j)$ over observations $j$. This interpolates each observation and has the stated Lipschitz constant. The LL × HH ratios use only some pairs. A shared additive site function is more restrictive and can fail even when every pair is separately feasible. The three-crystal counterexample and the joint uniform-slack dual are proved in [the independent mathematical review, §3](evidence/baseline/bound-review.md).

## Quantitative checks as training grows

Let $p_{C,z}(t)$ count sites of species $z$ with $d>t$ divided by the total atom count. The area between the element-specific tails has an exact computation by sorting the replicated scalar distances in each species. Every coupling pays at least that area, since $c(x,y)\ge |d(x)-d(y)|$, and the latter cost integrates the mass crossing each threshold. Sorted pairing attains the least scalar disagreement at every threshold by nesting the two upper sets. Thus

$$|R(B)-R(A)|\le\int_0^\infty |p_B(t)-p_A(t)|\,dt
\le \sum_z\int_0^\infty |p_{B,z}(t)-p_{A,z}(t)|\,dt
\le W\le\min\{D,R(A)+R(B)\}.$$

A strict difference at a fixed finite threshold persists over a nonzero right interval for finite samples, so every matched LL × HH pair has positive $W$. If $s,l$ denote nested small and large training sets, put $S=R(A)+R(B)$. Each matching cost decreases entrywise by at most the sum of the two decreases in $d$. Averaging that sum is independent of the matching. Evaluating the small-set cost at a large-set minimizer gives

$$0\le W_s-W_l\le S_s-S_l.$$

The numerical checks in [relative_cost.py](scripts/relative_cost.py) also construct a dual certificate for each assignment. A dual inequality violation bounded by $\eta$ per copy is removed by subtracting $\eta$ from every row potential. It costs at most $\eta$ in the normalized lower bound, subject to floating-point evaluation of the cost matrix. These are floating-point checks.

## Why the poor fraction alone cannot decide success

Use the stated radial sums on five separated homonuclear dimers of five distinct species in one periodic cell. Distances between dimers and all their images exceed 4 Å. A site's vector is the two radial weights times its species' unit vector in the two blocks. On the bond-length interval $(3.5,4)$ Å the two weights are continuous and strictly decreasing. Train on unary cells at one bond length and choose the development length at an interior point on one side of it. Every development distance is the same positive $\theta$, including its 75th percentile. Two same-formula five-species cells with distances $\theta-\epsilon$ and $\theta+\epsilon$ exist for arbitrarily small positive $\epsilon$. Their poor fractions are 0 and 1, yet direct matching cost and hence $W$ tend to zero.

For any fixed $K>0$ and strict tolerance $\tau>0$ use a base signed residual $\tau$ for this held-out formula. Add either sign of the mean of $K\max(-d,d-\theta)$. Both modifications are zero on training sites, with the specified Lipschitz bound. For $\epsilon<\min(\theta/2,\tau/K)$ the residuals are $\tau-K\epsilon$ and $\tau+K\epsilon$ in opposite orders in the two constructions. This reverses which bin succeeds. The example establishes a logical limitation of the descriptor and training constraints. It makes no statement about a DFT calculation for such cells.

Finally, if we require only zero change on **training crystals**, there is a different sharp sensitivity. With $T$ the training-crystal-by-descriptor averaging matrix, $s=\mu_B-\mu_A$ and $\mathcal D$ the direct within-species transport cost of a balanced signed measure,

$$W\le \sup_{Th=0,\ \operatorname{Lip}(h)\le1}s^Th
=\min_{\lambda:\,s-T^T\lambda\ \text{species-balanced}}\mathcal D(s-T^T\lambda)\le D.$$

The [finite projection proof and periodic counterexample, §5](evidence/baseline/bound-review.md) show that the middle quantity may stay bounded away from zero while $W\to0$, at a fixed development threshold and a binary coverage contrast. This is why the site-anchor hypothesis must be explicit.

## Interpreting the finite tables

[scales.py](scripts/scales.py) uses the fixed LL × HH rows of a formula. For an ordered pair write $g=|r_H-r_L|$. The columns named K report $g/W$ in eV/atom per descriptor unit, conditional on the site-anchor hypothesis above. The maximum is a lower bound on any single constant that works across these pairs. The median first averages the ratios within each formula. The tables also give pair-weighted and equal-formula summaries, since a single formula may account for many pairs. The effective geometry, including improvements of $W$ over $D$ and $R(L)+R(H)$, is in each task's costs.csv. A gain must exceed $10^{-10}$ descriptor units to count.

For a fixed pair, a common shift of both predictions can yield two strict hits exactly when $g<2\tau$. Necessity is the triangle inequality and sufficiency follows by centering the two residuals. Suppose in addition that an admissible $K$-Lipschitz site perturbation may change their signed difference. Its possible differences fill $[-KW,KW]$ by scaling a maximizer. The infimum $K$ permitting simultaneous hits with a common shift is therefore $(g-2\tau)_+/W$ for $W>0$. If $g\ge2\tau$ this infimum is excluded by strictness. The columns K_slack_max report the maximum of these per-pair infima. They bound the complexity required to make all pairs successful with one function and a shift per formula from below. The maximizing pair can differ between tolerances. The constants here use test outcomes after prediction lock and have no prospective calibration.

The independent computation of prediction-gap errors in [gaps.py](scripts/gaps.py) supplies a check on $g$, since taking the difference of signed residuals equals subtracting the target gap from the predicted gap. In gaps.csv the field eligible_pairs instead counts **target** separations $\ge2\tau$. This eligibility diagnostic tests whether two hits necessarily resolved the correct ordering. The scales.csv column gap_ge_2tau concerns **residual** separations and tests whether two hits are compatible with a common shift.
