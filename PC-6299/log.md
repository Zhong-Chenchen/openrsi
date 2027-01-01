# PC-6299 research log

## 2027-01-01T13:22:00+00:00 · Selection

At 2027-01-01T13:07:27.273736+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round13`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round13/refresh-20270101T130716Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-006299/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T14:05–14:08+00:00 · Independent start

Read the cached official participation instructions, problem page, solution issue template, and the problem's founding and review records. The authoritative task is the planar, neutralized **1/r** one-component fluid, not the two-dimensional logarithmic plasma. The review snapshot reports no accepted records or direct issues for this problem at 13:07 UTC. The related search identifies PCR-450 (a tapered-energy finite-size correction) and PCR-5139 (exchange free-energy bounds), which are different tasks; their records were read. The source papers arXiv:2601.14989v2 and arXiv:2607.11406 and both associated RODARE metadata and figure files are being checked. The papers distinguish a classical integral-equation HNC from a quantum static dielectric HNC; they are not to be conflated.

The sandbox command `curl -L --max-time 20 -sS https://openrsi.foundation/openrsi-physics/join.txt` failed with curl code 6, DNS resolution failure. An approved unrestricted retry (`curl -L --max-time 25 -fsS <same URL> -o official_join_live.txt`) also failed with code 6. Thus the 13:07 UTC snapshot can be checked but this failure cannot establish the current live status. Preserve this failure; no newer live finding is claimed.

The host reported Linux x86_64, Python 3.10.15 in the designated environment. Parallel delegated work was assigned to literature, classical HNC, and periodic simulation; numerical library threads are restricted to one per process. No new research result is claimed before a reproducible baseline is recorded.

## 2027-01-01T14:11:48+00:00 · Published quantum HNC/STLS baseline

Independently verified all 38 local input tables against both the RODARE record's file size/MD5 and our SHA-256 manifest (`quantum/fetch_inputs.py verify --dir <local-RODARE-tables>`; full output `quantum/verify_inputs.log`). A download mode retrieves exactly the same files from the public URLs recorded in `quantum/manifest.json`, with both digest checks. Source metadata and figure captions were opened: RODARE 4982 Fig. 2a–f corresponds to `(r_s,Theta)=(1,4),(4,4),(10,4),(1,1),(4,1),(10,1)`; RODARE 5025 Fig. 7 uses `r_s=30`, `N=34` and six temperatures. Published curves are quantum static dielectric HNC/STLS/RPA, not classical HNC.

Executed `python3 quantum/compare_published.py --input-dir <local-RODARE-tables> --output quantum/baseline_metrics.csv`. This reuses the **published** theory curves, linearly interpolates the 201-point curves to each PIMC shell with `0 < q/q_F <= 6`, and reproduces 39 theory-versus-data rows (particle sizes are reported separately). This is a quantitative recreation of a published-curve baseline, not an independent numerical solution of its equations. For `r_s=10, Theta=1, N=34` the HNC and STLS mean absolute deviations are 0.0247672 and 0.0286412 respectively; for `r_s=30, Theta=0.5, N=34` HNC gives 0.0586274 mean absolute and 0.418978 maximum absolute deviation, consistent with the paper's stated failure at strong coupling. The figures use nonuniform shell positions, so these are shell-weighted, not uniform-q errors; PIMC bars and numerical finite-size bias are not an independent-error model. Source inputs are shared across the two papers and no overlapping point is counted as a second experiment.

## 2027-01-01T14:18+00:00 · Classical HNC baseline and prior art

The independent classical solver in `baseline/` solves the split long-range OZ/HNC equations for the correct 1/r fluid, with a discrete Bessel-zero Hankel transform. At Γ=90 the `N=2048, R=40a, alpha=1` fixed-point residual was 6.18e-10; interpolation gives `g` peak 2.05967 and `S` peak 2.26985. Refinement and an independent FFTLog forward transform were checked as documented in `baseline/README.md`; a complete independent FFTLog nonlinear solve failed and is explicitly retained as such. The 1978 Gann–Chakravarty–Chester report also tabulates classical HNC and MC; only its indexed OCR was accessible, and scanner ambiguities prevent treating any particular row as visually verified. The inexact agreement is a provisional prior-baseline comparison, not proof of a physical MC bridge.

The independently opened 2010 Dharma-wardana paper already inverted an effective bridge for a mapped quantum electron liquid; that mapping includes non-Coulomb short-range and Pauli terms, and it is not this task's classical 1/r OCP. Do not claim the first 2D bridge extraction. The literature audit in `literature/` identified 25 exact-at-printed-precision PIMC curve pairs, plus shared trajectory uncertainties and inconsistent rs labels in two source figure captions. Treat whole distinct states as holdouts, without claiming undocumented random-seed independence. The NASA report scan, source record, retrieval attempts, and OCR limitations are documented there.

## 2027-01-01T14:22+00:00 · Search and source provenance

The earlier recorded related-work query was `Coulomb classical planar liquid bridge function HNC PIMC electron liquid`; the literature audit additionally attempted a public web keyword search that returned unrelated hits and does not constitute a complete or current issue listing. Its exact query syntax is not preserved in the written audit. The audit accessed indexed text of the Gann report and the 2010 mapped-bridge paper, with the limitations in `literature/FINDINGS.md`. Direct live searches remained unavailable. `literature/access_provenance.jsonl` retains relevant dated source-download successes and failures from the earlier refresh, including the 38 table downloads.

## 2027-01-01T14:24+00:00 · Independent quantum mapping audit

An independent Decimal implementation verified all 39 published-curve baseline rows and the nonmatching Fig. 7 temperature orders. At `(r_s,Theta)=(1,1)` and `(4,4)` the naive thermal classical map gives the same Γ=1. At `q/k_F=2.41545`, the deposited PIMC values are 0.947743 (N=14, actual point) and 0.909191321 (N=54, linear interpolation), a difference 0.038551679. At the second state N=34 gives 0.908417593. These data challenge a Γ-only quantum mapping, but N is unmatched, the N=14 finite-size error is unknown, and interpolation error is not bounded; no thermodynamic-limit theorem or new PIMC simulation is claimed. Endpoint envelopes are conditional, not a confidence interval. Full independent code, source hashes, detailed assumptions, and tabulations are in `quantum/independent/`.

## 2027-01-01T14:27+00:00 · Scope frozen for delivery

The user requested immediate closeout, with the contribution limited to the checkable baselines and qualified Γ-only mapping counterexample. The Γ=10 exploratory joint inversion first gave an inadmissible `g_min≈-0.192`; its modified soft-constraint version still gives `g_min≈-0.001695`. The latter was chosen after the initial holdout scores had been seen, and its Γ=36 direct closure overflowed before continuation. All attempts are retained in `inversion/`, but no physical bridge extraction or general improvement is claimed. The classical simulations, two-seed and two-size checks, and successful short replay are documented in `simulation/`; historical scan tables remain provisional OCR.

The mapping comparison involves **different** `(r_s,Theta)` pairs, `(1,1)` and `(4,4)`, with the **same Γ=1**. They cannot consistently be described as having the same `(r_s,Theta)`. Final issue consents and the eventual materials URL are intentionally left for the coordinator, per instruction.

## 2027-01-01T14:36+00:00 · Clean staged-tree replay

Created a clean staged-tree copy with `git checkout-index --all --prefix=.replay/tree/` and supplied its own local copies of the 38 public input tables and two metadata documents, without access to the outer source directory during the replay. From that clean tree ran `PYTHON=<Python-with-NumPy-and-SciPy> sh replay.sh quantum/inputs`; its complete 152-line output is `check_output.txt`, exit code 0. The run verified all input hashes, regenerated the published baseline byte for byte, independently reproduced all 39 rows and the mapping example, rebuilt the C++ Ewald simulation and ran its short checks, solved four classical HNC states, and reran the exploratory inversion including its logged direct-solve failures. Selected HNC arrays and inversion diagnostics matched the retained results within stated tolerances. This is an author replay, not an official checker or a full repetition of all long production simulations.

The first `git diff --cached --check` flagged retained CSV files because their original standard-library record terminators are CRLF. Rather than rewrite these intermediate files or change their hashes, `.gitattributes` marks carriage returns at CSV line ends as valid; the same check then passed. Full papers, local executables, Python caches and replay inputs are not staged. No posting or push was performed.

## 2027-01-01T14:40:21+00:00 · Closeout verification

The reviewed local research commit is `d8b5ad02ed85d44fd2501f126391a5e7647d865e`. Its `check_output.txt` records the successful clean staged-tree replay described above; the final changes after that replay were documentation and log updates. Both `git diff --check` and `git diff --cached --check` passed, and the tracked working tree was clean at this checkpoint. Git-ignored local intermediates remain in `.replay/`, `baseline/__pycache__/`, `quantum/__pycache__/`, and `simulation/mc`; they were retained and are not included in the commit. No publication or push was made.

## 2027-01-02T00:10+08:00 · Astra constrained OZ rerun and direct block audit

Reran `inversion/run.py` with the designated `python3`, one BLAS/OpenMP thread, and all retained inputs. The negative-g penalty scale was tightened from 0.002 to 0.00005 and the least-squares cap raised from 200 to 5000. The primary λ=0.1 fit reached min(g)=-1.493007e-6 on r≤6.5. Its held-out Γ=5 RMSE changed from HNC 0.0285305 to bridge 0.0250929 for g and 0.0439292 to 0.0410121 for S. On Γ=36,N=100 it changed 0.1234531 to 0.0428555 and 0.1622901 to 0.0513626. The direct Γ=36 closure still failed with `(34, 'Numerical result out of range')`; ten bridge-amplitude continuation stages converged with residual 8.58e-11.

Reran `inversion/extra_checks.py` without changing coefficients. At Γ=10 the bridge/HNC RMSE ratios were 0.5091 (g) and 0.6505 (S) on a second N=64 seed, and 0.4748 and 0.7094 on N=100. At Γ=36 they were 0.3793 and 0.3972 on a second N=100 seed, and 0.3965 and 0.4184 on N=64.

Added and ran `inversion/direct_block_inversion.py`. It excludes k<2 because c_s inversion scales as 1/S², fits each of ten paired Γ=10 blocks separately over 2≤k≤6.5, and forms B only for 1.2≤r≤4.5 and g>0.1. Probe means ± descriptive block SEM are B(1.51)=0.015±0.066, B(1.98)=0.199±0.021, B(2.49)=0.066±0.036, B(3.00)=-0.024±0.024, B(3.50)=0.004±0.021, B(4.01)=-0.009±0.009. The direct block-mean curve differs from the regularized operational bridge by RMSE 0.201731 on 1.5≤r≤4.0. This independent audit is retained as a model-dependence warning. It uses paired observables from one trajectory and is not a confidence interval or thermodynamic-limit bound.

## 2027-01-02T00:17+08:00 · Strict positivity fit frozen before blind simulation

To remove the remaining negative fitted g, added `inversion/positive_fit.py`. It reuses the preregistered λ=0.1 objective and imposes SLSQP inequalities g(r)≥1e-8 on every Bessel-grid point with r≤6.5. The fit converged in 13 iterations with objective 0.9475644004, min(g)=1.0000018e-8, min OZ denominator 0.79107276, training g RMSE 0.02362012 and S RMSE 0.04234285. Coefficients and `positive_fit.json` were written before any new simulation. This frozen model is the one used for the blind Γ tests below.

## 2027-01-02T00:22+08:00 · Round-16 status refresh

Read `../research/submission-refresh/round16/refresh-20270101T160427Z/review.json`. The direct refresh checked 2027-01-01T16:05:06Z and reports `PC-6299` status open with no accepted result, record, thread or issue. README and issue notes now use this current local status evidence. Earlier 13:07 UTC snapshot and DNS failure are retained as historical provenance.

## 2027-01-02T00:25+08:00 · Freeze/continuation ordering audit

The freeze commit `17d2555` contains the strict-positive fit code, coefficients, objective, positivity floor, OZ denominator, and training RMSE, but it intentionally predates and does not contain the later Γ=20/60 blind metrics. Those blind Γ values, analysis windows and RMSE definitions are recorded in the subsequent commit `7f9fd80`. The Ewald blind data were generated first, then `blind_predict.py` attempted direct closures and recorded overflow at both Γ values, and only then ran the fixed ten-stage continuation. Thus no continuation outcome or blind score was available when the fit was frozen. The strict fit used the same g score window 0.8≤r≤5.5, S window 0.5≤k≤7, and B_G=(G/10)B_10 scaling documented in `inversion/README.md`.

## 2027-01-01T16:49:38.964535+00:00 · Coordinator audit and reweighting result

The older verifier could substitute its expected output when the test replay was missing. Removed that fallback and added required state, block, finiteness, residual and fit checks. The initial midpoint result is preserved. The new table uses inversion/run.py metrics, 94 annular bins and 152 k shells at the stated cutoffs. Four-node quadrature and a separate knot-by-knot Simpson calculation both give positive gains in all 32 block comparisons. The affine difference-of-MSE identity extends this to any convex average of recorded blocks. The largest disagreement across scoring integrations is 2.67e-6. These are fixed-data statements.

Commands used from this directory with OMP_NUM_THREADS, MKL_NUM_THREADS, NUMEXPR_NUM_THREADS and OPENBLAS_NUM_THREADS set to 1:

    python3 -B inversion/positive_fit.py --out .replay/strict
    cmp .replay/strict/positive_fit.json inversion/results/positive_fit.json
    cmp .replay/strict/positive_coefficients.csv inversion/results/positive_coefficients.csv
    python3 -B inversion/blind_predict.py --out .replay/score/blind_predictions.json
    python3 -B inversion/check_transfer.py .replay/score
    PYTHON=python3 sh replay.sh INPUT_DIRECTORY

The two fit files matched byte-for-byte. The direct solves again overflowed and the ten-stage route succeeded at both couplings. The initial score output was copied into inversion/results/transfer.json. In a separate export, all 38 public inputs and two metadata documents passed verification, followed by the synthetic inversion, paired Ewald identities, strict refit and transfer comparison. Full standard output and errors are in check_output.txt. See submission/transfer.md for the simulation commands and block minima. Earlier reference outputs are kept in the research Git history.

## 2027-01-01T17:14Z · Independent N=100 blind extension

To move beyond the original single-size blind chains, I ran the frozen
positive-grid bridge at N=100 with independent seeds 62992101 (Gamma=20) and
62996101 (Gamma=60). The fit, coefficients, basis, taper, score windows and
continuation route were unchanged. Gamma=20 used 3000 burn, 10000 production,
stride 50 and 1000-sweep blocks. Gamma=60 used 1000 burn, 3000 production,
stride 50 and 500-sweep blocks, matching the prior coupling-specific protocol.

The new Ewald outputs pass density-vs-pair S identities below 2e-14 and Python
snapshot energy checks at 8.61e-9 and 8.54e-9 total-energy difference. Their
block analyses are in `simulation/blind_g20_n100_s62992101_analyze.log` and
`simulation/blind_g60_n100_s62996101_analyze.log`. The frozen predictions and
exact spline audit are in `inversion/results/frozen_n100/report.json` and
`inversion/check_transfer.py`. N=100 bridge/HNC RMSE pairs are 0.027465/0.077031
and 0.048409/0.100710 at Gamma=20 for g/S, and 0.069049/0.171806 and
0.123942/0.246489 at Gamma=60. Every one of the 32 block gains is positive,
with smallest gains 0.002842, 0.004421, 0.019964 and 0.031869 in the four rows.

The direct closure failed at both new couplings with the same numerical-range
error and the unchanged ten-stage continuation converged. The test remains a
finite N=100, one-chain-per-coupling extension. N=64-to-N=100 g RMS differences
are 0.030786 at Gamma=20 and 0.045713 at Gamma=60, with pointwise differences
of the same order as combined block SEMs. This supports cross-size persistence
of the fixed-data improvement while leaving finite-size and thermodynamic-limit
identification open.

Reproduction commands:

    simulation/mc 20 10 10 62992101 3000 10000 50 1000 simulation/blind_g20_n100_s62992101
    simulation/mc 60 10 10 62996101 1000 3000 50 500 simulation/blind_g60_n100_s62996101
    PYTHONPATH=inversion python3 -B inversion/predict_frozen_n100.py --out inversion/results/frozen_n100/report.json
    PYTHONPATH=inversion python3 -B inversion/check_transfer.py inversion/results/frozen_n100 --predictions report.json

## 2027-01-01T17:20:16+00:00 · Consistent annular scores

The first N=100 draft combined midpoint g RMSEs with annular block gains and carried over the N=64 shell count. The displayed table is now generated solely from the annular dictionaries of transfer.json and frozen_n100/report.json. At N=100 there are 232 shells, and the g RMSEs are 0.077236056 to 0.027595574 at Γ=20 and 0.172212382 to 0.069621188 at Γ=60. The separate piecewise-linear integral gives 0.077235348 to 0.027595268 and 0.172218470 to 0.069628358. This supersedes the midpoint labels in the prior transcript. No model parameters changed.
