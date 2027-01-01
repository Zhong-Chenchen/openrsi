# A conditional host-influence result for PC-7588

We exhaustively quantify how deleting one, two or three of the 35 matched
Cepheid hosts changes the Pantheon+ calibrator-minus-Hubble-flow intercept.
The result extends Dong et al.'s published three-host check; it does not
establish the physical intercept after an independently calibrated selection
and field-velocity analysis.

For the 73 matched calibrator light-curve rows and 277 Hubble-flow rows, the
fixed full-covariance joint GLS contrast is as follows. Every comparison uses
the same Hubble-flow zHD and the same matched sample, except for the stated
host deletions. Velocities are fixed at Table D1 central values. Errors are
recalculated from the retained principal covariance submatrix and do not
propagate velocity or selection uncertainties.

| Calibrator redshift / deletion | Δ(cal−HF), mag | conditional GLS SE, mag | Δ/SE |
|---|---:|---:|---:|
| Release zHD, none | 0.210049 | 0.031139 | 6.745 |
| Manticore, none | 0.122835 | 0.031139 | 3.945 |
| Manticore, omit N4536 | 0.079819 | 0.031314 | 2.549 |
| Manticore, omit N4424 and N4536 | 0.056638 | 0.031392 | 1.804 |
| Manticore, omit M101, N4424 and N4536 | 0.053693 | 0.031661 | 1.696 |
| C15, none | 0.113243 | 0.031139 | 3.637 |
| C15, omit M101, N4424 and N4536 | 0.054229 | 0.031661 | 1.713 |

The source paper gives a separate-rung corrected intercept about 0.13 mag
higher than the flow and about 0.05 mag after its three-host check. Our
calibrator-only release-zHD baseline is 24.01739 mag, compared with its
24.017 ± 0.030 mag. We reproduce the corrected scale as well: with all
matched rows, a calibrator-only fixed-Ωm GLS
gives 23.93544 mag against its 23.932 ± 0.030 mag. A separate flow-only fit
with the released flow redshifts gives 23.80577 mag. The main table above is a
**joint two-intercept fit with the cross-sample covariance**; it need not equal
the difference of two separately fitted intercepts, and the paper's
sequential posteriors also use cosmological priors. A first-release-row
one-per-host calculation gives 23.94220 mag for the calibrator-only intercept;
the paper's exact host/SN/measurement choices are not established here.

Every one of 35 single-host deletions has |Δ|/SE > 2. Only one of 595
pairs, N4424 plus N4536, is below 2; of 6,545 triples, 46 are below 2 and
every one contains N4536. The 6,545 Manticore contrasts range from 0.041754
to 0.172961 mag and all are positive. The paper's triple ranks tenth by the
contrast and ninth by |Δ|/SE. With C15, 6 triples are below 2; every one
contains both N4424 and N4536. The complete enumeration and direct checks are
in results/deletion/. This is a conditional influence result; counting
subsets is not a p-value or a randomization test.

An earlier calculation inadvertently replaced all flow zHD values by zCMB
in its Manticore branch. It is preserved as the explicitly named
Manticore_HF_zCMB sensitivity: 0.107656 mag for the full matched sample and
0.038443 mag for the published triple. Those numbers are **not** used for the
main comparison. Correcting this changes neither sample membership nor the
underlying data, but it is important for interpreting the offset.

A deterministic velocity-box calculation now uses the complete 350-row
GLS covariance and the 35 asymmetric Manticore Table D1 intervals directly.
At the published interval scale, the deterministic separable box minimum is
**−0.026486 mag** for all 35 hosts. The upper endpoint is unbounded in this
mathematical box because N4424's +340 km/s endpoint makes the 2012cg
cosmological redshift non-positive, so this is a physical-domain warning
rather than a finite confidence bound. The lower endpoint reaches zero at a
common interval scale of **λ=0.809920**, with the full 35-host endpoint
velocity witness recorded in `results/velocity_box_worst_case.json` and
verified by a direct GLS refit. After omitting M101, N4424 and N4536, the same
box gives **−0.056442 to 0.173928 mag** at λ=1 and reaches zero at
**λ=0.480183**. This deterministic result shows that the central-velocity
residual is not robust to the published marginal velocity intervals under an
independent host-box interpretation. It does not supply the unknown host-host
velocity covariance or a joint selection likelihood.

The host-level velocity and selection pressure calculations in
results/hierarchical_partial_id_v2.json are exploratory cut analyses. For
example, using the SN-row CMB redshifts, a latent Gaussian-copula correlation
ρ=0.25, the reported asymmetric velocity quantiles, and an independently
sampled host residual dispersion of 172.5 ± 27.3 km/s gives a simulated
2.5–97.5% range of approximately **−0.064 to 0.360 mag**, conditional on
positive cosmological redshifts and the other model assumptions. This is not
a calibrated confidence or credible interval. The zero-residual, ρ=0 case
has a different range, about **0.035 to 0.236 mag**. Some 18–25% of proposed
joint velocity draws are rejected for non-positive cosmological redshift,
which makes the truncation assumption material. The D1 SN-selection branch
already uses overlapping SN magnitudes, and the model uses the full release
covariance unchanged, so shared information and velocity variance are not
fully accounted for.

A separate normalized low-redshift z² volume-prior stress with a Gaussian
172.5 km/s velocity likelihood and a smooth magnitude limit produces a
GLS-weighted prior mean shift of **0.0401–0.0523 mag** across the declared
13.8–14.2 mag and 0.10–0.20 mag width grid; no magnitude selection gives
0.0529 mag. These are prior-only pressure calculations, not inferred survey
biases or corrections to the Table D1 velocities. They do not condition on the
full observed SN magnitude likelihood and cannot answer the physical question.
See derivation.md for the assumptions, double-counting cautions and inputs.
