# Independent audit: weighted Kendall rank bounds and tipping points

Completed 2027-01-01 ~12:51 UTC. Independent brute-force code and aggregate output are `rank_bruteforce.py` and `rank_results.log`. Independent checks of the actual source-table witnesses are `rank_actual_witness.py` and `rank_actual_witness.log`. The tested submission files are `verify14240_rank.py` SHA-256 `c8726fd4ec53b7bea4bda27924b0018f12d6d99233c2fe015c64543704406bfe` and `verify14240_threshold.py` SHA-256 `327dd075bd6f5e4ae7a3290ca87a4c0672bedc6e64cfcb8bc026b1030b10566f`.

## Immediate findings

For **409** small test cases, independent enumeration of every weak ordering of the missing values, including ties with observations and with one another, agrees with `verify14240_rank.py` at Γ=1, 3/2, 2 and 3: **1,636 exact endpoint comparisons**. Coverage includes 361 cases with tied x, 274 with tied observed y, 189 with at least two missing values and 70 with three missing values. In 138 additional tests a grid that also includes an interior weight gives the same extrema. All 1,636 outcomes agree when missing ranks are forced to be strict; negative extrema are included. This is not a proof for all cases, but it supports the derivation.

The function `first_zero` in `verify14240_threshold.py` is **not a general-purpose quadratic root routine**. A valid rank example is x=(0,1,2,3,4), observed y=(4,3,2,1) for the first four and one missing y. Its first tipping point is Γ=3/2, attained by the linear numerator `4t−2`, t=Γ−1; the routine raises `AssertionError` at its nonzero-quadratic assertion. Another valid example x=(0,1,2), y=(2,0,1) has first tipping point Γ=2 with polynomial `t²−1`; the exact root lies on the 10⁻¹⁰ grid, so the routine raises at the strict lower-bracket assertion. The production four thresholds have separate asserted nonzero quadratic, positive discriminant and strict-bracket checks; a failure on these synthetic inputs does **not** by itself invalidate the actual four certificates. Narrow the declared domain or handle linear roots, exact grid roots and tangencies explicitly.

The separate threshold enumeration explicitly assumes **distinct observed depths** (`read_pdf` asserts this for both actual low bands). It builds the observed pair sign from x order alone, so it cannot be generalized to tied observed y without changing the pair score. E.g. x=(0,1,2), y0=y1 with y2 missing has gamma-one sharp interval [−2/3, 2/3]; a routine that gives the tied observed pair a positive sign instead obtains a spurious +1/3 contribution and can report maximum 1. The actual two low-energy input columns assert all 16 observed depths distinct. The rank-bound routine does handle tied observed y in the tested cases.

`bounds()` in the rank verifier also raises `IndexError` if **every** y is missing, because its gap array contains an invalid second gap for zero observations. The actual reported analyses have observed values in each band; this is a generic edge-domain restriction, not an observed-data failure.

The small-case threshold check enumerated all weak rank completions and independently built each corner's numerator polynomial using pairwise products. On 25 cases with strictly negative Γ=1 maximum and a finite root, `first_zero` produced 12 correct certificates and raised assertions on 13 edge cases, including the linear-root and exact-grid-root examples above. The code also rejects an abstract tangential zero such as `−(t−1)²`; in that case a sign-change bracket is inappropriate. These exceptions expose unsupported general inputs. The four actual HEL1OS certificates each have a positive quadratic coefficient, strictly positive discriminant, and a non-grid root; their asserted rational sign brackets pass. The project now states these restricted conditions in `rank_derivation.md` rather than claiming a general root solver.

## Independent checks on the reported data

Using the author's independently parsed TeX table, I reconstructed **all 256** saved extrema witnesses (32 analysis records × 4 Γ values × both extrema) and recomputed each numerator and **one shared denominator over every unordered pair** with exact Python `Fraction` arithmetic. All match `solar-rank.json`; this checks witness feasibility and values, not global optimality by itself. At Γ=2, the directly reconstructed maxima are:

| Band | 17 with any P1 | 18 listed, including counterfactual No QPP |
|---|---:|---:|
| 8–11 keV | −29/269 | −1/19 |
| 11–14 keV | −20/247 | −13/293 |

I independently recomputed the four Γ=2 witnesses from the threshold script's separate full-order slot format. Using a nearby allowed rational Γ, I also reconstructed a feasible completion/weight assignment for each threshold, and its numerator polynomial exactly matches the reported one. All four polynomial signs are negative at the stated rational lower bracket and nonnegative at the upper bracket:

| Band | Events | Numerator in t=Γ−1 | First Γ, approximately |
|---|---:|---|---:|
| 8–11 | 17 | `13t²+t−41` | 2.73786203673 |
| 8–11 | 18 | `18t²+3t−38` | 2.37202076638 |
| 11–14 | 17 | `15t²−37` | 2.57056253192 |
| 11–14 | 18 | `15t²+9t−38` | 2.31967074843 |

The global first-root claim additionally relies on the audited threshold program's exhaustive comparison of **all** allowed strict placements and weight corners. I reviewed that computation and its exact certificate logic; my separate brute-force script exhausts small cases, not the full 18-event configuration. Assigning a hypothetical QPP rank to the event explicitly marked No QPP remains a counterfactual stress test.

## Mathematical and numerical audit

For fixed ranks and all other weights, write `N=A w_i+B` and `D=C w_i+D₀` with `D>0`. The derivative of `N/D` has fixed sign, so moving any one weight to an endpoint cannot worsen the chosen extremum. Repeating yields a vertex. The denominator must retain **all** pairs, even ties: for x=(1,1,2), y=(2,1,1), Γ=1, the numerator is −1 and the denominator is 3, so τ-a is −1/3, not −1.

For a fixed set of weights, the score change for placing one missing y in a different gap is a weighted sum of signed x comparisons. As missing x increases, the difference between the gap-score functions is nondecreasing in the gap. Therefore leftmost maximizing gaps can be chosen in nondecreasing x order (and minimizing gaps in the reverse order), allowing the missing–missing pairs to achieve their matching extremum too. Equal x makes the corresponding pair contribute zero. Within a tied y block, two opposite infinitesimal orderings of the missing values, leaving any tied observations tied, average to the tied score. Since the denominator is unchanged, a weak completion cannot improve on both strict perturbations. This establishes the treatment of missing ties for the stated finite-data domain.

For sign alone, the denominator is strictly positive, so a nonnegative score exists iff the numerator is nonnegative; this does **not** allow optimizing the numerator and denominator separately when reporting the size of τ. At a weight vertex write `w_i=1+t e_i`; the numerator is an integer polynomial `A t²+B t+C`. Retaining only the greatest A for the same (B,C) preserves the pointwise maximum when `t≥0`. The root script checks every retained polynomial at its chosen root with exact integer comparisons, and the recorded witnesses attain zero there. Every all-one completion is strictly negative in the actual four cases. For any smaller Γ, the root-box multi-affine interpolation gives a positive coefficient to the all-one vertex; thus the numerator is strictly negative throughout that smaller box. This conclusion is conditional on the actual observed 16 distinct low-band depths and the enumerated missing events, not a statement about unlisted flares.

For the rank script's asserted `n≤18` and rational Γ with numerator and denominator at most 100, the scaled pairwise denominator is at most `C(18,2)·100² = 1,530,000`; `|numerator|≤denominator`. Its integer cross-products are therefore at most `2,340,900,000,000`, safely inside signed 64-bit arithmetic. Distinct possible candidate fractions differ by at least `1/(1,530,000²)≈4.27e−13`, well above double-precision rounding near magnitude one, and the code additionally verifies the selected maximum by integer cross-multiplication. This bound does not apply if the program's declared limits are removed. Python `assert` statements carry key checks, so do not run the certificate with optimization flags that disable assertions.

## Reproduction in a clean package

From the `PC-14240` package root, with NumPy/SciPy installed and the documented pinned author-source archive downloaded to `baseline/.local/arxiv-source`:

```sh
OPENBLAS_NUM_THREADS=1 python -B survey/rank_bruteforce.py --program submission/verify14240_rank.py --threshold submission/verify14240_threshold.py --random-cases 400 --output survey/rank_results.json
OPENBLAS_NUM_THREADS=1 python -B survey/rank_actual_witness.py --source baseline/.local/arxiv-source --rank-json submission/solar-rank.json --threshold-json submission/solar-threshold.json --rank-program submission/verify14240_rank.py --output survey/rank_actual_witness.json
```

These commands do not read `issue.md`, an outer checkout, or external project files. `rank_actual_witness.py` imports the adjacent `survey/independent_check.py`; the source archive itself is an explicit external input and its hash is checked. Results are finite-data and model-conditional; the numerical outputs do not establish a measured inverse-probability bound or intrinsic population trend.

I also copied only those scripts, their adjacent parser, the two recorded JSON outputs and the pinned author-source archive into a disposable isolated directory, without `.git`, `issue.md`, credentials or `PYTHONPATH`. Both checks passed there: 1,636 extrema comparisons, 138 interior-weight comparisons, 256 real-data witnesses, and all four actual root witness polynomials. The 13 documented assertions for generic threshold edge cases were reproduced and reported as such. See `rank_replay_clean.py` and `rank_clean_replay.log`. From the package root it can be repeated with:

```sh
OPENBLAS_NUM_THREADS=1 python -B survey/rank_replay_clean.py --package . --source baseline/.local/arxiv-source --output survey/rank_clean_replay.log
```
