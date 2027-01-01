# How many failed compositions can have a genuine probability advantage?

With confidence at least 95% under the joint design below, at least **11,117 of the 25,738 initially failed compositions** both succeed in the potential UniMat batch and have a higher probability of batch success under UniMat than AIRSS. At least **5,866** both succeed and have an advantage exceeding 10 percentage points. These are simultaneous lower counts, with no assignment to named compositions.

The [data and source](README.md) are the two published strata of Yang et al., Appendix 8. The unit is a 100-candidate batch, scored one if any relaxation converges. A comparison of observed overall rates alone cannot give these counts because differences between two random batches can arise even with identical success probabilities.

## Probability model

Fix the 57,655 compositions and both generator protocols before drawing outcomes. For each i, write Aᵢ and Bᵢ for binary AIRSS and potential UniMat outcomes, and dᵢ = P(Bᵢ = 1) − P(Aᵢ = 1). Allow arbitrary dependence within each pair, including common sources of difficulty, and arbitrary dependence among the 100 starts of a batch. Assume the pairs are independent across compositions, conditional on the fixed frame and protocols. This assumption could fail under shared batch outages or adaptive selection of compositions based on these same first-run outcomes. Treat the fitted generator as fixed. Assume the two published samples were uniform without replacement within their respective realized AIRSS strata, independently of potential outcomes conditional on the strata.

Define a recovery as Aᵢ = 0, Bᵢ = 1 and a loss as Aᵢ = 1, Bᵢ = 0. Let R(δ) count recoveries with dᵢ > δ. This estimand concerns the observed first experiment and potential outcomes for the full frame. Its confidence guarantee is over repetitions of both protocol draws and sampling. Only 466 UniMat outcomes were sampled. No extra AIRSS rerun is needed for this theorem.

## Two design bounds

Reuse the exact hypergeometric inversion in [the design calculation](README.md), allocating 1/60 to each one-sided error. Observing 231/309 in the failure stratum gives a lower bound L = 17,789 on recoveries. Observing 137/157 in the other stratum gives a lower bound of 25,686 retentions, hence an upper bound U = 31,917 − 25,686 = 6,231 on losses. Both are conditional on the first experiment and all potential successes. Their coverage therefore also holds unconditionally. In repetitions with an empty stratum use the trivial corresponding count. If a stratum is smaller than its planned sample, a census suffices.

## Uniform test for all advantage thresholds

Set Dᵢ = Bᵢ − Aᵢ, with mean dᵢ. Sort the fixed indices in nondecreasing order of dᵢ, breaking ties deterministically. This unobserved order is used only for the proof. For j = 1,2,… set t = 2⁻ʲ. Along this order define

    M₀ = 1,    Mₘ = ∏_{i ≤ m} (1 + t Dᵢ) / (1 + t dᵢ).

Each factor is positive with conditional expectation one given all previous pairs. Stop at the first m ≤ N where Mₘ ≥ 60 j(j+1), or at N if there is no crossing. The stopped expectation is one, since each increment before stopping has mean zero. Thus the probability of a crossing is at most 1/[60 j(j+1)]. Summing over j costs 1/60 because 1/[j(j+1)] telescopes. This pays for inspecting more than one rate, and the bound on all prefixes covers every δ simultaneously.

Take the prefix with dᵢ ≤ δ, 0 ≤ δ < 1. It contains at least L − R(δ) positive signs and at most U negatives. Its length is at most N − R(δ) because the R(δ) recoveries in question lie outside. Since 1+tδ ≥ 1, its product is at least

    F(R) = (1 + t)^(L−R) (1 − t)^U / (1 + tδ)^(N−R).

The ratio F(R+1)/F(R) = (1+tδ)/(1+t) is less than one. Consequently, if F(k) ≥ 60 j(j+1), then every R(δ) ≤ k would force a crossing. Except on the three error events of total probability at most 3/60, R(δ) exceeds k. This test gives a bound on how many actual first failures can have a genuine improvement even when first and second outcomes for a given composition are dependent.

## Calculations

At j = 5, t = 1/32 and the crossing level is 1,800. For each positive lower count r, the two exact programs verify F(r−1) ≥ 1,800 > F(r). The last row shows where this test loses the positive guarantee.

| Required probability gain, strictly above | Lower count of recoveries |
|---|---:|
| 0 percentage points | 11,117 |
| 5 | 8,630 |
| 10 | 5,866 |
| 15 | 2,777 |
| 18 | 743 |
| 19 | 31 |
| 20 | 0 |

[Primary code](effect.py) clears denominators and checks integer powers. [Independent code](effect_check.py) uses the alternate hypergeometric identity and bounds each logarithm by the positive series for 2 atanh((x−1)/(x+1)) with a geometric remainder. It also enumerates 256 joint outcomes at four thresholds, allowing dependence inside a pair. The concrete small example has crossing probability 205/1024 at threshold 2. [Complete captured output](check_output.txt)

Run `sh verification/retry/check.sh` in PC-1909 with Python 3.10+. The one-sided 95% statements in [the companion report](README.md) each have their own allocation. The simultaneous table here uses a separate 95% allocation across all seven rows. Equal core-hours and the first electronic or ionic failure require additional evidence.
