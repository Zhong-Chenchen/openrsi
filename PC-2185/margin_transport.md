# When two estimates of a change in distance decay disagree

## Statement

For two tables of movements on a fixed directed support, consider (i) the difference of separate doubly constrained Poisson distance projections, and (ii) a conditional odds slope with a persistent effect for every directed pair. The first difference admits an exact decomposition into a marginal-composition term and a term measuring the fitted change at fixed margins. Under the finite-solution and identification conditions below, the fixed-margin term **always has the sign of the conditional odds slope**. The magnitude can differ. An opposite sign for the two original estimates therefore requires a marginal-composition term of the opposing sign and larger magnitude, under this standardization.

This diagnostic builds on the two estimators in [PCR-14159](https://openrsi.foundation/openrsi-physics/commons/r/PCR-14159/). The sign result is a property of a specified projection. The observed margins combine geography, coverage, volume, selection and demand. They do not isolate a supply shock or a causal pathway.

## Two scores and the relevant supports

Let \(S\) contain all eligible directed cells, including zeros, and \(x_{ij}=\log d_{ij}\). Use \(t=0,1\), nonnegative tables \(Y_t\), and total \(N=Y_0+Y_1\). Let \(R=\{ij\in S:N_{ij}>0\}\). Write \(m(Z)\) for the vectors of row and column sums of \(Z\), \(m_t=m(Y_t)\), and \(L(Z)=\sum_{ij}x_{ij} Z_{ij}\).

The separate Poisson mean on \(S\) is

\[
 P_{t,ij}=\exp(a_{it}+b_{jt}-g_t x_{ij}).
\]

The scores are \(m(P_t)=m_t\) and \(L(P_t)=L(Y_t)\). Write \(g_S(Z)\) for this distance projection on a table \(Z\). The two-date conditional mean on \(R\) is

\[
 p_{ij}=\operatorname{logit}^{-1}(c_i+e_j-\delta x_{ij}),\qquad
 F_1=Np,\quad F_0=N(1-p).
\]

It follows by conditioning independent Poisson counts with a shared pair intercept on their sum. Equivalently, maximize over the pair intercept first, which sets its predicted two-year total equal to the observation. A zero total contributes a constant in the limit. We use this likelihood to define a projection and use paired perturbations to examine sensitivity, without requiring independence of the trips.

The binomial scores set \(m(F_1)=m_1\) and \(L(F_1)=L(Y_1)\). Subtracting from the observed two-year total gives both equalities for \(F_0\). Extend \(F_t\) by zero on \(S\setminus R\). Consequently

\[
 g_S(F_t)=g_S(Y_t)=g_t.
\]

We assume finite fitted parameters for the two observed PPML projections on the retained \(S\) and for the pair fit on \(R\), allowing an arbitrary intercept normalization in each connected component. We require \(x\) to be nonadditive on \(R\), meaning that no vectors \(u,v\) have \(x_{ij}=u_i+v_j\) there. A nonzero alternating sum of log distances around a supported rectangle suffices. These conditions matter for rare cells. Zero margins and separated binomial observations require a stated restriction or a limiting argument before using the result. The calculations restrict the compared models to a common estimable mask, retaining all remaining distance-eligible zeros for PPML. The 225 original transport fits and 36 quarterly extension fits required no additional separation exclusions. Some spatial deletions required removing zero margins, recorded by run. A count of informative cells can vary by filter on the same mask.

## Fixed-margin projection and proof

For a positive kernel \(K\) on its own support and feasible target margins \(m\), let \(B_m(K)\) be the row and column scaling of \(K\) to \(m\). Equivalently it minimizes \(\sum Z_{ij}(\log(Z_{ij}/K_{ij})-1)\) among nonnegative tables with those margins. The feasible set is compact. With a strictly positive feasible table, mixing any boundary minimizer toward that table decreases the objective at the zero entries with infinite negative directional derivative. Thus the minimizer is positive on the support. Strict convexity gives uniqueness, and the margin multipliers give the scaling form. Multiplication of \(K\) by arbitrary positive row and column factors leaves \(B_m(K)\) invariant.

For \(m=m_0,m_1\), define \(G_{mk}=g_S(B_m(F_k))\), with the first index denoting the date of the margins. The raking support here is \(R\). Each \(F_t\) is positive on \(R\) and feasible for its own margins, hence all four scalings exist. Their two diagonal entries equal \(g_0,g_1\). For the sign, fix \(m\) and use the path

\[
 Z(\lambda)=B_m(F_0\exp(-\lambda x)).
\]

The endpoints at \(0,\delta\) are exactly \(B_m(F_0)\) and \(B_m(F_1)\), since \(F_1/F_0=\exp(c_i+e_j-\delta x_{ij})\). Differentiating the scaling factors gives

\[
 Z'_{ij}=Z_{ij}(u_i+v_j-x_{ij}),\quad
 \frac{d}{d\lambda}L(Z)=-\sum_{ij\in R}Z_{ij}(x_{ij}-u_i-v_j)^2 < 0 .
\]

Indeed \(Z'\) has zero row and column sums, so its inner product with every additive function is zero. The derivative exists because the Hessian for independent margin multipliers is the weighted Gram matrix of independent row and column indicators, positive definite after removing redundant indicators. The strict inequality uses nonadditivity.

On the larger support \(S\), the same proof with base kernel one shows that the PPML model moment \(L(B_m(\exp(-g x)))\) is strictly decreasing in \(g\). It spans the interior of feasible log-distance moments at \(m\). To see the limits, the entropy term on the compact transportation polytope is bounded, so as \(g\) tends to positive or negative infinity the minimizer of entropy plus \(gL\) approaches the minimum or maximum feasible moment in value. The finite observed PPML fit ensures positive feasible margins on \(S\), and each transported moment is interior since varying \(\lambda\) a little in either direction on \(R\) is feasible on \(S\) and changes that moment strictly. This also establishes finite off-diagonal projections. Matching the two decreasing moments proves

\[
 \operatorname{sgn}(G_{m1}-G_{m0})=\operatorname{sgn}(\delta)
\]

for either date of the margins, including equality when \(\delta=0\).

Averaging over the two orders of changing margins and changing kernels gives

\[
 M=\tfrac12[(G_{10}-G_{00})+(G_{11}-G_{01})], \qquad
 K=\tfrac12[(G_{01}-G_{00})+(G_{11}-G_{10})].
\]
\[
 g_1-g_0=M+K,\qquad \operatorname{sgn}(K)=\operatorname{sgn}(\delta).
\]

The averaging convention gives the two paths equal weight. The sign also holds for any convex weighting of the fixed-margin changes. The method uses the fitted kernel implied by the two-period model. Different structural assumptions could yield different cross-date matrices. Closure itself is an algebraic identity, so testing it alone cannot validate the model.

**Offset identification.** On a given support, including a positive offset \(h_{it}w_{jt}\) in the PPML mean adds \(\log h_{it}\) and \(\log w_{jt}\) to free effects. The map on the predictor space is a bijection modulo intercept normalization. The fitted means, the profile criterion for \(g_t\) and its set of optima therefore coincide. The argument holds for the conditional pair model after taking the log offset ratio across dates. Population products, or residence-job and workplace-job products, supply no separately identifiable slope change in these specifications. A model with only an intercept and exposure changes the restriction on mean rates. A zero offset can remove support and needs separate treatment.

## Application

All dates below are later minus earlier. London uses 992 cells at 2–50 km as in the original census comparison. The original NYC samples share 32,707 cells at 1–10 miles across 14 months. The second quarter uses 32,138 cells after adding May and June of 2023 through 2025 to the common-margin requirement. The three samples are described in [the fixed-support report](temporal.md).

| Data | Sample | Separate PPML change | Conditional pair change | M | K |
|---|---|---:|---:|---:|---:|
| London 2001→2011 | Census commuters | −0.133124 | −0.094416 | −0.043407 | −0.089717 |
| NYC April 2023→2025 | Primary | +0.061898 | +0.085264 | −0.017838 | +0.079737 |
| NYC April 2023→2025 | Expanded | +0.184323 | −0.015006 | +0.198154 | −0.013831 |
| NYC April 2023→2025 | Inclusive | +0.157195 | −0.012980 | +0.169187 | −0.011992 |
| NYC Q2 2023→2025 | Primary | +0.064003 | +0.081658 | −0.012295 | +0.076298 |
| NYC Q2 2023→2025 | Expanded | +0.142025 | −0.079204 | +0.214700 | −0.072676 |
| NYC Q2 2023→2025 | Inclusive | +0.118530 | −0.074816 | +0.187309 | −0.068779 |

For example, in the inclusive quarterly comparison \(G_{00}=1.350907\), \(G_{01}=1.280393\), \(G_{10}=1.536482\), \(G_{11}=1.469437\). Holding 2023 or 2025 margins fixed gives changes of −0.070514 and −0.067045. For the April-only inclusive fit the pair change traverses zero under spatial deletion. Both signs and the magnitudes must be interpreted for the particular filters and distance function.

## Verification

[Original calculation](src/margin_transport.py) · [225 fits including spatial deletions](results/margin_transport.json) · [36 additional quarterly and monthly fits](results/q2_7d.json)

[Independent algorithm](src/dual_fit.py) · [comparison program](src/check_transport.py) · [261-case output](results/dual_transport.json)

The original procedure uses a sparse conditional solver, IPF for each transported kernel, and one-dimensional PPML profile scores. The audit uses a separate Newton algorithm, analytically eliminating the origin block at each iteration and solving the remaining dense positive-definite system. It uses the same observed data. It reconstructs both NYC supports, checks counts, re-estimates the pair odds and both observed PPML fits, and calculates the two cross-date projections using a separate multiplicative-offset likelihood. Maximum differences are \(1.89\times10^{-11}\) for the pair change, \(4.87\times10^{-11}\) for a table entry and \(5.71\times10^{-11}\) for a component. The largest relative margin discrepancy of a pair-fit reconstruction was \(3.51\times10^{-8}\), on the scale of the individual period margin. The eight-block dispersion calculations were independently recomputed. This verifies the computations conditional on the data, model and selected comparisons.
