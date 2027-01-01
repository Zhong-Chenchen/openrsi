# Paired mass comparison and finite-sample sign thresholds

## Which quantities can be compared?

Use the 41-object sample in [Cao et al., Table I and the scatter figure](https://arxiv.org/abs/2412.19665). For a lag line and a luminosity tracer let y be log10 rest-frame lag, c the log10 luminosity, and x the log10 Eddington ratio. All logs are in dex. Fit y on an intercept, c and x. Subtracting any affine radius–luminosity fit in c from y leaves the coefficient on x unchanged. This puts the two mass methods on the same controlled scale. The paper's unadjusted Spearman coefficients serve as a separate recovery check.

The original source archive contains Fig/edd.pdf. Recover all 164 marker centres from the four vector paths using the respective axis origins and extents. For each table row predict the four ordinates from its printed luminosities, lags and the four published flat-model intercept/slope pairs (2.336,0.571), (1.601,0.543), (2.184,0.616), (1.408,0.584). Match by the smallest maximum absolute ordinate difference. Every nearest neighbour is unique, the assignment uses every plotted identity once and agrees with table order. The worst discrepancy is 0.029061 dex and the minimum margin to the next closest candidate is 0.014106 dex. The match uses neither x nor the host dispersion. Recovered rank correlations are −0.095296, −0.181533, −0.283449 and −0.393380, reproducing the four published values at their reported precision. The plotted x values agree within each row of panels. The two rows differ by up to 0.007347 dex. Use the appropriate panel for each comparison. Treat recovered x as a plotted measurement with limited precision.

The mass proxy uses 28 distinct host dispersions, 14 from Winkel et al., 7 additional names in Grier et al. and 7 from the machine-readable Shen et al. catalogue. See [the source cross-match](../source_audit.md). Use the quiescent scaling in Winkel et al. Table 5(i) and the paper's luminosity conversion,

    log Mσ = 8.53 + 4.53 log(σ / 200 km s⁻¹)
    xσ = log L5100 + log(9.26 / 1.26e38) − log Mσ.

The mass is in solar units. Velocity dispersion is independent of the lag construction. The calibration, aperture and stellar population can introduce scatter or bias. We estimate a proxy association. The comparison includes no newly measured dynamical black hole masses.

## Paired decomposition

| Lag / control | RM41 | RM28 | σ28 | Sample change | Mass change | 95% resampled mass change |
|---|---:|---:|---:|---:|---:|---:|
| Hα / Hα | −0.11258 | −0.10339 | −0.12895 | +0.00919 | −0.02556 | [−0.18404, +0.09945] |
| Hα / 5100 | −0.17895 | −0.16079 | −0.15829 | +0.01817 | +0.00250 | [−0.18021, +0.16027] |
| Hβ / Hα | −0.20962 | −0.18954 | −0.11020 | +0.02008 | +0.07934 | [−0.18192, +0.35775] |
| Hβ / 5100 | −0.28664 | −0.25802 | −0.14104 | +0.02862 | +0.11698 | [−0.14747, +0.44177] |

The fourth numeric column subtracts RM41 from RM28. The fifth subtracts RM28 from σ28. For a descriptive paired bootstrap resample the 28 matched and 13 unmatched identities separately with replacement and re-use the matched draws for both mass estimates. Use 10,000 draws, seed 581601, with the same identities across panels. Percentiles 2.5, 50 and 97.5 for both steps and their sum are in [the numerical output](../results/paired_masses.json). All step intervals include zero. Separate 2,000-draw runs in [analysis.json](../results/analysis.json) perturb the lag, flux, stellar dispersion and 0.34 dex mass calibration scatter using the conventions in [the baseline derivation](../derivation.md). Their joint source and measurement 16–84% ranges include zero in all four cases.

| Subset | Hα / Hα | Hα / 5100 | Hβ / Hα | Hβ / 5100 |
|---|---:|---:|---:|---:|
| 14 Winkel IFU only | −.224 / −.267 | −.298 / −.283 | −.178 / −.261 | −.274 / −.317 |
| 21 excluding SDSS | −.096 / −.179 | −.180 / −.255 | −.151 / −.235 | −.249 / −.326 |
| 25 excluding three SDSS warnings | −.087 / −.166 | −.141 / −.197 | −.129 / −.218 | −.192 / −.255 |
| All 28 | −.103 / −.129 | −.161 / −.158 | −.190 / −.110 | −.258 / −.141 |

Each cell is RM / stellar. In both Hβ panels removing the three flagged objects reverses the direction of the mass change. Using the four alternative bulge aperture values in the full match gives stellar slopes −.110, −.135, −.088 and −.115. The negative point estimates survive several conditional checks. Attribution of the Hβ weakening to self-correlation is sensitive to the stellar measurement subset.

## Shared errors

In the covariance of (c,x,y), subtract M diag(mean variances) Mᵀ. The columns of M map errors in Hα flux, continuum flux, Hα lag, Hβ lag and stellar log mass into the three variables. The control selects the relevant flux, y selects its lag and xσ uses continuum minus stellar mass. For xRM the sensitivity model uses continuum minus h times the Hβ lag, with h = 0, 1/2, 1. Each model uses one common continuum error wherever it enters. Noise scales are the printed log-flux errors, mean first-order propagated upper/lower log-lag errors and 4.53 δσ/(σ ln 10). Distance errors, intrinsic mass scatter and unknown line-width covariances are held outside this moment correction. Conditional on independent, mean-zero primitive errors the average error covariance is the expected contribution to the unbiased sample covariance.

With only the flux columns active, the RM / stellar slopes are −.1042 / −.1308, −.1595 / −.1569, −.1907 / −.1120 and −.2567 / −.1394. Turning on all five columns gives stellar slopes −.1535 and −.1860 for Hα. For Hβ the inferred covariance fails positive definiteness (minimum eigenvalues −.0238 and −.0133 for the stellar model). For example the 1.0 day Hβ lag of SDSS J142135.90+523138.9 has upper and lower errors of 3.8 and 4.2 days. Linear propagation is unreliable there. The code returns null for those inadmissible fits. These calculations assume noise scales and a fixed selection pattern. The original line-width covariance and individual lag reuse in the mass compilation remain unresolved.

## How much case selection can change the sign?

On the 28 observed identities let every case have an arbitrary positive weight, with max/min ≤ Γ. This can describe relative inverse selection weights on the observed support. The thresholds below also apply to any reweighting in the same box, without assigning probabilities to unobserved objects. Use central measurements. Each entry is the first ratio allowing a nonnegative controlled slope for that column.

| Lag / control | RM | stellar |
|---|---:|---:|
| Hα / Hα | 1.86364 | 2.38047 |
| Hα / 5100 | 2.47822 | 2.65873 |
| Hβ / Hα | 4.29243 | 1.89751 |
| Hβ / 5100 | 5.56919 | 2.11040 |

At Γ=2 the RM Hβ / Hα slope keeps its negative sign for every allowed weight vector. The stellar slope for that panel can reverse. In the Hα / Hα panel the opposite holds. Selection fragility therefore depends on both the mass and the lag choice. Each threshold allows its own choice of weights.

Proof of the finite reduction. Write Z=[1,c], X=[Z,x], Y=[Z,y], W=diag(w). By weighted least squares and Cramer's rule the slope is det(XᵀWY)/det(XᵀWX). The denominator is strictly positive for all positive weights by the rank test. Each determinant is multi-affine by Cauchy–Binet, so extrema in each coordinate with the rest fixed occur at endpoints. Normalize the weight box to [1,Γ]. A sign reversal exists iff some corner has nonnegative numerator.

To speed up the search, maximize F(w)=det(XᵀWY)/det(ZᵀWZ), the weighted cross-product of x and y after projecting each on Z. This alternative denominator also stays positive. The maximum occurs at a vertex by the same argument. At any such maximizer ∂F/∂wᵢ equals the product of the two fitted residuals at i, since the derivative terms of each fitted line are orthogonal to the other residual. Hence positive products must receive Γ and negative products must receive 1. Zero products allow either. The possible residual signs are the separations of the points (cᵢ,xᵢ) and (cᵢ,yᵢ) by lines. Each closed sign cell in intercept/slope space has a vertex at a pair of boundary lines, since the distinct cᵢ exclude a line of recession in both directions. Enumerate every pair, branching on all boundary signs, and combine the two sign sets by agreement. Treating additional near-ties as free only enlarges the candidate list, whose elements are all admissible weights. Fewer than 115,000 candidates per fit suffice here. Feasibility is monotone in Γ because the boxes are nested.

Independent check. The second program extracts intersections of horizontal and vertical error bars with qpdf, reconstructs the luminosity distance by 48-point Gauss–Legendre quadrature, and solves the original three-column regressions. [The C++ enumerator](../src/all_vertices.cpp) checks each of 268,435,456 corners for each of eight lower endpoints via weighted centered products, without the line reduction. Weighted least squares checks a feasible upper witness. Allow 0.00001 in Γ for differences in extraction and rounding. The reduction is algebraic, the reported endpoints are numerical.

## What can 13 missing masses do together?

Keep the 28 proxies fixed. For each unmatched object set x to its mean plotted RM value across panels plus an unconstrained signed shift dᵢ satisfying |dᵢ|≤t. This is a sensitivity model for the missing entries. It supplies no estimated or preferred imputation. Let R contain the four rows of full-sample y residuals on Z, let x₀ combine fixed observations and chosen centres, and put b=R x₀ and M=R restricted to unmatched columns. The four partial-slope numerators are b+Md. Fitted denominator sums of squares are bounded below by the matched-sample minima 9.50044 and 8.94251 because adding rows cannot reduce the minimum sum of squares below the old minimum.

Individual flip radii are max(0,−bⱼ/‖Mⱼ‖₁), here 0.59361, 0.64173, 0.57914 and 0.62324 dex. To reverse all four together minimize t subject to b+Md≥0 and −t≤dᵢ≤t. A feasible vector in the output establishes the upper bound. For any nonnegative w,

    0 ≤ wᵀ(b+Md) ≤ wᵀb + t ‖wᵀM‖₁.

Weights (0.04859636, 0.95140364, 0, 0) give the matching lower bound, yielding **0.6423594 dex**. Using each row of panels separately as the centre gives 0.640931 and 0.643788 dex. Observed absolute offsets have median 0.53407 and maximum 1.35740 dex. Thus the critical radius cannot be assumed to enclose the missing objects. A radius below it rules out a simultaneous sign change under the stipulated completion model, while each single slope has its own threshold. The true population relationship and the original magnitudes of all error covariances remain open.
