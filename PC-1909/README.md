# PC-1909 research record

From PC-1909, run `python -B verification/advance-replay/replay.py` in the [recorded environment](verification/paired/DATA.md). A temporary copy passed all 10 offline commands and matched 17 archived checksums. [Full verification output](verification/advance-replay/standalone.log) · [Command manifest](verification/advance-replay/manifest.json)

## 770 paired trajectories and a test of clock rescaling

[New study and proof](verification/paired/README.md) · [Paired data and replay](verification/paired/DATA.md) · [Follow-up submission](issue-followup.md)

In the public Li₁₅Si₄ archive all 94 default-cap recoveries initially track two default updates per variant update on five observables. Among the 27 recoveries completed by frame 1,000, **16 reach a terminal structure more than 0.10 Å from every recorded default frame** even with same-species permutations, periodic images and translation in the common initial lattice. In 27 shared successes matched on atom count, initial volume and variant duration, 5 meet this criterion. An independent program checked all 1,540 path minima. The 100-frame restart rule's apparent gain on 23 pairs disappears in the full archive. The stricter two-window rule gains one previously known case.

This extends the [earlier AI-checked result](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784) with a mechanism test on real archived trajectories. The original failed GNoME trial structures remain unavailable.

This directory contains a reproducible partial result for Physics Commons PC-1909. The public GNoME papers establish that composition-only AIRSS batches can have very few converged structures across a 0.4–1.2 volume sweep, and explicitly say prospective analysis did not identify why. The inspected public GNoME release contains stable summaries and structures. The searches documented here did not locate failed-trial initial cells, VASP logs, failure labels or stepwise trajectories, so the available records do not establish a GNoME-specific first-failure diagnosis.

## Trajectory follow-up to issue #17784

The [trajectory follow-up](verification/trajectory_followup/README.md) freezes force and short-contact thresholds on a six-atom SiO2_03 discovery set and evaluates them on all 14 explicitly electronic-false six-atom SiO2_04 records and 28 same-size, initial-volume-matched controls. In the held-out batch, 14/14 electronic-false records cross the force threshold and 10/14 show a distinct-atom contact below 0.75 Å. The force rule also fires in 4/14 clean and 9/14 ionic-limit controls, while none of the 28 controls shows that short contact. Only 1/14 electronic-false paths shows a short contact at least five returned frames before its end. All 26 electronic-false records across both batches report malformed partial XML, so these observations do not locate the first failed SCF iteration. A separate oscillation rule also triggers on a clean SiO2 path, limiting its use as an early-stop certificate.

## Switching starting structures on the original AIRSS failure stratum

Yang et al. observed 231 UniMat successes in 309 sampled compositions with zero AIRSS convergence, using at most 100 proposals per batch. Exact finite-population inversion gives at least 17,904 potential UniMat recoveries in the 25,738-member failure group at 97.5% one-sided coverage under the stated random sampling design. After changing the starting generator, the previously successful group retains a success-rate advantage of at least 1.55 percentage points at 95% coverage.

A second calculation asks how many recoveries can reflect a real increase in the batch success probability. Fix the frame and protocols before the experiment and assume independent outcome pairs across compositions, with arbitrary dependence within a pair. At least **11,117** of the initially failed compositions both have a successful potential UniMat batch and have a strictly positive probability advantage. At least **5,866** have such a recovery with an advantage exceeding ten percentage points. A single 95% confidence statement covers these two counts and the other thresholds in the [derivation and complete table](verification/retry/effect.md).

A fresh AIRSS batch was unobserved. Under independence of paired runs and across compositions, allowing arbitrary composition-specific probabilities, we bound that retry using all 57,655 initial compositions. With a stationary protocol the lower bound on the net advantage of UniMat is 3,286 compositions (12.767 percentage points). Allowing AIRSS a 10-point probability improvement leaves a lower bound of 247. Each bound has at least 95% repeated-design coverage under its respective assumptions. This comparison fixes proposal count. The separate Cheon archive below supports a core-hour comparison and trajectory diagnostics.

[Derivation, assumptions and dependence counterexample](verification/retry/README.md) · [Exact calculations](verification/retry/retry.py) · [Independent verification](verification/retry/check.py) · [Full output](verification/retry/check_output.txt)

## Equal-budget starting-volume and composition results

### Equal core-hour finite-archive bound

The new `verification/corehour_budget/` audit uses the same eight-core Table 1 accounting for Li1Si1_02 and Li1Si1_03 and a common B = 414,500 archived core-hour budget. Under additive nonnegative slot costs, if the 02 full archive is covered by B, any uniformly selected 3,000 starts contain at least 2,853 clean exits and have expected clean count 2,911.8. For 03, 77 explicit ionic-limit rows leave M = 2,923 optimistic scoreable opportunities, and the reverse-suffix Markov proof gives `E[S_03] <= 2648.57` at `T_min = 510500`. With independent uniform permutations the lower bound for 02's clean count to exceed the optimistic 03 count is at least 0.97773735. Without independence it is at least 0.87087643. The proof, exact fractions, omitted-fee sensitivity and exhaustive N=5 permutation check are in `verification/corehour_budget/derivation.md`, `README.md` and `check_output.txt`.

An independent audit of the Cheon LiSi volume batches gives a finite-archive guarantee using planned suffix slots 1–2,000 at each nominal volume. At 320 Å³, 1,955 clean exits have a total of 1,058,294 recorded ionic steps. Reserving the full 2,000-step cap for all 45 other starts gives a total budget of 1,148,294 steps, sufficient in any start order. At 400 Å³, 47 ionic-limit records leave at most 1,953 possible successes even when every other error or unresolved record is credited as successful. At 560 Å³, 60 ionic-limit records leave at most 1,940. The calculation charges failures and requires no advance selection of successful starts.

For a 1,000,000-step budget, a sequential replay over 1,000 outcome-blind pseudorandom orders gives a median lower bound of 1,702 clean completions at 320 Å³. The deliberately optimistic comparator upper bounds have medians of 1,616 and 1,484 at 400 and 560 Å³. The 320 lower bound exceeds both upper bounds for all 1,000 sampled order pairs. The orders describe variation within this archive and the reported volume groups contain different random structures.

The companion audit compares known 15- and 18-atom cells from Li₂Si batch 02 with SiO₂ batch 04, each using eight cores and a 2,000-step cap according to Cheon Table 1. After assigning every unknown-size start adversarially, the Li₂Si clean-exit lower rate is 813/881 = 92.28%. The SiO₂ upper rate is 1,868/2,105 = 88.74%, even if every known non-ionic row is credited as successful. This is a size-stratified descriptive comparison, with differences in composition, initial structures and possibly other calculation settings.

The full methods, exact accounting, starting-symmetry sensitivity, input provenance, reproduction commands and limitations are in [verification/sequential_budget/README.md](verification/sequential_budget/README.md) and [derivation.md](verification/sequential_budget/derivation.md). The complete author verification output is [check_output.txt](check_output.txt). The official PC-1909 task has no machine checker. The same-composition batches use ionic steps as the budget unit, and they do not identify the GNoME-specific failure mechanism.

The final local replay on 2027-01-01 regenerated the core-hour proof, sequential checker, its independent seed-zero replay, the LiSi volume report and the 22,000-row Li15Si4 comparison. Outputs are in `results/final_replay_20270101/` with SHA-256 records. The core-hour output is byte-identical to `verification/corehour_budget/check_output.txt`, the sequential checker output is byte-identical to `check_output.txt`, the LiSi report is byte-identical to `verification/volume_equal_budget/report.txt`, and the Li15Si4 comparison is byte-identical to `verification/li15_budget/replay_compare_all_caps.txt`.

## Result supported by the public analogue

- Electronic failure is visible as a short trajectory with `Electronic convergence reached: False`, often malformed XML, and rapidly growing force or stress. In a same-composition SiO2_03 sample, force rose from 5.57 to 8,415.08 eV/Å, stress from 162.18 to 6,477.14 kBar and the minimum periodic pair distance fell from 1.85 to 0.246 Å over 23 frames.
- Ionic right-censoring is visible as `Electronic convergence reached: True. Ionic convergence reached: False.` at the explicit ionic cap. A same-composition SiO2_03 sample ran 2,000 steps and ended with force 3.09 eV/Å while the cell volume alternated near 32.08 and 25.45 Å³.
- A same-composition Li1Si1 volume series with eight formula units per cell gives intended-trial non-convergence rates of 2.94% at 320 Å³, 4.17% at 400 Å³ and 4.40% at 560 Å³. The comparison is post-hoc and batch sizes differ.
- Across 27 public Cheon summary files, the audit covers 116,200 planned starts and 113,092 completed rows. Blank-message clean rows number 75,090, ionic right-censored rows 19,268, explicit electronic-false rows 1,639, malformed or partial rows 16,018, finite-energy `Float overflow` warning rows 3 and job/error rows 1,074. The three warning rows are kept out of the clean count.

## Matched-start workflow audit

The `verification/li15_budget/` package replays five Li15Si4 batches on 800 shared identifiers. It compares archived ionic-step counts under the documented conservative accounting. At a 2,000-step cap, POTIM 0.8 has 781 clean terminations. The four comparator upper envelopes are 702, 686, 688 and 700. At an equal cap, the P lower curve is strictly above all four comparator upper curves on steps 73–77 and 79–2,000. At step 1,068, its 703 successes first exceed even the largest comparator upper bound at the full 2,000-step cap, which is 702. The adversarial comparator oracle reaches 764 distinct successes within 448,379 archived steps, and needs 449,591 for the next. The calculation is an ionic-step budget and does not represent equal CPU, SCF or memory cost.

Among the 98 default ionic-limit records, 94 finish cleanly in the POTIM 0.8 arm. The complete English derivation, exact formula-unit price threshold `0 < q < 9257/1829 ≈ 5.06124`, and blind comparison of all 22,000 group-cap rows are retained in `verification/li15_budget/coordination_README.md`, `coordination_log.md`, `compare_all_caps.py` and `replay_compare_all_caps.txt`.

The `verification/silica_audit/` package replays seven SiO2 summary audits, including missing-data bounds, normalized-volume windows, pair-identity checks and explicit cap distributions. It reproduces the copied coordination report byte for byte.

The `verification/li15_budget_independent/` package is a second Li15Si4 implementation. Its main audit and independent cost histogram match their copied source outputs byte for byte after local path normalization.

## Reproduction

All commands use Python standard library components unless stated otherwise. Raw third-party files are stored under ignored `sources/raw/` and source text under ignored `sources/text/`.

```sh
cd PC-1909
sh verification/retry/check.sh
sh verification/corehour_budget/check.sh > verification/corehour_budget/check_output.txt
python3 -B verification/sequential_budget/fetch_inputs.py
sh verification/sequential_budget/check.sh > ./pc1909-check.txt
diff -u check_output.txt ./pc1909-check.txt
python3 scripts/parse_cheon_summary.py > results/cheon_all_summary_stats.txt
python3 scripts/aggregate_summary.py > results/cheon_all_aggregate.csv
python3 scripts/cap_distribution.py > results/cheon_ionic_cap_distribution.txt
python3 scripts/analyze_one_trajectory.py sources/raw/SiO2_03_03_600873.json sources/raw/SiO2_03_03_101083.json sources/raw/SiO2_03_03_400866.json
cd verification/li15_budget
python3 baseline.py > replay_baseline.txt
python3 budget.py > replay_budget.txt
python3 work.py > replay_work.txt
python3 size_weights.py > replay_size_weights.txt
cd ../silica_audit
python3 audit_source.py > replay_silica_audit.txt
```

## Sources opened

- Merchant et al., *Scaling deep learning for materials discovery*, Nature (2023), DOI https://doi.org/10.1038/s41586-023-06735-9. The open Europe PMC XML and Springer supplementary PDF are retained locally with hashes in `sources/README.md`.
- UniMat, arXiv:2311.09235, https://arxiv.org/abs/2311.09235. Appendix 8 supplies the 57,655-composition AIRSS baseline and the 0.817 conditional-generation comparison.
- Cheon et al., arXiv:2012.02920v3, https://arxiv.org/abs/2012.02920. Sections 0.1.1, Methods and Table 1 provide the failure taxonomy, separation intervention and public trajectories.
- OpenRSI task and rules, https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/ and https://openrsi.foundation/openrsi-physics/join.txt.

## Limits

The Cheon results are a public analogue. They do not reveal the undisclosed GNoME failing compositions, seeds, initial structures, pseudopotentials, INCAR settings or VASP logs. The matched-start and SiO2 audits use archived summary rows and trajectory caps. They do not establish causal effects at equal wall-clock or electronic-solver cost. The official problem has no machine checker and remains expert-reviewed.

## Review record

[Earlier submission](issue.md) · [Follow-up](issue-followup.md) · [Follow-up trajectory](trace/) · [Research timeline](log.md)

The [research log](log.md) includes a final table of clean reproduction runs. The [trajectory](trace/) covers the earlier research and follow-up. Its [manifest](trace/manifest.json) describes the omissions. Commit identifiers in the experimental logs refer to local development history.
