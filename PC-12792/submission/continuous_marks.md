# A continuous search over the late start and every energy rank

## Scientific question and result

Under a specified independent marked-Poisson model, how surprising is it to see a concentration of soft late events when **each detector can choose its own start and energy cutoff**? The end is 13 s on each local clock. The reference range of starts is [6,10] s. It includes clock-local starts at 9.219 s for Kamiokande-II and 7.687 s for Baksan, which minimize the respective scores. The selected ranks are 3 and 2. This calculation needs no assumed IMB coincidence. The earlier [three-detector likelihood](solution.md) addresses a different question.

| Upper intensity model | KII bound | Baksan bound | Combined calibrated bound | Raw-product Monte Carlo |
|---|---:|---:|---:|---:|
| Quoted nominal backgrounds alone | 0.184175 | 0.012035 | 0.011654 | 0.009732 |
| Background plus 14-template envelope | 0.461599 | 0.051802 | 0.092918 | 0.068798 |
| Envelope with outer Baksan rate 0.1055 Hz | 0.461599 | 0.171924 | 0.245853 | 0.175125 |
| Envelope with arbitrary background mark shapes | 0.463189 | 0.111593 | 0.161010 | 0.116043 |

The last column calibrates a different statistic directly on the dominating rectangles. In the second row the 95% binomial interval is [0.068303,0.069296] for that simulation probability. The analytic upper bound in the third numerical column combines individually calibrated scores. Allowing [6,9] or [5,12] s starts gives analytic combined bounds 0.077578 and 0.170777 for the signal envelope. The intervals, end time and test direction were developed after inspection. The calculation covers all starts and energy ranks within each specified family. It provides no adjustment for selection between families, detector response models or alternative tests. The late marks are harder to reproduce under the nominal backgrounds than under the allowed proxy envelope. The calculation leaves the physical origin open.

## Reduction to a unit-intensity rectangle

At detector d let A(y) bound the rate of marks at or below y, and let L bound the total rate. Use the [digitized fallback envelope](fallback.md), including the per-bin allowance, remaining-rate allowance and background model. The maximum may be taken separately at each threshold and detector. The argument only needs the pointwise rate inequalities, including for any time-dependent mixture with nonnegative weights summing to at most one at each time. Individual templates are steady rate proxies. An extra unconstrained cooling component can violate the bound.

Use backward time from 13 s. Take a unit-rate Poisson process with coordinates (w,u), with 0≤u≤L. At each time retain the segment up to the actual total rate and invert its cumulative mark intensity. Thus a real mark ≤y has u≤A(y). This couples **all** thresholds and windows at once, including when the analytical upper envelopes for different y are attained by different templates. With Q_j(x)=Pr{Pois(x)≥j}, the observed score is the minimum of Q_j(w A(y_j)) over widths w and ascending ranks j. Empty windows have infinite score. Rounding thresholds up by 0.05 MeV follows the tabulated energy precision. The rectangular process has a score no larger, using u in place of A(y). For observed data it suffices to check the shortest width and each arrival in the allowed range, since any fixed rank's score increases between arrivals.

## Continuous calibration by entries into the rejection region

Fix a threshold t in (0,1). Set m=Lw, and rescale the rectangle at that width to the one-dimensional coordinates x=wu in [0,m]. These form a unit-rate Poisson process. A hit occurs when x_j≤c_j for some j, where Q_j(c_j)=t. Let a_n(m) be the probability of no hit at this width and exactly n points. These masses are computed by adding independent Poisson increments at successive c_j, removing counts ≥j, and stopping at m. The survival vector is finite because a sufficiently large rank always crosses for that m.

Between arrivals, the coordinates x only increase. Thus hits can **begin** only at an arrival. At a particular m, the infinitesimal increment dm has mean dm and adds a mark uniform on [0,m] in the rescaled coordinates. For the indicator H of a hit at this width, the expected gain on adding one such independent point is

\[
E[H(\Pi+\delta_U)-H(\Pi)]
=\sum_n (1-n/m)a_n(m).
\]

Indeed, conditional on n the point positions are independent uniforms. Shifting the Poisson count by one multiplies its mass at n by n/m. Since adding a point cannot remove a hit, this difference is precisely the probability of entering the rejection region. The continuous crossing probability is bounded by the initial hit probability plus the expected number of entries,

\[
1-\sum_n a_n(m_0)
+\int_{m_0}^{m_1}\sum_n (1-n/m)a_n(m)\,dm.
\]

This bound permits repeated entries. We also cap it at C=1−exp(−m₁), the probability of a nonempty rectangle. An independent computation uses ordered volumes V₀=1 and V_n(m)=∫ from c_n to m of V_{n−1}(x) dx for m≥c_n, zero below, giving a_n=exp(−m)V_n. Both calculations use floating-point quadrature. Their values for the initial term and integral agree within 5×10⁻¹² in all 24 detector cases.

For a nonempty detector take its computed bound p at its observed score. It dominates that detector's exact lower-tail calibration. Treat an empty detector as a missing score with no rejection. The finite-score distribution thus has cumulative mass at most min(x,C) at level x. Independent detectors give product-tail upper value z[1+log(C₁C₂/z)] with z=p₁p₂ by integration over the two capped uniform measures. This step requires independent Poisson detectors with fixed rates or conditioning on fixed admissible rates. It makes no claim about a correlated detector-noise process.

## Checks

Run from the project root with NumPy and SciPy.

    python3 -B scripts/continuous_marks.py results/continuous_marks.json
    python3 -B scripts/check_continuous_marks.py results/continuous_marks.json results/continuous_mc.json

The second script also simulates one million pairs of rectangles per reference scenario with seed 127920316. It draws all coordinates directly, tests every arrival and rank, and records the probability that the product of the two **raw** minimum scores is at most the observed raw product. The values are Monte Carlo estimates under the specified bounding model, with binomial error only. All inputs and risks from the common IBD proxy in [fallback.md](fallback.md) apply, including unknown response, time histories and clock alignment.
