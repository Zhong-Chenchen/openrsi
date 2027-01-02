# Observable and finite-grid audit

## Definitions and provenance

The spin-unpolarized two-dimensional system has `q_F=sqrt(2)/r_s` and `beta=r_s^2/Theta` in Hartree atomic units, as stated in the opened original article. Its Eq. (24) defines

```
S(q) = F(q,0)
U(q) = S(q)-F(q,beta/2)
D(q) = U(q)/S(q).
```

Figure 16 compares `D`, at `Theta=1` and `r_s=20,30,50`. Figure 5a and 5c show S and F at the midpoint for `r_s=50`, `Theta=1`, and N=14, 34, 70. Figure 7 reports S at `r_s=30`, N=34 for six temperatures, and Fig. 14a reports D at those states. Figure 2 gives separate slices for `r_s=30`, `Theta=0.5`, N=14 at four time discretizations P. Figure 4 does so for `r_s=0.5`, `Theta=4`, N=14 and 34. Thus only the first three Fig. 5 series and the six Fig. 7/14a series cover strongly coupled states as requested, with a separate discretization study from Fig. 2. All three Fig. 16 tables provide published normalized-decay model baselines, but the required unnormalized roton comparison is not directly supplied for `r_s=20`.

The coordinate is always `q/q_F`. The correlation is normalized per particle according to the paper's conventions. Independent tabulated Fig. 5 slices pair exactly at their printed q values. Fig. 16c D agrees with `(S-F)/S` to at most 0.00000311 across 100 N=34 entries, consistent with table rounding. Figs. 7 and 14a also have exactly equal printed q grids. This equality does not establish independent data: these are related presentations of the same simulation.

## Matched-shell observations

At `r_s=50, Theta=1, N=34`, the conservative endpoint envelopes below are computed from the deposited `ylow` and `yhigh` bounds, assuming each component lies inside its own interval. They are not joint confidence intervals, do not include finite-size or time-discretization bias and do not account for interpolation errors. No covariance or coverage level is asserted. The difference envelope is `[S_low-F_high, S_high-F_low]` and the D envelope is `[1-F_high/S_low, 1-F_low/S_high]` for positive endpoints.

| q/qF | U = S-F | U envelope | D | D envelope |
| ---: | ---: | ---: | ---: | ---: |
| 2.57930 | 0.776702 | [0.775234,0.778170] | 0.474821 | [0.474138,0.475503] |
| 2.61488 | 0.790789 | [0.788938,0.792640] | 0.458245 | [0.457419,0.459070] |
| 2.71882 | 0.822955 | [0.821359,0.824551] | 0.494101 | [0.493380,0.494822] |

The two orderings remain after the conservative endpoint propagation. For N=14 the same pattern is found at q=2.41545 with disjoint U and D envelopes. At N=70 central values have the same ordering, but the first two U and D intervals overlap, so the envelope alone does not establish the left ordering. Different N give different q grids and are not independent thermodynamic-limit measurements. Full rows and P=100, 200, 500, 1000 values are in the output.

For `r_s=30, Theta=1, N=34`, the 14a and 7 tables give, respectively, D = (0.565171, 0.549748, 0.550066) and reconstructed U = (0.702898, 0.736283, 0.766742) at q = (2.43180, 2.50664, 2.57929). The D series in Fig. 14a has no error bars, so no corresponding interval claim is made. At the six available `r_s=30` temperatures the output reports all values at the minimum in the **chosen** window `2 <= q/qF <= 3.2`, including its immediate neighbors. A window minimum on a boundary is not necessarily a local minimum, and in particular the two highest-temperature results need not represent rotons.

PCHIP and cubic splines fitted separately to S and F give D minima at q=2.614880020 and 2.633865047 respectively for `r_s=50, Theta=1, N=34` when optimized over `[2.43,2.72]`. The values of U at the interpolated D minimum and at +/-0.01 are printed in the output. Both interpolants rise across those three points. PCHIP makes S and F individually stationary at the shared data knot, making U's local derivative approximately zero there. Cubic splines give U'=0.3677 in q/qF units. These interpolants are sensitivity examples, not physical bounds on values between shells. No uniqueness of either minimum or continuous behavior is established by the finite data.

## Exact relationship and a conditional exclusion neighborhood

Suppose S and D are differentiable on an interval, S>0, and define U=SD. At any interior differentiable stationary point `q0` of D,

```
U'(q0) = S'(q0)D(q0).
```

Therefore, if `D(q0)>0` and `S'(q0) != 0`, the D stationary point cannot also be a stationary point of U. More quantitatively, if U is twice differentiable, `|U''| <= K` on a neighborhood, and `S'(q0)D(q0) != 0`, the mean value theorem excludes any stationary point of U within distance `|S'(q0)D(q0)|/K` of q0, provided the interval lies inside that neighborhood and K>0. Alternatively, if on an interval `S' >= a>0`, `D >= d>0`, `S <= M`, and `|D'| <= b`, then `U' >= ad-Mb`; if `ad>Mb`, U is strictly increasing throughout the interval. These are conditional statements. The deposited discrete tables do not provide derivative or curvature bounds, so they do not certify an exclusion radius. They do show why comparing minima of U and D requires separate specification.

## Published-curve baseline

For each Fig. 16 panel, interpolate each published STLS or HNC curve linearly to the same 55 PIMC q values with `0<q/qF<=5`. The root mean square differences in D are:

| rs | STLS | HNC |
| ---: | ---: | ---: |
| 20 | 0.070773678 | 0.061498276 |
| 30 | 0.086660065 | 0.072045210 |
| 50 | 0.110890948 | 0.082075508 |

The point selection is shell-weighted. It is not a uniform-q integral, an estimate of independent trials, or an error measure for U, S, static response, or the full F(q,tau). The published model curve interpolations and tabulated finite-N PIMC values are shared across methods. `independent.py` uses Decimal scalar parsing and a separate interpolation implementation to check these values and the direct three-point arithmetic. This is an independent code-path check, not a separate expert or experimental review.

## Sources opened

- Physics Commons PC-6869 problem page, retrieved snapshot dated 2027-01-01. <https://openrsi.foundation/openrsi-physics/commons/p/PC-006869/>
- Dornheim et al., *Ab initio path integral Monte Carlo study of the 2D uniform electron liquid at finite temperatures*, arXiv:2607.11406, especially Eqs. (1), (12), (13), (24) and Figs. 2, 4, 5, 7, 14, 16. <https://arxiv.org/abs/2607.11406>
- Dornheim et al., figure data deposited at RODARE record 5025, CC BY 4.0. <https://doi.org/10.14278/rodare.5025>

Every included table is copied from the local cache of record 5025, checked against `manifest.json`, and can be downloaded from the individual record URLs stored there. The exact commands and failed attempts are in `../log.md`.
