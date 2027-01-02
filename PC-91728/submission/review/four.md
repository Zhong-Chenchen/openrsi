# Independent adversarial review of the PC-91728 four-mode theorem

Reviewed 2027-01-01 UTC. Scope is the four-mode result and its finite arithmetic, not the separate large-mode theorem. I found no definite mathematical counterexample in the examined derivations. This is a focused audit, not a fully independent proof or a complete execution of the claimed 1,964 certificate cells.

## Definite deliverable defect

`PC-91728/submission/four-modes.md:241` links `../check_output.txt`, but `PC-91728/check_output.txt` does not exist in the reviewed workspace. Save the actual full certificate output at that target or change the link to a real output record. This does not by itself refute the theorem. The parent session was notified.

## Coverage and arithmetic

The regions at lines 11–17 cover the origin, the small-x two-branch region and the large-x part. At k=70 the direct condition holds at x=1/6 exactly, because (floor(70/2)+1)^2/6=216. For x below 1/6, the completion condition for k>=70 holds on the residual interval starting at 1/48, since 73^2/48>36. For x<=1/48 the shifted-ball and completion conditions are complementary. For k<=69 the independent script verifies all 88 cells are adjacent, that omitted rank-cell pairs satisfy the stated analytic test at the left endpoint, and the right edge exceeds 40. This uses the implementation's cells and tests but checks their rational relations independently. It does not rerun the 1,964 positivity assertions.

For the interval code, the odd Taylor sum for exp(-a/64), six downward dyadic squarings, and repeated downward products have the stated error budget. The exponential Taylor remainder is bounded uniformly by A^(-73) using a positive term in exp(q a). Absolute coefficient sums cover either sign of the shell polynomial and the rounding error. Three cumulative sums implement the nonnegative binomial multiplicity. The production integer Bernstein coefficients agree with independent `Fraction` calculations for representative cells, six Bernstein indices and ranks 1–4. I checked the denominator and normalizing factor 288*d_k in the source. This spot check does not establish positivity across all cells.

## Independent polynomial checks

`wick.py` expands the original four-coordinate Vandermonde square and contracts independent Gaussian moments, without using the submission's three-coordinate Hermite expansion. Five frequencies, including (0,0,0,0), match `four.polynomial` exactly with normalization Z4=288. Exhaustive enumeration of lattice vectors for s=1..8 reproduces the orbit multiplicities for each frequency q. A separate original-coordinate Wick expansion reconstructs both sign cases in the two-free calculation and independently reproduces the coefficients' total rational margin 90657717935/297538935552 > 24/100. This validates the algebra of that sign certificate but is not independent of the Gaussian-moment identity itself. It does not prove orbit enumeration for every shell.

## Analytic checks

* At lines 23–58, the Hermitian variance-one normalization gives density exp(-sum lambda_i^2/2) Delta^2/288. The two-pin density factor 2 sqrt(pi/x), pinned distance 4Y and the weighted second moments 5/2 reproduce the stated lower estimate. The R3 dual lift covariance has determinant 3 and the stated minimal energy 4Y. The supplied exact endpoint checks passed.
* At lines 73–94, the Fejer expansion has the 3/32 coefficient from 12 ordered off-diagonal terms times 1/8 times 1/16. The potentially negative linear coefficient is bounded with R3. The exceptional-coordinate lower bound q>=2(L+1)^2/3 follows by Cauchy–Schwarz and the xq>=144 tail lies inside the claimed Gaussian bound. The direct/completion branch selections are consistent with the truncation.
* At lines 102–120, the wrong-entry assignments give 12 ordered two-free choices. The two scaled sign cases and their Gaussian exponents agree with direct substitution. I checked the moment domination argument structurally, and the independent corner polynomial calculation above checks the resulting finite algebra. It remains dependent on the written stochastic domination and does not enumerate the infinite discrete sums.
* At lines 124–166, partial transforms use free-group dimensions p1+p2-2 and covariance on V-perp. The Vandermonde vanishes for coincident dual coordinates, giving the stated minimum dual energy. The crossover separates the sign-dominated shells t<=Y from the exponentially bounded tail t>Y. The geometric spacing t(s+1)-t(s)>2pi on the latter and the constant inequalities in constants.py are consistent. I did not independently rederive every Poisson normalization and every endpoint inequality from first principles.
* At lines 168–201, the Gaussian trace normalization gives 15 real traceless dimensions and ||Lambda||^2=2K^2+1/2. The shifted ball's complementary cutoff has the correct overlap with completion. I checked the strip argument and contour error structure, but did not independently establish the full HCIZ and matrix-holomorphy results from foundational definitions.

## Baselines and scope

The locally saved problem page defines diagonal variance one, off-diagonal complex variance one and asks all M>=3. The displayed exponential character and four-mode quantities use the same scaling x=sigma^2. The locally saved main source already reports all M=3, k<=2 at arbitrary M, M=4 through k=10, M=5 through k=5 and eventual all-strength positivity at fixed M. Its companion already treats all four-mode ranks on x<=1/512 and x>=3. Thus the claimed new four-mode contribution is closure of the intermediate-strength and all-rank gap, conditional on the analytic argument and complete certificate being valid. The submission correctly presents the overall problem as open for remaining M>=5 cases. The saved paper states the same k(M+k-1) quadratic coefficient. The baseline comparison is limited to these supplied local sources and is not a priority or novelty search beyond them.

The full five-minute certificate is reserved for the parent session. No claim is made here that its published run has independently completed or that the distinct large-mode proof has been checked.
