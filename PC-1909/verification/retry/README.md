# Changing the start generator versus another 100 AIRSS starts

The unit throughout is a composition. A batch succeeds when at least one of its 100 proposed structures converges in DFT. This endpoint counts neither the number of individual converged structures nor the core-hours spent. The [Cheon analysis](../corehour_budget/derivation.md) covers a separate archive with core-hour information.

The [simultaneous effect bound](effect.md) uses the two observed strata to count potential recoveries that also have a genuine batch-probability advantage. It requires a fixed frame and independent pairs across compositions, and allows arbitrary within-pair dependence.

## Observations and baseline

Yang et al. describe conditional generation and the batch endpoint in Section 3.3, DFT settings in Appendix 7 and the sampling counts in Appendix 8 (p. 18). We used v2, PDF SHA-256 `9d00cff7306a4862e068612f801af95417833c80282ce555425496ea425c1224`. The paper reports that compositions were randomly sampled. The probability model below makes the sampling and rerun assumptions precise. [Scalable Diffusion for Materials Generation](https://arxiv.org/pdf/2311.09235v2)

| First AIRSS result | Population | Sample | UniMat successes | Sample rate |
|---|---:|---:|---:|---:|
| Zero converged | 25,738 | 309 | 231 | 74.76% |
| At least one converged | 31,917 | 157 | 137 | 87.26% |

The original rates reproduce as 31,917 / 57,655 = 0.553586 for AIRSS and (25,738 × 231/309 + 31,917 × 137/157) / 57,655 = 0.816792 for UniMat. Directly pooling the two samples would overweight the failure stratum.

## Two finite-population inferences

Fix the realized first AIRSS outcome and a potential 100-start UniMat outcome for each composition. Potential outcomes can be random if their realization is independent of which compositions are sampled within each stratum. Assume a simple random sample without replacement in each stratum. Any dependence among the fixed potential outcomes is allowed.

For population size N, K successes and sample size n, the probability of at least x successes is

    T(K) = sum_{j=x}^n C(K,j) C(N-K,n-j) / C(N,n).

The sum is nondecreasing in K by coupling sets of successful items by inclusion. The first K with T(K) ≥ 1/40 is a one-sided 97.5% lower confidence bound. Indeed, excluding the true K requires observing a count whose upper-tail probability under that K is below 1/40. Apply the same calculation to failures to obtain an upper bound on successes.

* In the previously failed group the lower bound is 17,904 successes. Applying the inversion to 78 failures gives a lower bound of 5,283 failures, hence an upper bound of 20,455 successes. In the previously successful group the success lower bound is 25,862.
* **Residual difficulty after changing starts.** The first-success stratum exceeds the zero-success stratum in potential UniMat success rate by at least 25,862/31,917 − 20,455/25,738 = 0.01554989… with at least 95% coverage. The initial outcome remains informative even with a different generator. The groups can differ in chemistry and cell sizes. Membership in the first group requires just one clean success.
* **Overall success.** Combining the two lower bounds gives at least 43,766 potential UniMat successes out of 57,655 (75.91%), or a net gain of at least 11,849 over the realized first AIRSS result, with at least 95% coverage.

Each conclusion uses a union bound on two one-sided errors. Neither relies on the next section's AIRSS model.

## Counterfactual of one fresh AIRSS batch

For each composition i fix pᵢ, the probability that a batch of 100 AIRSS starts succeeds. It may differ arbitrarily across compositions. Assume two fresh batches have independent outcomes conditional on these fixed composition and protocol parameters, and the outcome pairs are independent across compositions. Independence between the 100 individual starts within one batch is unnecessary.

Let Yᵢ indicate first-batch failure followed by second-batch success. Under a stationary protocol

    P(Yᵢ = 1) = (1 − pᵢ) pᵢ ≤ 1/4.

This is a joint probability on the original population. The conditional probability of a rescue given a first failure can be far higher. First define a potential retry for **all 57,655 compositions**. Only those which first failed contribute to R = ΣYᵢ. By representing each Yᵢ as a threshold on a separate uniform random variable, R is stochastically bounded above by Binomial(57,655, 1/4). This avoids conditioning the binomial comparison on the selected failure group.

For a sensitivity calculation, let the second success probability be at most min(1, pᵢ + δ) for a fixed 0 ≤ δ ≤ 1. The joint chance is then at most (1 − pᵢ)(pᵢ + δ) ≤ (1 + δ)²/4 by completing the square. The following are the smallest integer upper bounds u with binomial probability above u at most 1/40.

| Permitted improvement δ in AIRSS success probability | Event bound | Retry upper u | UniMat minus retry, lower | Gain per 25,738 failures |
|---|---:|---:|---:|---:|
| 0 | 1/4 | 14,618 | 3,286 | 12.767 percentage points |
| 0.10 | 121/400 | 17,657 | 247 | 0.959 percentage points |

For each row, the lower bound 17,904 for UniMat has failure probability at most 1/40 conditionally on the first batch and the potential UniMat outcomes, and hence also unconditionally. The retry upper bound fails with probability at most 1/40 over the paired AIRSS experiments. The union bound gives at least 95% coverage of the difference under that row's model. The difference is a net count. No particular recovered composition is identified by this calculation.

These are separate 95% statements. Coverage for the retry comparison refers to repetitions of the whole design, including the first AIRSS outcomes and the sampling rule. If the sample size depends on the first outcome, apply the inversion with the realized sample size. In any repetition with too few failures to draw the planned sample, a census or a trivial lower bound of zero suffices. The retry upper bound has no conditional guarantee given the realized failure set. No retry outcomes were observed.

## Dependence counterexample

Draw a uniform permutation of all 57,655 compositions. Declare the first 25,738 to fail on run one and the next 25,738 to fail on run two. Both runs have exactly the same marginal distribution, even at the level of the whole set, yet all failed compositions recover upon retry. This example violates independence. It shows why the design-based comparisons and the model-based comparison have different scopes. Coordinated changes to an AIRSS initialization grid, shared job failures or correlated restarts would require separate treatment.

The observed statistics favor a role for the starting distribution under the stated model and show persistent composition-level heterogeneity after the switch. Aggregate endpoints cannot locate the first failed electronic or ionic update. For that diagnosis one needs per-start logs and structures.

## Reproduction and independent verification

Run `sh verification/retry/check.sh` from the PC-1909 root with Python 3.10+ and the standard library. All eight stratum counts and population totals are given above or determined by subtraction. [Primary implementation](retry.py) · [Independent check](check.py) · [Complete output](check_output.txt)

The first program uses integer combinations and an ascending binomial recurrence with a common denominator. The second recomputes the two sides of each endpoint by assigning K successes to a fixed sample of n positions using C(n,j) C(N−n,K−j) / C(N,K). It evaluates the binomial upper tail directly, bounding the omitted remainder by a geometric series because successive mass ratios decrease. It also verifies a looser Hoeffding bound, exp(−2(14,740 − 57,655/4)²/57,655) < 0.025. Even that bound gives a net lower count of 3,165 under stationarity.
