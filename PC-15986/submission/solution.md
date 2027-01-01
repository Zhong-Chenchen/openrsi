# Conditional SST bounds, geometry proxies and held-out GDP

## Scope and result

The problem asks for independently measured `H`, encounter cross section `a0`, and characteristic travel length `ell`, and a held-out test of exponents and prefactors. We study the extra restriction imposed by connected individual paths, examine finite-scale road and taxi proxies and compare held-out metropolitan GDP under different mean models and block sizes. A matched-city encounter measurement and an absolute SST prefactor remain open.

Our contribution should not be confused with the original SST derivation, with the original paper's earlier US GDP comparison, or with [PC-6727 #16189](https://github.com/OpenRSI-Foundation/physics-commons/issues/16189), which already analyzed the same 381-metro data using a spatial probability model. [Prior-work review](prior_work.md) distinguishes these from the present calculations.

## 1. Original units, coefficients and missing inputs

Write `Y` for output per fixed time interval, `N` for a dimensionless population count, and `A_n` for the two-dimensional network area. Bettencourt's social-interaction relation is

\[
Y=G\frac{N^2}{A_n},\qquad G=\bar g\,a_0\ell .
\]

For `D=2`, the supplementary discussion defines `a0` as a **transverse length**, not a two-dimensional area. The swept interaction area is `a0*ell`; its dimensions are `L²`. With `[gbar]=[Y]`, `[G]=[Y] L²`. The main text informally calls `a0` an interaction area, making the supplementary definition essential for interpreting the product. A convention for whether interactions are directed, double-counted or counted once is also needed before assigning a numerical value to `gbar`. `ell` is a characteristic movement length per the same observation interval; it is not the network mesh spacing used below. [Bettencourt (2013), main text and supplementary discussion](https://www.colorado.edu/socialreactors/sites/default/files/attached-files/bettencourt_2013_science.pdf)

In the paper's hierarchical model let `s_*` be the smallest transverse network width, `lambda_blk` the network spacing parameter denoted by `l` in its Eq. (2), and `b > 1` the branching factor. For the asymptotic form,

\[
\alpha={2\over 2+H},\quad
\delta={H\over 2(2+H)},\quad
A_0={s_*\,a\over \lambda_{\rm blk}\,[1-b^{\alpha+\delta-1}]},\quad
Y_0={G\over A_0}.
\]

Here `[s_*]=[lambda_blk]=L`, `[a]=[A0]=L²`, and `[Y0]=[Y]`. Eq. (2)'s numerator includes `s_*`; this was checked against the original page image, since an automatic PDF text extraction dropped the factor. Measuring `H`, `a0` and `ell` alone therefore does not determine `A0` or `Y0`: `gbar`, transport costs, the geometric width/spacing ratio and branching are also needed.

The printed symbolic relation `a = (G/epsilon)^alpha` has `[epsilon]=[Y]/L` when `epsilon` denotes a cost per physical path length. For `H != 1`, the path-scaling ansatz additionally needs a reference length `xi` or an equivalent dimensional coefficient. If the exploration length is `xi^(1-H) A^(H/2)`, a dimensionally explicit form is

\[
a=\left({G\over \epsilon\,\xi^{1-H}}\right)^{2/(2+H)}.
\]

This yields `L²` and is invariant under a change from metres to kilometres. One may instead absorb `xi^(1-H)` into an effective cost coefficient with the appropriate units. This is a dimensional clarification of the model's coefficient; it does not invalidate its exponent algebra.

The missing prefactor inputs are structurally consequential. If `H`, `a0`, `ell`, `epsilon`, `s_*`, `lambda_blk`, `b` and `xi` are held fixed while `gbar` is multiplied by `c>0`, then `G` is multiplied by `c`, `A0` by `c^alpha`, and `Y0` by `c^(1-alpha)`. Thus geometry alone does not identify an absolute output level. Fitting `gbar` or `Y0` to the GDP being predicted would not be an independent prefactor prediction.

## 2. Bettencourt's upper bound and the added connected-path assumption

[Bettencourt (2013), Supplementary Text, p. 8](https://cdanfort.w3.uvm.edu/csc-reading-group/bettencourt-cities-science-supplement-2013.pdf#page=8) gives the planar upper bound `H ≤ 2`, hence `δ ≤ 1/4` and `β_Y = 1 + δ ≤ 5/4`. The same page discusses `H < 1` for spatially separate clusters. A chain of local interactions can keep the city connected even when the set explored by one person is disconnected.

We restrict the model to connected individual paths with at least two points and interpret the common `H` as their Hausdorff dimension. This excludes the separate-cluster regime. The additional restriction supplies the lower endpoint `7/6` in the following projection argument.

Let `S` be a connected non-singleton subset of the Euclidean plane, representing a path. Choose two different points in `S` and orthogonally project onto the line joining them. A Lipschitz map cannot increase Hausdorff dimension, and the projection of a connected set containing two distinct points contains an interval. Hence

\[
1=\dim_H(\text{interval})\leq \dim_H(S)=H\leq 2.
\]

For common `H`, the SST mapping `beta_Y=1+H/[2(2+H)]` is strictly increasing. Therefore

\[
\boxed{\frac{7}{6}\leq\beta_Y\leq\frac54}.
\]

The upper endpoint comes from Bettencourt. The lower endpoint requires the added connected-path assumption in this argument. For example, the separate-cluster model can allow `H=1/2`, which gives `β_Y=11/10` directly from the same mapping. The new analysis evaluates the conditional lower endpoint on the held-out population design and tests its sensitivity to finite depth, mean definition, spatial grouping and operational proxies. It is a statement about the common asymptotic exponent when the prefactor is independent of `N`. It need not bound an ordinary regression slope when `H` or `Y0` varies with population, when GDP does not obey the proposed output relation, when a finite-size correction changes with `N`, or when a log-mean slope is substituted for an arithmetic-mean exponent.

A nonconstant finite polygonal route has actual Hausdorff dimension exactly one: it is a finite union of line segments, and at least one segment is nondegenerate. A finite-window box-count regression or an across-route length-versus-displacement slope is a different estimand, even if it is numerically close to one.

## 3. The original finite hierarchy changes the effective slope

The original finite geometric sum must not be confused with its asymptotic constant prefactor. For `D=2`, `alpha+delta-1=-delta`. When `N=b^h` with integer `h`, Eq. (2) gives

\[
A_n=A_0N^{1-\delta}\left[1-(bN)^{-\delta}\right],\qquad
Y={G\over A_0}\,{N^{1+\delta}\over 1-(bN)^{-\delta}}.
\]

Thus, extending `h=log_b N` continuously for a sensitivity calculation,

\[
{d\log Y\over d\log N}=1+\delta-
 {\delta\,(bN)^{-\delta}\over 1-(bN)^{-\delta}} < 1+\delta.
\]

This population-dependent factor violates the constant-prefactor assumption of the preceding bound. Using **only the 91 held-out populations**, the log-OLS slope of this deterministic finite curve is 1.14803 for `H=1, b=2`; it is 1.15027 and 1.15279 for `b=4` and 10. At `H=2`, the corresponding range is 1.24170–1.24451. The `b` values are illustrative, not estimated from GDP. The model's actual discrete hierarchy applies at integer depth; continuous depth is an explicit interpolation. [Numerical output](../results/finite_tree.json) · [Direct finite-sum checks](../scripts/finite_tree.py)

## 4. Independent geometry and travel proxies

### Road routes

The input is the USGS-served GeoServer Manhattan TIGER example, with 8,333 returned features and a matching WFS count. GeoServer's release documentation attributes its NYC sample to Open Planning Project processing of Census TIGER. Its exact vintage and completeness are not established. This is a **sample**, not a complete or current metropolitan road census. [Input and processing details](data.md)

We use the fixed longitude/latitude rectangle `[-74.03,-73.93] × [40.70,40.82]`, clip to it, transform to UTM 18N and snap segment endpoints to one metre. The A41 local-street largest component contains 3,749 nodes and 6,275 edges; a broader vehicle-class graph is a sensitivity. Edges are undirected, with lengths from their original polylines. No one-way, overpass, intersection, pedestrian-access or turn-restriction correction is available. Snap decisions can create or omit connectivity.

Before inspecting results we sampled 400 origins and 20 destinations per origin, uniformly over local-component nodes, seed 1598610. A coordinate-hash split separates origins into 288 development and 112 holdout origins; destinations may overlap. After requiring 0.5–8 km endpoint separation, 4,668 and 1,825 shortest routes remain. The origin-cluster bootstrap uses 2,000 resamples, seed 1598611. These are graph-generated routes, not trips sampled from people, and the split tests new origins within one fixed graph rather than new cities.

| Quantity | Development | Held-out origins |
|---|---:|---:|
| `log(route length)` vs `log(chord)`, 0.5–8 km | 0.94059 [0.93415, 0.94689] | 0.93899 [0.92868, 0.94873] |
| Same, 2–8 km | 0.92014 [0.91062, 0.92845] | 0.91620 [0.90135, 0.93117] |
| Mean finite-grid slope, 100–800 m | 0.98890 [0.98691, 0.99083] | 0.98373 [0.98090, 0.98657] |
| Mean modelled route length | 4.450 km | 4.397 km |

For the grid statistic, require endpoint separation 3.2–8 km, count cells intersected by each path at 100, 200, 400 and 800 m with four grid phases, fit mean log count against log inverse cell size, and average routes within origin before averaging origins. In development, restricting to 100–400 m gives 0.99968 and to 200–800 m gives 0.97987; the paired short-minus-long origin-bootstrap interval is [0.01764, 0.02194]. The broader graph changes mean route length and slopes; complete results are in [the road output](../results/roads_summary.json).

The lower-than-one slopes above do not violate Section 2: finite-range regressions have edge, grid-phase, sampling and network-selection effects. Formally inserting the development box slope into the SST formula would give 1.16543, but that is **not a valid independent SST prediction** because the input is not the theoretical `H`, its study region is not a US MSA, and the road sample's year is unknown.

### Actual taxi distances, without GPS paths

For January 2024 NYC yellow taxis, require pickup and dropoff TLC zones in the five boroughs, an in-month pickup, and meter distance between 0.5 and 20 miles. The 2,726,359 retained records have mean meter distance **3.15351 miles = 5.07509 km per trip**. This is neither all residents' daily distance nor a trajectory measurement. The previously published project baseline for the truncated trip-distance distribution was reproduced; an independent likelihood-score computation gives 1.40230313. That number is a distribution exponent and is not `H`.

For distinct zones, using projected zone centroids and 2–10 km separation, the development days 1–21 give `log(meter km)` versus `log(centroid separation km)` slope **1.15420** (890,519 trips); days 22–31 give **1.15616** (459,528 trips), holdout log-RMSE 0.26104. Restricting separation to 4–10 km changes the development slope to **1.33482**. The paired day-bootstrap difference is **0.18061 [0.17229, 0.18815]**. Replacing centroids with interior representative points gives a further specified sensitivity. Taxi-zone endpoints do not constrain a route to stay within the five boroughs between endpoints; they do not supply an actual chord between passengers' exact locations, intersections, or contact observations. [Full output](../results/nyc_proxy.json) · [Paired sensitivity](../results/nyc_sensitivity.json)

These road and taxi slopes are different finite-scale proxies with different samples and vintages. A formal substitution of the taxi development slope into the SST formula gives 1.18296, illustrating proxy sensitivity, not a qualified city-output forecast. None is paired with the 2013 MSA GDP sample.

## 5. Conditional holdout test using 381 US MSA GDP values

The input is the existing public PC-6728 metropolitan table used by PC-6727: 381 positive 2013 GDP values in millions of current US dollars, population and location proxies. We did **not** pair it with the 459 FHWA urban-area road rows: those units and boundaries differ. Assign each first-listed state label by SHA-256 to development or holdout using a fixed salt; the held-out labels contain 91 metros in 11 clusters. An MSA can cross a state line, so this is a split of labels, not a guarantee of geographically disjoint areas. The published full-sample PC-6727 GDP result was already visible; this is a fixed, reproducible holdout on a reused public data set, not a blinded external replication.

The log-OLS model describes `E[log Y | N]`. For arithmetic means we separately specify

\[
\mu_i=\exp(a+\beta\log(N_i/10^6)),\quad
\sum_i (Y_i/\mu_i-1)\binom{1}{\log(N_i/10^6)}=0
\]

for Gamma quasi-likelihood, and replace `Y_i/mu_i-1` by `Y_i-mu_i` for Poisson quasi-likelihood. The labels refer to estimating equations; a true Gamma or Poisson distribution is not asserted. State-cluster sandwich errors use the CR1 finite-cluster correction and a `t` reference with 10 degrees of freedom in holdout. Cluster resampling and 500 km projected spatial-block resampling use 2,000 draws. All intervals below are two-sided 95% unless explicitly labeled otherwise.

| Holdout model | Estimate | State-cluster t interval | 500 km block-bootstrap interval |
|---|---:|---:|---:|
| log OLS | 1.10573 | [1.06133, 1.15012] | [1.06776, 1.14663] |
| Gamma arithmetic-mean QMLE | 1.10010 | [1.05003, 1.15016] | [1.05933, 1.14453] |
| Poisson arithmetic-mean QMLE | 1.08952 | [1.05718, 1.12186] | [1.06521, 1.14543] |

The one-sided state-cluster t p values for slopes below `7/6` are 0.00604, 0.00711 and 0.00017, respectively, under the corresponding working models. These are not distribution-free guarantees. Only 11 state clusters are available, geographic dependence can cross their borders, and Gamma and Poisson estimating equations weight large observations differently. Bootstrap intervals condition on the observed metro definitions and location proxies.

A post-hoc 1,000 km block scheme leaves only 10 clusters. Its **two-sided** intervals are [1.08113, 1.16968] for log OLS and [1.07809, 1.16862] for Gamma QMLE, overlapping `7/6`; the corresponding **one-sided** 95% upper bootstrap limits are 1.15513 and 1.15129. Omitting any one state gives log-OLS slopes 1.09402–1.12051 and Gamma slopes 1.08643–1.11796. These descriptive checks do not remove dependence between adjacent blocks. [All results and resamples](../results/gdp_bounds.json) · [Additional geographic checks](../results/gdp_geography_sensitivity.json)

The distinction between the two mean notions matters mathematically. Let `Z` be standard normal and

\[
Y=\exp\{\beta x+\sigma(x)Z-\tfrac12\sigma^2(x)\},\quad
\sigma^2(x)=0.2+0.08x,\quad x\in\{0,1,2\}.
\]

Then `E[Y|x]=exp(beta*x)` but `E[log Y|x]=-0.1+(beta-0.04)x`. Thus a log-OLS rejection by itself is not a rejection of an arithmetic-mean exponent. The independent verifier checks this example by Gaussian quadrature and independently reproduces all three estimates and their state-cluster errors. [Verifier output](../results/gdp_independent.json)

## 6. Operational encounter estimator and remaining gap

In an idealized swept-strip model, let `C_it` be the observed number of encounters for person `i` on segment `t`, `p_it` the known detection probability, `rho_it` the contemporaneous eligible-person density in network area, and `Delta ell_it` the traveled length. If

\[
E[C_{it}\mid\rho_{it},\Delta\ell_{it}]
=p_{it}a_0\rho_{it}\Delta\ell_{it},
\qquad
\widehat a_0={\sum C_{it}\over\sum p_{it}\rho_{it}\Delta\ell_{it}}.
\]

The numerator counts a clearly defined interaction, repeated exposures and pair direction must be handled consistently, and the denominator has units `L^-1`, giving `a0` units `L`. This estimator requires calibrated encounter detection and exposure density, assumptions about movement during exposure, and a common time interval. With unknown detection or unobserved eligible people, changing `a0` and the detection/density factor inversely can leave the observable intensity unchanged. Street geometry and taxi-zone records contain no such encounter count or calibrated exposure, so this work does **not** estimate `a0`.

To complete the problem one needs a common, fixed city definition across multiple cities and years; representative trajectories or validated network routes and activity exposures; measured encounters and detection probabilities; independent `gbar`, cost, branching, spacing and reference-scale inputs; and held-out output and infrastructure measurements under the same boundary and uncertainty scheme. The previously attempted GeoLife source was withdrawn after an embedded acceptance-by-use license was discovered; no GeoLife-derived number or cross-domain plug-in is used here. Even a licensed Beijing trajectory proxy would require a separate transportability argument before being substituted for a US metropolitan parameter.

## 7. Independent checks

`verify_roads.py` independently rebuilds a sparse graph and compares SciPy shortest-path lengths to the original NetworkX computation for 16 origins (756 distance checks; maximum difference 1.14e-13 m). Its separate exact grid-line partition counts agree for 16 real routes and 640 synthetic scale/phase cases. `verify_nyc.py` rereads the taxi input with Polars and solves the OLS problem directly; its largest slope discrepancy is 5.53e-13. `verify_gdp.py` uses independent numerical profile objectives, recomputes state-cluster errors, checks 25 bootstrap resamples and all saved bootstrap quantiles, checks the planar-bound endpoints and verifies the mean/log-mean and unit-conversion examples. These checks validate the computations given the stated inputs and models, not the empirical representativeness or the theoretical assumptions. [Complete output](../check_output.txt)
