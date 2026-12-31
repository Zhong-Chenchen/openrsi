# A lag-order diagnostic for the stochastic cubic

## A population restriction independent of calibration

At a fixed forcing consider a time-homogeneous scalar Itô diffusion on the real line with zero stationary current, invariant density $\pi$, and a reversible realization with natural boundaries. This includes the confining cubic with nonzero additive white state noise. Additive white forcing entering the drift linearly gives the same diffusion after rescaling. Stop-on-escape conditioning, time-dependent forcing and colored noise change the problem.

For a drift $b$ and constant diffusion coefficient $\sigma$, the stationary density of the cubic is proportional to $\exp(2\int^x b(y)\,dy/\sigma^2)$. The negative leading cubic coefficient ensures integrability and zero current. The generator is $Lf=(\sigma^2/2)\pi^{-1}(\pi f')'$. Integration by parts gives its symmetric nonpositive form in $L^2(\pi)$. The stationary Markov semigroup is self-adjoint and contractive. For any centered square-integrable observable $f$, its lag covariance satisfies
$$
C(h)=\langle f,P_h f\rangle_\pi=\|P_{h/2}f\|_2^2,\qquad
0\le C(5)\le C(2).
$$
Contractivity follows by conditional Jensen and invariance of $\pi$. For annual means the argument requires one more step. The spectral theorem gives $C(h)=\int_0^\infty e^{-\lambda h}\,d\nu(\lambda)$ for $h\ge0$, with $\nu$ a nonnegative finite measure. For $Y_t=\int_0^1 f(X_{t+u})\,du$ and integer $h\ge1$,
$$C_Y(h)=\int_0^\infty e^{-\lambda h} A(\lambda)\,d\nu(\lambda),\quad
A(\lambda)=\left(\int_0^1 e^{\lambda u}du\right)\left(\int_0^1 e^{-\lambda v}dv\right)\ge0.$$
Thus $0\le C_Y(5)\le C_Y(2)$ even though the annual-average sequence need not be Markov. The nonzero-lag integrals are finite by the original covariance bound. Independent year-to-year measurement errors also leave nonzero lags unchanged; correlated errors need not. Numerical quadrature for three spectral rates independently checks the averaging formula in [audit_tail.py](../src/audit_tail.py).

A mean-free statistic for annual transports $Y$ is
$$
D=\frac12 E[(Y_{t+2}-Y_t)^2-(Y_{t+5}-Y_t)^2]=C(5)-C(2)\le0.
$$
Both contributions use the same start years. This test uses no fitted drift, detrending, normalization by an estimated variance, or critical forcing. It addresses the shape of the fluctuation process, independently of the alarm rule. For a deterministic linear drift added to a stationary signal the extra term is $-21b^2/2$ for annual slope $b$.

## Application to three CESM branches

The two lags originate in the model's ramp analysis. The test here uses separate constant-forcing continuations of that same parent experiment, selected by the equilibrium classification in [van Westen et al. (2025), §3.1 and Fig. 2](https://esd.copernicus.org/articles/16/2063/2025/esd-16-2063-2025.html). Only the trajectories seeded directly from the quasi-equilibrium state are used. The stable high branches have fixed freshwater forcing 0.18, 0.45 and 0.465 Sv. The direct branches at 0.48, 0.495 and 0.51 Sv collapse, so they do not estimate a stationary high-state contrast. See the input blob IDs in [the calculation](../src/reversibility.py).

The final 300 annual values give 295 paired contrasts in each branch. Estimates in $\mathrm{Sv}^2$ are 0.08647, 0.12283 and 0.04108. Their unweighted mean is 0.08346. Circular block resampling of the paired contrasts within each branch separately, then averaging the three means, gives a 95% percentile interval of [0.03719, 0.13464] for blocks of 20 years. The interval for the third branch alone includes zero. All 16 combinations of tail lengths 200, 300, 400 and 500 with block lengths 10, 20, 50 and 100 have positive lower limits for the equal-branch average. The block bootstrap uses seed 9921007 and 9,999 draws for each specification. An independent indexed-block implementation reproduces the point estimates and gives a 300-year, block-20 interval [0.03648, 0.13404] with seed 99212027.

**A material sensitivity:** the final 100 years have branch contrasts +0.01130, −0.02123 and +0.13476 Sv² and equal-branch mean +0.04161 Sv². Circular percentile intervals for block lengths 5, 10, 20, 25 and 50 are respectively [−0.02403, 0.11168], [−0.01470, 0.10084], [−0.00266, 0.08742], [0.00058, 0.08278] and [0.00891, 0.07400]. The latter choices have very few effective blocks. Thus the most settled short tails alone do not establish a positive population contrast; the 300-year evidence is sensitive to the chosen time span and bootstrap assumptions. Run `python -B src/reversibility.py` and `python -B src/audit_tail.py`; see [all estimates](../results/reversibility.json), [tail audit](../results/tail-audit.json) and their full outputs.

A positive contrast in the population would preclude matching these two covariances by any stationary scalar white-noise cubic, even after recalibration. The observed positive contrasts are finite-record evidence conditional on equilibration, on weak enough residual dependence for block resampling, and on treating the separated branch tails independently in the resampling. The three trajectories descend from one model experiment. In particular the result does not establish the stationary distribution of CESM, rule out colored forcing with hidden memory, or estimate comparative alarm skill. The full-span tails can include adjustment transients. The large-block, short-record checks have few effective blocks.
