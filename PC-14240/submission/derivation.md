# Sensitivity of an observed class–depth contrast

## Estimand and assumptions

Consider a target population of QPP-bearing M-class flares for which a first
component's 8–11 keV modulation depth `A` is well-defined. Let `Y = log(A)`;
the use of percent or a fraction changes each mean by a constant, not their
difference. Let `G=0` denote GOES class M1.0 to below M5.0 and `G=1` M5.0 to
below X1.0. The class division and the one-band/one-component analysis were
chosen after the available table was inspected, so the analysis is exploratory.
The target contrast is `delta = E[Y|G=1] - E[Y|G=0]`, and `exp(delta)` is a
ratio of geometric mean depths. It is a relative modulation-depth result, not
an absolute HXR-amplitude result or a conversion between SXR and HXR.

If `S=1` means inclusion in the reported dataset with a measurement of that
component, define `pi_g(y)=Pr(S=1 | Y=y,G=g)` after integrating over all other
event properties. This probability includes both selection of events for the
study and successful detection/measurement. Assume for the moment that (i)
the reported events are representative independent draws conditional on
`S=1,G`, (ii) the measured depths are the desired values, (iii) every possible
target `y` has `pi_g(y)>0`, and (iv) in each group the largest-to-smallest
inclusion probability is at most a fixed sensitivity parameter `Gamma >= 1`.
No empirical determination of `pi`, of `Gamma`, or of a common flare phase is
available from the cited table; these are conditional assumptions, not
measurements. Detection may depend on unobserved duration, amplitude,
background and phase: `pi_g(y)` is the resulting marginal selection probability,
not a guarantee that these covariates are irrelevant.

For group `g`, the observed conditional density satisfies
`f_obs,g(y) = pi_g(y) f_target,g(y) / Pr(S=1|g)`. When positivity holds,

```text
E_target[Y|g] = E_obs[Y / pi_g(Y)|g] / E_obs[1 / pi_g(Y)|g].
```

The unknown inverse weights in each group can be rescaled without changing this
ratio. Assumption (iv) makes the possible weights equivalent to `1 <= w <=
Gamma`. Different rescalings are allowed for the two groups; no bound on the
overall fraction selected between classes is implied.

## Sharp bounds for the empirical distribution

For `n` observed values sorted `y_(1) <= ... <= y_(n)`, define

```text
L_Gamma = min_{k=0,...,n}
          [Gamma sum_{i<=k} y_(i) + sum_{i>k} y_(i)] / [Gamma*k + n-k]
U_Gamma = max_{k=0,...,n}
          [sum_{i<=n-k} y_(i) + Gamma sum_{i>n-k} y_(i)] / [n-k + Gamma*k].
```

These are the exact extrema of the weighted mean over `w_i in [1,Gamma]`.
Indeed, the derivative of `sum(w_i y_i)/sum(w_i)` with respect to a weight
has the sign of `y_i` minus the current weighted mean. At a maximum, the
largest values can therefore be assigned weight `Gamma` and the smallest
weight 1; the reverse assignment gives a minimum. A point exactly equal to the
mean can have any allowed weight. Trying every threshold `k` is sufficient and
constructs both endpoints. Thus the empirical contrast has the sharp interval
`[L_1-U_0, U_1-L_0]`, where the subscripts indicate groups, and exponentiating
gives the geometric-mean ratio interval. The script calculates these extrema
without estimating an unknown probability model.

This empirical interval is not an exact interval for the population by itself.
Its endpoints converge to the corresponding distributional sensitivity
endpoints under ordinary independent sampling and boundedness/integrability;
inference also requires suitable uncertainty treatment. Our small, stratified
nonparametric bootstrap describes sampling variability of each endpoint
separately, and its percentile endpoints are not an exact or simultaneous
95% confidence region for the identified population interval.

## Result and limitations

In the 16 published single-component depths that meet the above band and group
criteria, both groups have eight events. The selected-sample geometric means
are 5.344% (M<5) and 1.838% (M>=5), ratio 0.3439. For Gamma=2 the empirical
sharp ratio range is [0.2295, 0.5221]; the bootstrap 2.5th–97.5th percentiles
of its *upper log endpoint* are [−1.3944, −0.0785] (5,000 flare bootstrap
draws, seed 14242). The upper empirical ratio reaches 1 at Gamma=7.9499.
See `selection_bounds_results.json` for other Gamma values and both endpoints.
These conditional sensitivities do not show that Gamma=2 applies, that the
measurement is unbiased, or that the association holds across other phases,
wavebands, data reductions, or the broader solar flare population. The baseline
Spearman result is also a post-hoc association, with no multiple-testing
adjustment. The source paper does not establish a common phase for these events.

If selection is zero in a region of the target distribution, the inverse-weight
identity cannot recover the distribution there. For example, hold all detected
events, their values, and the total nondetection count fixed. Assigning the
same zero-selection nondetections small versus large hypothetical depths can
change the true group mean without changing the observed data. Without knowing
whether a nondetection is a non-QPP event or an undetected weak oscillation,
even the QPP-bearing target population is not identified. Non-detections and
injections are therefore essential constraints, but do not by themselves fill
zero-probability regions or convert one instrument's selection function into
another's.
