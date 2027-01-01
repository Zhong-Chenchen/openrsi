# Independent check of the classical-to-quantum comparison

This is an audit of **published, finite-particle quantum 2DEG data**, not a
new PIMC calculation, a classical OCP simulation, or a solution of a closure.
It provides a concrete empirical challenge to the naive prescription that a
quantum static structure factor is fixed by the single classical parameter
`Gamma = r_s / Theta`. The comparison is **not** a strict thermodynamic-limit
or matched-particle-number disproof: the states have different `N`, and their
available momenta do not coincide. The first state's finite-size bias and
the interpolation bias have not been bounded.

## Identifications and units

For an unpolarized 2DEG with areal density `n`, Wigner–Seitz radius
`a = 1/sqrt(pi*n)`, effective Bohr radius `a_B = hbar^2/(m*e^2)`, and
`r_s = a/a_B`, use `e^2` to include the relevant dielectric convention.
The spin-degenerate Fermi energy and wave number are

```
k_F^2 = 2*pi*n,        k_F*a = sqrt(2),
E_F = hbar^2*k_F^2/(2*m) = e^2/(a*r_s).
```

Thus `Theta = k_B*T/E_F` gives `Gamma_cl = e^2/(a*k_B*T) = r_s/Theta` and
`q*a = sqrt(2)*(q/k_F)`. The two states below therefore have the same
classical coupling and are compared at the same reduced wave number. A
finite classical box retains an additional size/shape dependence; at fixed
`N` its size in units of `a` is fixed. The quantum gas also retains a
degeneracy scale: with `lambda_T^2 = 2*pi*hbar^2/(m*k_B*T)`, one has
`lambda_T/a = sqrt(2*pi/Theta)`. These expressions fix the mapping under
test; they do not make quantum diffraction or exchange vanish.

State A is `(r_s, Theta, N) = (1, 1, 14)` (RODARE 4982 `2D_Fig2d.txt`).
State B is `(4, 4, 54)` or `(4, 4, 34)` (`2D_Fig2b.txt`). Both have
`Gamma_cl = 1`, while their thermal wavelengths in units of `a` are
approximately 2.50663 and 1.25331. The paper's Fig. 2d legend prints both
N=14 and N=34, but the corresponding deposit actually contains only one
PIMC curve, labeled N=14. We do not invent the missing data.

## Equal-wave-number comparisons

At `q/k_F = 2.41545`, or `q*a = 3.415962149`, the numbers are:

| Series | `S(q)`, linear | Interpolated deposited low/high bars | PCHIP sensitivity |
| --- | ---: | ---: | ---: |
| A PIMC, N=14 (actual tabulated point) | 0.947743000 | 0.947093000–0.948392000 | 0.947743000 |
| B PIMC, N=54 | 0.909191321 | 0.908173938–0.910208777 | 0.909260144 |
| B PIMC, N=34 | 0.908417593 | 0.907426608–0.909408437 | 0.908524948 |
| A published quantum dielectric HNC | 0.930189547 | — | 0.930299415 |
| B published quantum dielectric HNC | 0.893164217 | — | 0.893237593 |

In particular, the **uninterpolated** PIMC points closest in wave number are
`(2.41545, 0.947743, [0.947093, 0.948392])` for A and
`(2.412, 0.908791, [0.907776, 0.909806])` for B, N=54. The raw difference
is 0.038952 at slightly unequal wave numbers. Linear interpolation uses
B/N=54's neighboring points at 2.412 and 2.45977, with right weight
0.0722210592; B/N=34 uses 2.31499 and 2.43179, with right weight
0.860102740. HNC values are interpolated on their 0.1-spaced grids. Printed
table precision is preserved in the Decimal calculations.

The A minus B/N=54 difference at the matched wave number is 0.038551679.
Combining the *interpolated endpoints* conservatively gives
`[0.036884223, 0.040218062]`; A minus B/N=34 is 0.039325407 with
`[0.037684563, 0.040965392]`. B/N=54 minus B/N=34 is 0.000773729, with
endpoint envelope `[-0.001234499, 0.002782169]`. The latter supports the
authors' observation that size dependence at this B state is small near this
wave number, but it **does not bound** the N=14 error at A. The deposited
HNC A minus B difference is 0.037025330; it independently confirms that
the published *approximation* varies with the two state parameters, but is
not independent PIMC evidence and does not establish exact quantum behavior.

The same calculation at `q/k_F = 2.412` instead yields the A minus B/N=54
linear difference 0.038415825 and a PCHIP difference 0.038567810. At
`q/k_F = 2.41545` PCHIP gives 0.038482856. PCHIP is a local, shape-preserving
cubic interpolation of the data, implemented as a sensitivity check, not a
certified error bound or a separate sample. Exact interpolation calculations
and bracket details are in [matched_values.csv](matched_values.csv); the
corresponding differences are in
[mapping_comparisons.csv](mapping_comparisons.csv).

The bars above are simply the figures' deposited `ylow` and `yhigh` values.
For an interpolated point, both endpoints are linearly interpolated with the
same weights as the central values. For a difference we subtract the upper
endpoint from the lower and vice versa, **conditional** on all relevant
endpoint truths being inside their respective reported bands. These envelopes
are not calibrated joint confidence intervals: the deposit does not give the
joint coverage or covariance, this calculation does not assume independence,
and a pointwise MC bar does not include interpolation, finite-size or
time-step bias. The checked paper calls these statistical MC error bars; no
confidence level for the Fig. 2 data is asserted here.

The 2DEG paper says its results at different simulated sizes show little
visible size dependence except for the wave-number grid. That is useful
context, but does not remove the specific uncontrolled N=14 limitation here.
Consequently the defensible conclusion is a **finite-size and interpolation
qualified empirical counterexample to applying the naive Gamma-only map as a
prediction of these quantum observations**, not a universal theorem or a new
physical principle. A stronger test would require matched-size calculations at
both A and B and/or explicit size and interpolation convergence.

## Independent baseline and labels

`check_mapping.py` implements its own parser, interpolation, and Decimal
error aggregation; it does not import `compare_published.py`. It validates
all seven input sizes and SHA-256 hashes against the supplied manifest, every
figure curve title/count, and all **39** rows in
`../baseline_metrics.csv` to the CSV's nine-significant-digit precision.
The reproduced MAE, RMSE, signed model-minus-PIMC mean, and maximum absolute
error use each published PIMC point with `0 < q/k_F <= 6`, with the published
theory curve interpolated linearly at that point. These are shell-weighted
curve comparisons, not uniform-q integrals, independent-error estimates, or
new dielectric solutions. Complete checks are in
[baseline_validation.csv](baseline_validation.csv) and
[curve_labels.csv](curve_labels.csv).

Fig. 7 of arXiv:2607.11406 specifies `r_s=30`, PIMC `N=34`, and quantum
dielectric HNC. Its deposited PIMC titles run `Theta = 16, 8, 4, 2, 1, 0.5`,
while the HNC titles run `16, 1, 2, 4, 8, 0.5`. The string `{/Symbol Q}`
is the plotting-software encoding of the paper's `Theta`. The baseline
correctly matches by the full title, not by curve position. For example,
the independent recalculation gives the `Theta=0.5` HNC MAE 0.0586274302051
and max absolute difference 0.418977988.

The two source papers are related and share simulation data. This mapping
example uses only 4982 Fig. 2b and 2d. Record 5025 Fig. 7 is used solely for
verification of the separately reported baseline rows, not as a second
experiment or an independent replication. Points across wave numbers may
share MC trajectories; no p-value or effective sample size is inferred.

## Reproduce

From the `PC-6299` directory, with Python 3 and internet access:

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 -B quantum/fetch_inputs.py download --dir quantum/independent/inputs
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 -B quantum/independent/check_mapping.py \
  --input-dir quantum/independent/inputs \
  --manifest quantum/manifest.json --baseline quantum/baseline_metrics.csv \
  --output-dir quantum/independent/reproduced
```

Alternatively supply any directory containing the manifest-verified tables
with `--input-dir`; no private path is embedded in the program. The download
script checks all 38 files from both records; this independent program needs
and rechecks the seven listed in [validation_summary.json](validation_summary.json).
See [LOG.md](LOG.md) for the commands actually run and the result.

## Sources

- Kalkavouras et al., *Dielectric formalism of the 2D uniform electron gas at
  finite temperatures*, arXiv:2601.14989v2, especially Sec. II, Fig. 2,
  Sec. III A and Appendix B: <https://arxiv.org/abs/2601.14989v2>.
  The source PDF used has SHA-256
  `5667dd42ae7149bbc515e628cb6eb291d65af4d5d0102491e02e5c781fe7fd40`.
- Dornheim et al., *Ab initio path integral Monte Carlo study of the 2D
  uniform electron liquid at finite temperatures*, arXiv:2607.11406,
  especially Sec. III B/D and Fig. 7: <https://arxiv.org/abs/2607.11406>.
  The source PDF used has SHA-256
  `456e8583e42d0cf31da050e711f10641e2a9020118f750c751c08d5894090bb8`.
- Data deposits (CC BY 4.0): RODARE 4982,
  <https://doi.org/10.14278/rodare.4982>, and RODARE 5025,
  <https://doi.org/10.14278/rodare.5025>. Their metadata say the tables follow
  the plots' units and conventions; the input hashes are recorded in
  `../manifest.json` and the validation output.
