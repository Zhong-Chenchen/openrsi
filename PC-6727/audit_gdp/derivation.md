# A fixed-parameter check and an integer-likelihood comparison for US GDP

The sample comprises the 381 matched 2013 US metropolitan areas. The response is GDP in millions of current dollars. Every released response is a positive integer, with minimum 1,875 and sum 15,079,920. The continuous calculations use the reported values as measurement points. The separate integer comparison below gives an explicit observation channel for counting measure. It also covers a comparison conditional on a common fixed total. The choice of units is essential for a multinomial token model. [Data provenance and reproduction](log.md) · [Computed values](results.json)

## Fixed-parameter audit

Condition throughout on all populations, labels and coordinates. Write $t_i=\log x_i-\overline{\log x}$, $m_i=c+\beta t_i$, $s=\exp(\text{log_scale})$. These $m_i$ are logs of arithmetic means. Use the chordal distance on the sphere of radius 6,371 km. Let $A$ be the directed one-nearest-neighbour adjacency plus its transpose, $D$ its degree matrix and $H=D^{-1/2}AD^{-1/2}$. For $0\le\rho,\lambda<1$ set

$$
 R=\rho K+(1-\rho)(I+\lambda H),\qquad B=sR^{1/2},
$$

using the symmetric positive root. The exponential kernel is $K_{ij}=e^{-a d_{ij}}$ with $a=1/\text{range}$, and the Matérn kernel is $(1+a d_{ij})e^{-a d_{ij}}$ with $a=\sqrt 3/\text{range}$. Both are positive semidefinite. In three dimensions the radial Fourier integral of the exponential is $4\pi \int_0^\infty r e^{-ar}\sin(wr)\,dr/w=8\pi a/(a^2+w^2)^2$, using the imaginary part of $1/(a-iw)^2$. Applying $1-a\partial_a$ gives $32\pi a^3/(a^2+w^2)^3$ for the second kernel. Nonnegative Fourier densities give positive semidefinite Gram matrices by integrating squared finite sums of complex exponentials, including on the sphere. The inequality $2|z_i z_j|\le z_i^2+z_j^2$ on edges gives $-I\preceq H\preceq I$. Consequently

$$
 \sigma_{\min}(B)\ge s\sqrt{(1-\rho)(1-\lambda)},\qquad \|B\|_F=s\sqrt n,
$$

since $R$ has unit diagonal. The graph keeps both directions of a mutual pair. The root is part of the model because the innovations are non-Gaussian.

Each first-listed state group $g$ has $G_g\sim\operatorname{Bernoulli}(p)$. Each city has $J_j\sim\operatorname{Bernoulli}(q)$. All bits are independent. Conditional on these bits the city shocks are independent with

$$
 U_j\mid G,J\sim N(\delta J_j,r^{2G_{g(j)}}+vJ_j),\qquad
 \log Y=m-\psi+BU.
$$

Here $r\ge1$, $v\ge0$. The center correction is $\psi_i=\log E\exp((BU)_i)$. Set $V_{ig}=\sum_{j\in g} B_{ij}^2$ and $h_q(w)=\log(1-q+qe^w)$. Integrating the bits gives

$$
 \psi_i=\frac{s^2}{2}+\sum_g h_p((r^2-1)V_{ig}/2)
      +\sum_j h_q(\delta B_{ij}+v B_{ij}^2/2).
$$

This identity gives $E[Y_i]=e^{m_i}=\alpha x_i^\beta$ with $\alpha=e^{c-\beta\overline{\log x}}$. The computation checks it by a second route, multiplying each state's local Gaussian moment generating functions before averaging the two regional cases. The largest relative error over the four parameter vectors is $2.50\times10^{-14}$ or less. Region sharing affects higher moments even when the shocks have zero covariance. In particular, for distinct same-state shocks, $\operatorname{Cov}((U_i-q\delta)^2,(U_j-q\delta)^2)=p(1-p)(r^2-1)^2$. Independent local shocks give a common conditional mean $q\delta$ after integrating the local bits. Thus

$$
 \operatorname{Cov}(\log Y)=s^2[1+p(r^2-1)+qv+q(1-q)\delta^2]R.
$$

The two free fits have mean implied nearest-neighbour log correlations 0.52217 and 0.58586. The corresponding all-pairs means are 0.08676 and 0.19158. These describe fitted dependence. Geographic accuracy still depends on the released location proxies and first-state grouping.

For $u=B^{-1}(\log y-m+\psi)$, let $f_h$ be the city density for $G=h$ after taking the $(1-q,q)$ mixture over the two local cases, and let $F_h$ be its CDF. The exact log density with respect to the original continuous measurement is

$$
 \ell(y)=\sum_g \log\left[(1-p)\prod_{j\in g} f_0(u_j)+p\prod_{j\in g}f_1(u_j)\right]
 -\log\det B-\sum_i\log y_i.
$$

The Schur matrix square root, linear solve, direct density products and log determinant independently reproduce all four reported log likelihoods to $9.10\times10^{-13}$. For a deterministic order, the two unnormalized conditional probabilities before visiting city $j$ equal $(1-p,p)$ times the earlier within-group density products. Normalize and apply the weighted CDF to $u_j$. Standard normal quantiles of these sequential PITs are independent standard normals at fixed true parameters, by successive conditioning on earlier shocks. This is a PIT of the transformed shocks. A symmetric spatial inverse mixes all the observed cities, so these are unsuitable for a claim about sequential prediction from earlier responses alone.

The product of predictive densities recovers the integrated density for all five tested orders. The K3 statistic uses normaltest plus $(n-3)\arctan^2(r_s)/1.06$ for the population rank correlation, with the nominal chi-square tail on three degrees of freedom. The independent check also recomputes signed and squared directed $k$-nearest-neighbour Moran statistics for $k=1,4,8,16$. The largest discrepancy over the existing eight free-fit order rows and all checked fields is below $2.93\times10^{-11}$. The extra increasing FIPS order yields K3 nominal probabilities 0.18950 and 0.18787. Across the five orders, $\beta=1$ gives nominal probabilities at most $2.91\times10^{-13}$. [Diagnostic values](checks.csv) · [Appendices E and F](https://arxiv.org/pdf/1604.02872) · [Original rank implementation](https://github.com/edugalt/scaling/blob/6118c7f68e4794697304f7276b80e3e40dc2623c/analysis.py)

## A uniform bound for the person model on integer data

Let $x_i$ be positive integer populations and $y_i$ positive integer counts. Let $T=\sum_i y_i$ and $S(z)=\sum_i z_i \log x_i$. The fixed-total law has probabilities proportional to $x_i^b$ and count-vector probabilities $P_b$. For any two positive vectors $z_-,z_+$ of the same total with $S(z_-)\le S(y)\le S(z_+)$, choose a split $b_*$, using $z_-$ for $b\le b_*$ and $z_+$ otherwise. For any conditioning event $C$ containing all three vectors,

$$
 \log P_b(y\mid C)\le \log\frac{P_b(y)}{P_b(z)}
 =b[S(y)-S(z)]+\sum_i\log(z_i!/y_i!)
 \le b_*[S(y)-S(z)]+\sum_i\log(z_i!/y_i!).
$$

This bound holds simultaneously for all real $b$, including when $C$ requires every cell to be positive. The witnesses are alternative tables used for a likelihood inequality. They carry no empirical interpretation. The two tables in [witnesses.csv](witnesses.csv) are indexed by BEA metropolitan code. Generate each by assigning one count per city, allocating the remaining $T-n$ proportionally to $x_i^{1.11}$ or $x_i^{1.13}$, flooring and adding the remaining units to the largest fractional parts. Only the verified counts, totals and slope signs are required. The witness proposal uses floating point, while the certificate checks the resulting integers.

Use $b_*=1.12$ exactly. Integrating $\log u$ gives, for integer $m\ge1$,

$$m\log m-m+1\le\log m!\le m\log m-m+1+\log m.$$

The terms linear in the totals cancel. The implementation encloses each logarithm by the adjacent decimals around a correctly rounded 48-digit Decimal result. All subsequent interval endpoint operations for the certificate are exact rational arithmetic. The two slope intervals are $[329387,329388]$ and $[-264963,-264962]$. The upper bounds on the log ratios are $-369834$ and $-369875$, respectively. Hence $\sup_b \log P_b(y\mid C)\le -369834$, giving a BIC lower bound of 739668 even if the penalty is discarded. An independent floating-point log-gamma check gives endpoint log ratios $-373468.46$ and $-373502.28$. The latter numbers are checks on conservativeness.

## The fitted spatial law on the same counting measure

Given a positive real response $Y_i$, round independently to one of the two adjacent integers with probability of rounding up equal to the fractional part. This observation law preserves the arithmetic mean and all across-city covariances by conditional expectation and conditional independence. For any positive integer vector $y$ its probability equals

$$Q(y)=\int f(w)\prod_i (1-|w_i-y_i|)_+\,dw.$$

GDP is recorded in integer millions in these files. This randomized channel is an explicit auxiliary observation model. The release does not specify such a mechanism. Ordinary nearest-integer rounding is also covered by the unit-box bound below. Conditioning $Q$ on a fixed total or on all positive cells can only raise the probability of this $y$. Mean preservation refers to the unconditioned rounding law. The integer comparison uses the same counting measure for both laws, optionally restricted to the same total and positive cells.

### Numerical local bound

For $|w_i-y_i|\le h<\min_i y_i$, put $a_i=-\log(1-h/y_i)$ and $L=\|a\|_2/[s\sqrt{(1-\rho)(1-\lambda)}]$. Then the innovation perturbation has norm at most $L$. Every latent normal component has variances at least one and a mean vector with norm at most $|\delta|\sqrt n$. Expanding its quadratic form gives the same log-density loss bound for every component and hence for the mixture, including the response Jacobian,

$$D(h)=\sum_i a_i+L(\|u\|_2+|\delta|\sqrt n)+L^2/2.$$

For ordinary rounding the box with $h=1/2$ has volume one. The numerical losses are 1.15934 and 1.20321. For unbiased rounding use $h=1$ because the product of triangular weights integrates to one. The numerical losses are 2.31904 and 2.40680. Thus evaluating the 11-parameter candidates gives integer BIC upper estimates 7240.49 and 7241.06. These local numerical bounds use floating-point matrix calculations. The following coarser comparison avoids those calculations.

### Matrix-independent certificate

Work on the unit box with $h=1/2$. Its triangular weights are at least $2^{-n}$ jointly. The function $h_q$ has first derivative in $[0,1]$, $h'_q(0)=q$ and second derivative at most $1/4$. By Taylor's formula and Jensen's inequality,

$$0\le\psi_i-q\delta(B\mathbf 1)_i\le s^2[(r^2+v)/2+\delta^2/8].$$

Use the Frobenius norm bound to get

$$\|\psi\|_2 \le q|\delta|ns+\sqrt n\,s^2[(r^2+v)/2+\delta^2/8]=M.$$

The code encloses the exact serialized decimal parameters and all logarithms of design values and box endpoints. It obtains $\|\log w-m\|_2\le A=6$ on the box for each free fit. The low-regime, no-jump component has probability $(1-p)^{g}(1-q)^n\ge 2^{-g-n}$ with $g=51$. In that component $U$ is an independent standard normal vector. Hadamard's inequality gives $\det B\le s^n\le1$. Using $\log 2<1$ and $\frac12\log(2\pi)<1$ yields

$$
 \log f(w)\ge -g-2n-\sum_i\log(y_i+1/2)
 -\frac{(A+M)^2}{2s^2(1-\rho)(1-\lambda)}.
$$

Integrate on that unit-volume box, subtracting a further $n$ for the triangular weights. The calculation uses outward interval bounds for $\exp$ and $\log$, exact rational endpoints and integer upper bounds for square roots. It applies to the stored decimal candidates under the homogeneous model, with $s<1$, $p,q\le 1/2$, $r\ge1$, $v\ge0$ and $0\le\rho,\lambda<1$. It does not require uniqueness of any fitted parameters.

| Quantity | Matérn | Exponential |
|---|---:|---:|
| Lower bound on log unit-box probability | −44292 | −52714 |
| Lower bound on log unbiased-integer probability | −44673 | −53095 |
| Upper bound on minimized integer BIC, using $11\log 381<66$ | 89412 | 106256 |
| Lower bound for the person BIC, any real exponent | 739668 | 739668 |

Both candidate upper bounds use the likelihood at a feasible parameter vector. Maximization under the integer observation model can only improve them. The person bound also applies to the original, unconditioned-on-positivity multinomial with fixed total. This comparison concerns the integer person law. The four continuous baselines are assessed on the continuous likelihood scale. A different GDP unit, noninteger responses, another token-allocation law, or a different conditioning event requires a separate check. [Reusable bounds](count_bound.py) · [Independent implementation](reproduce.py)

## Scope of the evidence

The reported BIC gains of 148.64 and 149.44 against $\beta=1$ are fixed-family numerical comparisons. Both constrained fits put the jump probability at the allowed upper endpoint $q=1/2$. An expanded jump range is a sensitivity test for that assumption. A regular interior asymptotic Bayes-factor interpretation needs further justification. The audit recomputes the saved fit values, with no claim of global optimality. The principal K3 calculation is the Appendix E statistic applied to independent-normal pivots under fixed true parameters. Model searching and fitting affect calibration. The exploratory squared-rank correlations with population range from −0.117 to −0.0987, and the main Matérn ascending-order squared I16 permutation result is 0.046. These motivate scale and refitted joint diagnostics. The audit recomputes the observed Moran values and leaves the permutation and refit runs to the main study.
