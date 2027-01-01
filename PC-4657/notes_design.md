# PC-4657 mechanism and experiment design notes

**Historical design memo, superseded:** this draft contains preliminary
formula and encoding errors and is preserved as a development record. The
current claims and derivations are in submission/solution.md; the current LP
interpretation is in results/terminal_lp_audit.md.

These notes are a design memo for the primary session. They are based on the official statement and the opened text of Folena et al., arXiv:2410.05784, especially Eq. (4), Eq. (5), Fig. 4, Appendix C (CALiPPSO), Appendix D (near-equivalence to VA-max), and Appendix H (basin-volume geometry). The proposed result is deliberately limited to claims that can be checked in a finite two-dimensional periodic calculation.

## 1. Exact two-dimensional baseline

Use a flat torus $T_L^2=[0,L)^2$ with a Poisson point process of obstacle centers at intensity $ho$ (or fixed $N$ iid points conditional on $N$). A point tracer has clearance

$$R(x)=min_i d_T(x,p_i),qquad hatphi=ho,pi R^2/2,$$

which is the $d=2$ convention of 2410.05784 (the code must state explicitly if it instead uses a hard obstacle radius or a tracer radius). Generate at least a $3	imes3$ periodic image of the obstacles, run a planar Delaunay triangulation, retain triangles whose unwrapped centroid belongs to the fundamental cell, and deduplicate periodic copies. Cocircular events have probability zero; if Qhull reports a tie, record the seed and use a deterministic perturbation only in a failure log. Check that the retained triangle areas sum to $L^2$ within a declared tolerance.

For a Delaunay triangle $s=(p_i,p_j,p_k)$, compute its circumcenter $c_s$ and circumradius $R_s$. In 2D it is stable exactly when $c_s$ lies in the closed interior of $s$ (equivalently the triangle is acute, up to a tolerance); otherwise it is unstable. The exact CALiPPSO map for the RLG is

1. locate the current point in a Delaunay simplex $s$;
2. move to $c_s$ using the minimum-image displacement;
3. repeat until the current circumcenter is in a stable triangle.

Because the map is constant on the interior of each simplex and boundaries have zero area, assign every triangle by iterating its centroid (or a second interior point as a check) and set

$$V_b=sum_{s:,F(s)=b} A_s,$$

where $b$ is the terminal stable triangle. This is the real 2D Delaunay CALiPPSO basin, not a Voronoi-cell or random-start approximation. Verify independently by uniform starts: terminal frequencies should agree with $V_b/L^2$ within multinomial confidence intervals. The number of directed steps, terminal radius, simplex count, total area, and periodic winding must be saved per triangle.

For a final-radius band $B_epsilon=[R_0-epsilon,R_0+epsilon]$ (or the equivalent $hatphi$ band), report two measures separately:

* state-uniform: each stable terminal triangle in the band gets weight $1/M_epsilon$;
* preparation/volume-weighted: terminal $b$ gets weight $V_b/sum_{b'in B_epsilon}V_{b'}$.

The first is the Edwards-style comparison of modes; the second is the probability of a uniform starting position under the fixed deterministic ascent. Never infer the first from a histogram of starts.

## 2. A positive-probability geometric separation at fixed density

A useful analytic mechanism is local and does not depend on a rare global tessellation. Fix a central acute triangle with circumradius $R$ and keep its three vertices in small disjoint discs. For clarity use an equilateral reference with side endpoints $(-a,0),(a,0)$ on one edge and third vertex $(0,sqrt3a)$, where $R=2a/sqrt3$ and $A_0=sqrt3a^2=3sqrt3R^2/4$. For a fourth obstacle $q=(0,-h)$ across the base, the adjacent triangle has

$$c_q=(0,(a^2-h^2)/(2h)),qquad A_q=ah.$$

For the open interval

$$a/sqrt3<h<a,$$

this adjacent triangle is obtuse at $q$, its circumcenter lies inside the central triangle, and (for the same interval) the central third vertex is outside the adjacent circumcircle. Thus the adjacent triangle is a valid Delaunay unstable simplex whose CALiPPSO image lies in the central stable simplex. Choosing $h$ in a compact subinterval (for example $0.70a<h<0.90a$) gives an open geometric event with $A_q/A_0=h/(sqrt3a)$ bounded away from zero. By placing analogous points across zero, one, two, or three central edges, and by placing all remaining obstacles in open exclusion regions so that their neighboring triangles are stable or flow away, one obtains two disjoint event families:

* $E_A$: all three neighbors are stable (or otherwise do not map to the central triangle), so the central basin has $V_A=A_0$ up to the small vertex-discs' tolerance;
* $E_B$: one specified obtuse neighbor maps to the central triangle, so $V_Bge A_0+A_q$; using several edges gives a larger controlled separation.

All inequalities (acute/obtuse, empty circumcircle, point-in-triangle, and non-intersection of exclusion discs) are strict. Therefore the configurations persist under small perturbations of every point. A Poisson process assigns positive probability to each event: if $U_j$ are disjoint placement discs and $U_0$ is an exclusion region, a direct lower bound for a prescribed occupancy pattern is of the form

$$Pr(E);ge;e^{-ho|U_0cup_jU_j|}prod_j (ho |U_j|),e^{-ho|U_j|}>0,$$

with the obvious multinomial analogue when conditioning on a fixed number of points. The construction fixes the central circumradius while changing the number/area of unstable descendants, so it is a mechanism for unequal basin volumes at the same final density rather than a density-mixture artifact. The implementation should verify the reference coordinates by exact Delaunay and CALiPPSO assignment before using the construction as evidence.

For an exact-radius statement use a regular conditional argument; numerically use the finite band $B_epsilon$. If, after shrinking the vertex and $h$ discs,

$$sup_{E_Acap B_epsilon}log V < inf_{E_Bcap B_epsilon}log V,qquad p_epsilon=Pr(E_Bmid B_epsilon)in(0,1),$$

then the elementary two-set variance bound gives

$$operatorname{Var}(log Vmid B_epsilon);ge;p_epsilon(1-p_epsilon),Delta_epsilon^2,quadDelta_epsilon=inf_{E_Bcap B_epsilon}log V-sup_{E_Acap B_epsilon}log V>0.$$

This is a rigorous positive lower bound for the conditional log-volume variance for every sufficiently small nonzero bandwidth. The measured variance must be shown versus $epsilon$, with the event counts and the interval bounds retained; do not claim a delta-function conditional variance from a finite histogram.

## 3. What to measure inside a single basin

For every terminal state, retain: total basin area, number of simplices, directed-tree depth, mean and maximum branching, simplex areas, minimum angle/aspect ratio, circumradius and radius margin on every directed edge, and the smallest nonzero slack at the terminal triangle. Decompose

$$log V_b=log A_{b,0}+log!left(1+sum_{s
e b}A_s/A_{b,0}ight)$$

so the contribution of the stable simplex, descendant count, and descendant shapes can be separated. Regress or stratify $log V_b$ on these quantities within a narrow radius band. Use paired analyses in one disorder realization (state-to-state variation) and across independent Poisson realizations (sample-to-sample variation), rather than pooling them. The bottleneck test is the correlation of $log V_b$ with the minimum radius increment and with the number of near-ties; a large simplex count alone is not a mechanism.

## 4. Interacting collective comparison

Use the same obstacle realization, torus, deterministic tie rules, initial radius, LP tolerances, final-density bandwidth, and random-start protocol for $n=1,2,4$ mobile particles. For equal mobile radii and configuration $X=(x_1,ldots,x_n)$, the true interacting free space contains both obstacle constraints and pair constraints

$$|x_a-p_i|ge R+r_o,qquad |x_a-x_b|ge 2R.$$

At each CALiPPSO step solve a joint linearized program in all $2n$ displacement coordinates and the common radius increment $delta R$. For every active or candidate pair use the tangent inequality

$$g_{uv}(X)+hat n_{uv}!cdot(Delta x_u-Delta x_v)-alpha_{uv}delta Rge0,$$

where $g_{uv}$ is the current squared-distance slack, $hat n_{uv}$ the current unit separation vector, and $alpha_{uv}=1$ for a mobile-obstacle contact and $2$ for a mobile-mobile contact (adapt consistently with the radius convention). Add a trust region, maximize $delta R$, update all particles together, and repeat until the LP has no positive increment and the active-contact rank is mechanically jammed. Store the full active-contact matrix, displacement eigenmodes, rank/nullity, pair-contact graph, and final density. A fixed lexicographic tie-break is part of the preparation rule.

This is a collective degree-of-freedom test: pair constraints couple coordinates and the optimizer can move several particles in a coordinated direction. The required decoupled control is obtained by running the identical joint LP with all mobile-mobile constraints removed (same obstacle disorder and starts), and by a second control made from independent one-particle solves only as a diagnostic. The interacting result must be reported even if the product control is informative; a product toy model alone cannot answer PC-4657.

For $n>1$, exact basin cells are unavailable in general. Estimate each terminal basin volume in the $2n$-dimensional initial configuration space by common low-discrepancy or independent uniform starts, with a separate pilot sample for state discovery. Report Wilson/Dirichlet intervals, the number of starts per disorder sample, and an unseen-state sensitivity analysis. Enumerate/hash terminal states by contact graph plus coordinates modulo translations; under a final-density band use

$$widehatmu_{m state}(f)=M^{-1}sum_b f_b,qquadwidehatmu_{m vol}(f)=sum_bwidehat V_b f_b/sum_bwidehat V_b.$$

The primary outcome is the within-band variance of $log widehat V_b$ under both measures, plotted versus $n$ and system size.

## 5. Testable collective mechanism

Near an isolated jammed state, the local basin volume can be summarized by free-slack widths and the Gram matrix $G_b$ of active contact normals. A useful diagnostic model is

$$log V_bsimeq C_n+sum_{k=1}^{2n}log w_{bk}-	frac12logdet(G_bG_b^	op)+	ext{higher-order terms},$$

where $w_{bk}$ are measured one-sided slack widths along an orthogonalized set of collective modes. This is a diagnostic decomposition, not an assumed theorem. Collective constraints can reduce state-to-state fluctuations when the determinant term is anti-correlated with the product of slack widths and when many modes self-average. Test this directly by measuring the three terms, their covariance, and the variance of $log V_b/n$; do not infer suppression merely from a narrower plotted histogram. The one-particle geometric lower bound above establishes a nonzero source of heterogeneity. A genuine collective effect is evidence that the interacting model changes the conditional variance relative to both the same-obstacle no-pair control and the finite-start uncertainty, with the change persisting as the radius bandwidth shrinks and the number of starts grows.

## 6. Verification and failure modes

* Repeat each disorder sample with independent starts and, separately, repeat the same starts with a second implementation of point-in-triangle and circumcenter calculations.
* Check that periodic triangle areas sum to $L^2$, every simplex reaches a terminal state, all terminal triangles are stable, and uniform-start frequencies match area weights.
* Use common disorder pairs for interacting/no-pair comparisons, plus independent disorder replicates for uncertainty.
* Repeat at several $L$ and obstacle counts at fixed $ho$; report finite-size trends and the number of image layers.
* Use several nonzero $epsilon$ bands and extrapolate only when counts remain adequate. Exact conditioning at a continuous radius is not observable.
* Save LP primal residuals, active-rank checks, tolerance, seeds, package versions, failed samples, and rerun commands. Numerical failure, missed tiny basins, and periodic-boundary artifacts must remain in the log.
* In 2D the Delaunay-basin identity is exact for CALiPPSO; do not silently generalize the Eq. (4) basin formula to $d>2$ VA-max, where the source explicitly notes an initial multi-direction discrepancy.

The strongest defensible contribution is therefore: an exact 2D CALiPPSO baseline plus a positive-probability, fixed-density geometric family with a conditional log-volume variance lower bound, followed by a same-preparation interacting multi-particle test that measures whether collective contact modes alter that bound in finite systems.
