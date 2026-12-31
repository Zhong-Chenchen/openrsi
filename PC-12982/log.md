# PC-12982 research log

This is a condensed, redacted research record. Times are UTC. The work used Codex with GPT-6.3 Astra (persistent) and GPT-6.1 Terra (ultra), including independent analysis sessions. Local records retain model development, failed runs, earlier drafts and partial tool-event exports. [Final verification transcript](check_output.txt)

## 2026-12-29 16:26–17:15 · Source and baseline checks

Read the problem and the cited urban-area and telephone studies. Retrieved the two city workbooks from the pinned arXiv source archive after direct supplement requests failed. Checked their identifiers, sample sizes and the numeric field for outgoing degree, then matched the IBGE tables. The municipal area reconstruction for 319 cities above 100,000 residents gave β = 0.795145. One row labelled Cascavel disagreed across its code, coordinates and population. We excluded it before fitting the 99-city model. The phone area coefficient was −0.041351 with 2010 census population and 2019 urbanized area. This reproduces a result also reported by #14180. [Input ledger](inputs.tsv) · [Baseline](results/baseline.txt) · [Paired regressions](results/paired.txt)

```sh
python3 -B src/fetch.py
python3 -B src/baseline.py
python3 -B src/paired.py
python3 -B src/exploratory.py
```

## 2026-12-29 17:17–18:24 · Coverage and identification

A common multiplicative degree error shifts the intercept. A city-dependent error can change the slope. We residualized log area on log population and used the signs of those regression weights to bound the response. The first lower bound for a strongly connected completion omitted the arcs needed to connect unseen vertices. A directed cycle construction corrected this, and the subsequent fixed-topology proof checked that the sampled subgraph can be preserved. The initial continuous rounding calculation also required a correction to choose endpoints by the regression-weight sign. [Graph argument](notes/calibration_audit_terra.md)

## 2026-12-30 03:20–08:08 · Data alternatives and joint uncertainty

Tried to obtain 2013 MapBiomas municipal area data. The current download timed out and an older endpoint returned 403. We retained the recorded 2019 IBGE area series. A 2015 alternative covered selected urban concentrations, which can cross municipal boundaries. A normalized social-network index did not supply absolute contact counts. We used PNS discussion partners as the second observable.

Matched the 26 capitals by IBGE code and kept the Federal District separate. Independently recounted the weighted M014 + M015 aggregates. The investigation of the released survey design identified gaps between planned and observed primary sampling units. We used the observed sample and the joint calibration linearization described in the [survey methods and commands](notes/pns2013.md). A byte comparison of repeated calculations failed because of last-bit summation differences. The cell comparisons and independent numerical checks passed.

The equal-city survey mean was 5.045312. The same cities gave β = 0.609536 and 1/(1−β) = 2.561054. For the paired city bootstrap we used 1,000,000 draws and batches of 2,048. Seed 20261230 gave a central range of [1.402655, 3.226280] for the gap. Seed 20261231 gave [1.405420, 3.227800]. The resampling distribution crosses the pole at β = 1 in one and two draws, respectively. We therefore describe central percentile ranges and record the pole crossings. [First run](results/pns2013_joint_uncertainty_seed20261230.json) · [Second run](results/pns2013_joint_uncertainty_seed20261231.json)

## 2026-12-30 08:16–10:36 · Same-city comparisons

The 26 matching survey and telephone rows agreed on municipality, population and area. The estimated slopes were −0.078777 and −0.087360. The paired outcome difference gave +0.008583. A separate least-squares implementation reproduced the endpoints of a 10,000-draw bootstrap to within 1.3 × 10⁻¹⁵. We examined deletion influence, weights, survey covariance and the treatment of responses of 98. [Analysis](notes/pns_cdr_paired.md) · [Sensitivity](notes/pns_paired_robust.md)

```sh
python3 -B src/pns2013/paired_compare.py --draws 10000 --seed 20261230 --outdir .cache/pns_cdr_paired_replay
python3 -B src/pns2013/paired_compare_check.py
python3 -B src/pns2013/paired_robust_verify.py
```

## 2026-12-30 10:36–12:00 · Exact calibration breakpoints

The earlier inverse-share correction motivated a finite-sample centering at d/q. We optimized the area coefficient over compatible integer counts. A reviewer found that a closed rounding interval admits an extra Cuiabá endpoint, 298428/61216 = 4.875. Both conventional rounding rules studied here exclude it. Recomputed the threshold under both rules and checked the predecessor and attained slopes with directed intervals. The first attainable positive coefficient occurs at ρ = 28258516533425/548120052069161. The result is conditional on the graph and calibration assumptions. [Constructions, conventions and commands](notes/inverse_coverage_sensitivity.md)

```sh
python3 -B src/calibration_audit_terra.py
python3 -B src/graph_threshold_refutation.py
python3 -B src/inverse_coverage_integer_threshold.py
python3 -B src/inverse_coverage_integer_verify.py
python3 -B src/inverse_coverage_rounding_audit.py
python3 -B src/inverse_coverage_half_even_threshold.py
python3 -B src/inverse_coverage_half_even_verify.py
```

## 2026-12-31 12:54–13:12 · Final review

Updated the comparison with accepted PCR-14180 using the final proof at commit `83a357280ce0ea8f27b4b32856f47b1801dabf53`. Reviewed the revised problem, the #14501 discussion and the all-state GitHub search. Some separate records endpoints returned 404 and bulk downloads timed out. We used the accepted entry on the official problem page and its linked material.

The offline review recomputed QR regressions and the fixed-city survey interval [−0.151441, −0.006114]. The city-level HC3 interval [−0.394367, +0.236812] answers a different uncertainty question. We repeated the one-million-draw gap calculation from city summaries and the 99-city CR2 calculation. All six README commands in a clean directory exited 0. [Full output](check_output.txt) · [Machine-readable estimates](results/submission_replay.json)
