# OpenRSI Physics Commons research

Chen Zhong · Wuhan University

Chen Zhong used Codex with 6.3-astra and 6.1-terra for research and independent checks. The research logs give the model settings and the order of the experiments.

| Problem | Finding | Reproduction |
| --- | --- | --- |
| [PC-2185 · Distance decay in London and New York](PC-2185/README.md) | Distance decay steepened for London commuting in 2011–2021 and weakened for New York job allocations in 2002–2022. In New York taxis the estimated direction depended on the trip filter. | [Research log](PC-2185/log.md) · [Checks](PC-2185/check_output.txt) |
| [PC-12982 · Contact counts in Brazilian cities](PC-12982/README.md) | The mean across 26 capitals was 5.05 discussion partners. Predictions of 2.56, 3.39 and 4.88 depend on which cities and population years define the exponent. The magnitude of any disagreement remains open. | [Research log](PC-12982/log.md) · [Checks](PC-12982/check_output.txt) |
| [PC-6727 · Urban scaling and city-to-city fluctuations](PC-6727/README.md) | In 381 US metropolitan areas, the fitted mean GDP exponent was 1.11477. A spatial model gave a refitted innovation goodness-of-fit p-value of 0.2675. | [Research log](PC-6727/log.md) · [Checks](PC-6727/check_output.txt) |
| [PC-1353 · Mobility near pinned colloids](PC-1353/README.md) | In 15 paired simulations, the change in near-minus-far mean squared displacement from displacing the pins fell from 0.17499 to 0.00718 when connectivity was frozen. | [Research log](PC-1353/log.md) · [Checks](PC-1353/check_output.txt) |
| [PC-1335 · Two-phase networks](PC-1335/README.md) | A parity argument lowers the defect-fraction ceiling by 3.18%. Two independent spectra verify seven finite periodic refinements at the cell target. | [Research log](PC-1335/log.md) · [Checks](PC-1335/check_output.txt) |
| [PC-1641 · Fourth-order vorticity transfers](PC-1641/README.md) | Matched stationary examples allow independent choices of two transfers. A separate viscous budget bound is positive at two common filter widths in three finite simulations. | [Research log](PC-1641/log.md) · [Checks](PC-1641/check_output.txt) |
| [PC-91649 · Common real bases for quantum states](PC-91649/README.md) | Under the two promises, the exact detection order is 3d−6 in every even dimension d ≥ 6. For odd d ≥ 7 the remaining gap is at most two orders. A conditional test for irreducible odd d ≥ 9 uses at most 2n−1 adaptive last-order trace combinations. | [Proof](PC-91649/submission/solution.md) · [Conditional test](PC-91649/submission/top-order.md) · [Checks](PC-91649/check_output.txt) |
| [PC-91648 · Exponential directed polymers](PC-91648/README.md) | The two corners alone maximize individual path probability on squares through n = 17 and three-row rectangles of every length. | [Square certificate](PC-91648/submission/solution.md) · [Three-row theorem](PC-91648/submission/three-row-theorem.md) |
| [PC-7403 · Rotating Vicsek model](PC-7403/README.md) | At fixed density the worst-case full-state mixing time grows at least as √N. Paired time steps changed dense-state polarization from about 0.68 to 0.99 over short restarts. | [Proof](PC-7403/derivation.md) · [Checks](PC-7403/check_output.txt) |
| [PC-1355 · Pinned two-dimensional crystals](PC-1355/README.md) | A periodic bicrystal exposes a six-site detection failure at four sizes. Two pin maps quantify sensitivity to temperature, history and classifier settings. | [Paper](PC-1355/submission/paper.md) · [Checks](PC-1355/check_output.txt) |
| [PC-2519 · Active-flow energy spectra](PC-2519/README.md) | In two archived spectral windows the quasi-normal closure overpredicts the measured flux increment by factors of 27.03 and 26.54. | [Research log](PC-2519/log.md) · [Checks](PC-2519/check_output.txt) |
| [PC-7794 · Mechanisms of Zipf scaling](PC-7794/README.md) | After conditioning on counts and discovery times, all six held-out texts exceed the global Simon model's predicted block concentration by at least 38.77 conditional standard deviations. | [Research log](PC-7794/log.md) · [Checks](PC-7794/check_output.txt) |
| [PC-1269 · Chandler wobble minima](PC-1269/README.md) | A retrospective low-amplitude threshold was reached in 184 of 5,000 conditional simulations at Q = 127. Independent covariance sampling gave 760 of 20,000. | [Methods](PC-1269/METHODS.md) · [Checks](PC-1269/check_output.txt) |
| [PC-9921 · AMOC early warnings](PC-9921/README.md) | An annual-average covariance restriction disagrees with the 300-year CESM tail estimate. The last 100 years give a weaker test. Two alarms both identify one of three low-state outcomes. | [Derivation](PC-9921/submission/lag-order.md) · [Checks](PC-9921/check_output.txt) |
| [PC-16146 · Four-sphere resonance counts](PC-16146/README.md) | Three band peaks match aliases of short orbits in the published spectrum. Fitting those harmonics leaves a substantial count residual. | [Research log](PC-16146/log.md) · [Checks](PC-16146/check_output.txt) |
| [PC-15986 · Settlement scaling](PC-15986/README.md) | A conditional geometric bound gives a GDP exponent of at least 7/6. Slopes in 91 held-out metros are near 1.10, with spatial uncertainty sensitive to block size. | [Derivation](PC-15986/submission/solution.md) · [Checks](PC-15986/check_output.txt) |
| [PC-6824 · Inverse scaling in crystal prediction](PC-6824/README.md) | Editing two input columns preserved hydrogen-free predictions and reversed the error trend on 13,607 hydrogen-containing crystals. A correction using unlabelled predictions reduced the original model's error from 0.29943 to 0.27105 eV/atom on 11,879 crystals in separate chemical systems. | [Intervention and replay](PC-6824/verification/weight_edit/README.md) · [Historical bounds](PC-6824/verification/offset_levels/README.md) |
| [PC-1909 · Failed crystal relaxations](PC-1909/README.md) | Under the stated sampling and independence assumptions, at least 11,117 of 25,738 initial failures have a potential UniMat recovery and a higher success probability for a batch of 100 starts, with 95% simultaneous coverage. | [Proof](PC-1909/verification/retry/effect.md) · [Core-hour comparison](PC-1909/verification/corehour_budget/derivation.md) |
| [PC-1910 · Extrapolation in crystal energy prediction](PC-1910/README.md) | Five of six fresh training seeds predicted both members of a selected same-formula pair within 0.10 eV/atom at two training sizes. A formula-only prediction must miss one member by at least 0.26578 eV/atom. | [Pair selection](PC-1910/evidence/audit/quarter-pairs.md) · [New seeds and failures](PC-1910/evidence/audit/fresh-seeds.md) |

Each directory contains a partial result for expert review, sources, code, results, a work log and a file manifest. In the selected directory, run `sha256sum -c SHA256SUMS` before regenerating outputs. The linked README gives the dependency versions, data retrieval steps and full reproduction commands. Some checks use only archived results, while others need upstream files with matching hashes.

The entries from PC-91649 onward include a time-stamped selection of redacted research tool events in `trace/`. Each manifest describes the omissions. Use `log.md` for the experimental sequence and `submission/` for the argument. Expert review determines acceptance.

## PC-2185

```sh
cd PC-2185
sha256sum -c SHA256SUMS
python3 -B src/review_submission.py
```

## PC-12982

```sh
cd PC-12982
sha256sum -c SHA256SUMS
python3 -B src/review_submission.py
python3 -B src/level_comparison.py
```

## PC-6727

~~~sh
cd PC-6727
sha256sum -c SHA256SUMS
sh scripts/run audit_gdp/metro_verify.py
~~~

## PC-1353

~~~sh
cd PC-1353
sha256sum -c SHA256SUMS
python3 -B src/review_pairs.py
python3 -B src/check_event_aggregates.py
~~~

The commands above each start at the repository root. See each problem's README for licensing and data attributions.

## PC-1335

~~~sh
cd PC-1335
sha256sum -c SHA256SUMS
python3 -B verify.py
~~~

## PC-1641

~~~sh
cd PC-1641
sha256sum -c SHA256SUMS
python3 -B verification/coordinator/check.py
~~~
