# PC-1909 — Origin of systematic DFT relaxation non-convergence in ab initio random structure search for specific compositions

## 2026-12-29T16:23:51+00:00 · Local project initialization

The coordinating session read the [official participation rules](https://openrsi.foundation/openrsi-physics/join.txt) and fetched the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/). The official search export lists expert review and 0 direct accepted results. The coordinating session checked the contributions list and research graph. The downloaded export files matched the SHA-256 values in the 7,759-result manifest. These are time-specific observations.

The following read-only requests reproduce the initial checks. The coordinating session batched them with curl -fsSL --parallel --parallel-max 6 --max-time 80 --retry 2, caching each response separately. The shared cache is local and excluded from this repository.

~~~sh
curl -fsSL 'https://openrsi.foundation/openrsi-physics/join.txt'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/p/95.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons_contributions.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/index.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/graph.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/export/manifest.json'
curl -fsSL 'https://api.github.com/search/issues?per_page=100&q=repo%3AOpenRSI-Foundation%2Fphysics-commons%20is%3Aissue%20%22PC-1909%22%20OR%20%22PC-12982%22%20OR%20%22PC-2185%22'
~~~

The all-state GitHub query returned 10 hits across three labels, including incidental number matches. Exact-title matches for this problem follow.

No exact problem label in the returned issue titles. Check again by subject and before submission.

Initial stage only. Reproduce relevant baselines before attempting improvements. Keep the research and issue draft local.

## 2026-12-29T16:27:05Z–17:47:35Z · Source and package audit

I ran `python3 ../research/cache/find.py --site ../research/cache --show PC-1909` inside this repository. It returned `PC-001909`, title *Origin of systematic DFT relaxation non-convergence in ab initio random structure search for specific compositions*, status `partially_resolved`, verification `expert`, no accepted results, and the entry point to rerun failing and reliable compositions while recording whether electronic or structural relaxation fails first.

I read the local task package at `../datasets/physics-commons-git/tasks/PC-001909/`. `environment/task/task.md` states that this is an expert-reviewed V6 problem with no machine checker. `instruction.md` repeats that the answer must be reproducible and may be a partial result. `tests/README.md` confirms there is no `test.sh` or official checker. No task input files or failure trajectories are bundled.

The required local cache files read were `../research/cache/join.txt`, `p1909.html`, `founding.json`, `accepted.json`, `results.json`, `graph.json`, `index.json`, `night-issues.yml`, and the GitHub screening exports. The cache page agrees with the task package and says that the cause of repeated failures remains open.

## 2026-12-29T16:31:53Z–17:14:21Z · GNoME and ICLR sources

The first attempted download of `https://arxiv.org/pdf/2311.09235` succeeded, but this is the UniMat ICLR progress paper, not the Nature GNoME paper. The Nature DOI landing/PDF endpoints returned HTTP 404 from this environment. I therefore fetched the openly available Europe PMC XML for PMCID PMC10700131 and the Springer supplementary PDF. The main article text is in ignored local `sources/text/gnome.txt`; the supplement is in ignored `sources/text/gnome_supp.txt`.

The GNoME article says the composition pipeline initializes 100 AIRSS structures per composition, uses sensible structures and soft-sphere pre-relaxation, and sweeps initial volumes from 0.4 to 1.2 times a radius-based estimate. It explicitly says that DFT relaxation fails or does not converge for the whole range for some compositions, that prospective analysis was not able to uncover why most AIRSS initializations fail for those compositions, and that future work is needed. The DFT workflow is VASP/PBE/PAW, 520 eV cutoff, Materials Project-like settings, two-stage relaxation of all geometric degrees of freedom, final static calculation, custodian handling, gamma-centred k-points for hexagonal cells, and ferromagnetic spin initialization with finite magnetic moments.

Supplementary Note 5 states that compositions with fewer than ten completed AIRSS runs have anomalously large minimum decomposition energies, and that restricting labels to at least ten completed runs reduces compositional GNN error to 40 meV/atom. Figures 11–12 show completed-run count versus minimum decomposition energy and the associated label bias. These figures do not publish formula-level failure categories or trajectories.

The UniMat paper reports the reproducible aggregate baseline `31,917 / 57,655 = 0.5536` converged AIRSS compositions and 25,738 compositions without a converged AIRSS structure. Its Appendix 8 says each composition received 100 AIRSS structures, with 0.4–1.2 volume scaling, and reports the conditional-generation comparison 137/157 on AIRSS-converged compositions and 231/309 on AIRSS-nonconverged compositions, yielding 0.817 overall for UniMat. These are composition-level right-censored counts, not per-job electronic/ionic diagnoses.

The exact baseline arithmetic can be reproduced with:

```sh
python3 - <<'PY'
from fractions import Fraction
print(Fraction(31917,57655), float(Fraction(31917,57655)))
p = Fraction(137,157)*Fraction(31917,57655) + Fraction(231,309)*Fraction(25738,57655)
print(p, float(p))
PY
```

## 2026-12-29T17:18:11Z–17:46:30Z · Public trajectory evidence and failure taxonomy

I opened Cheon et al., arXiv:2012.02920, which is the AIRSS random-relaxation dataset cited by both GNoME and the UniMat paper. The paper defines each ionic step as electronically converged only when VASP returns forces/stresses, defines structural convergence by force differences below 1e-2 eV/Å, reports that some jobs fail due to VASP errors of several kinds, and distinguishes jobs that never reach electronic convergence from jobs whose every electronic step converges but which exceed the ionic-step cap. It reports that increasing the minimum atom separation decreases failures. Its methods use random cells with 80–150% volume sampling, up to six symmetry operations, minimum separation 2.28 Å, IBRION=3, SMASS=2, POTIM=0.4, ISIF=3, ALGO=Normal, EDIFF=1e-6 eV, force threshold 1e-2 eV/Å, 520 eV cutoff and gamma-centred k-point spacing 0.25 Å^-1.

I fetched the public summaries from `https://storage.googleapis.com/gresearch/crystal-relaxations/` for Li1O1_01, Li2O1_01, Li2Si1_03 and Li1Si1_02. The parser `scripts/parse_cheon_summary.py` reads the exact summary rows and reports the following counts and medians.

| composition summary | rows | converged | electronic-failure label | ionic right-censored | job/error or parse rows |
|---|---:|---:|---:|---:|---:|
| Li1O1_01 | 4,221 | 2,086 | 23 explicit electronic-false + 272 malformed/partial rows | 1,798 | 42 rows without usable status |
| Li2O1_01 | 4,906 | 4,590 | 14 explicit electronic-false + 119 malformed/partial rows | 141 | 42 rows without usable status |
| Li2Si1_03 | 5,000 | 4,898 | 0 explicit electronic-false + 20 malformed/partial rows | 5 | 77 job/error rows in the published table |
| Li1Si1_02 | 4,999 | 4,853 | 24 malformed/partial rows | 93 | 29 job/error rows in the published table |

The summary text itself is the authoritative failure label. Explicit electronic-false rows can also contain malformed XML, so the parser assigns those overlap rows to `electronic_false` and records the overlap separately. It identifies `Electronic convergence reached: True. Ionic convergence reached: False.` as an ionic right-censored trajectory. For Li1O1_01, the ionic-fail subset has exactly 1,798 rows and every one has 2,000 steps. The reliable Li2Si1_03 control has only five such rows.

Three public Li1O1_01 trajectory JSON files were downloaded and analysed by `scripts/inspect_cheon_json.py` and `scripts/analyze_cheon_samples.py`. Their local SHA-256 hashes are:

```text
f919c353d0b10e1842fa829e9df5b0fc087978302aa78ef5f91436abcb6a6269  sources/raw/Li1O1_01_summary.txt
23855102c0eb188cdaa84669a0717ddb9fa85beab792d55dc746515c323c725e  sources/raw/Li2O1_01_summary.txt
27051beec78d5ceb925880cca5514ca106e8d6febfb15acf7cd4b2ea9bfedb93  sources/raw/Li2Si1_03_summary.txt
07e40745a5c0ad45350def2c1ea7b7470b2df4ea77539a9486660c9202829b1a  sources/raw/Li1Si1_02_summary.txt
b3ed75b32d5db2361f0e20b443a494528125ec2b4a75abfc2178c2c6f958463e  sources/raw/01_200167.json
03884e3ed713b82aded6d22b9a4d9da3f193c93c8094c8ef906ed4afdf5889ff  sources/raw/01_400129.json
1cd1f5e1fdae1fafee2fd3e30d02e55f8cc6eddaef2694fbcb071ea35d84d15d  sources/raw/01_700337.json
```

Sample `01_200167.json` is a successful two-site trajectory with 77 ionic steps. Its maximum force decreases from 9.6009 to 0.00885 eV/Å, maximum stress from 418.3 to 0.414 kBar, and volume from 18.668 to 15.750 Å^3. Sample `01_400129.json` is an ionic-right-censored four-site trajectory with 2,000 electronically converged steps. Its maximum force remains 1.826 eV/Å at the final step, while the cell volume oscillates from 44.091 to 29.493 Å^3 and the maximum stress remains 225.2 kBar. Sample `01_700337.json` is an explicit electronic-failure 32-site trajectory with only two steps. Its maximum force jumps from 12.52 to 503.85 eV/Å and maximum stress from 329.7 to 6,659.98 kBar, while the volume jumps from 434.93 to 544.57 Å^3.

These samples establish a verifiable mechanism pattern in a comparable public AIRSS dataset: short electronic failure after a pathological first update, versus long electronically successful but structurally unresolved right-censoring. They do not prove that the same proportions or exact thresholds hold for GNoME's undisclosed compositions.

## 2026-12-29T17:15:23Z–17:46:30Z · GNoME data-release audit and negative result

The public GNoME bucket listing at `https://storage.googleapis.com/storage/v1/b/gdm_materials_discovery/o?prefix=gnome_data/&maxResults=100` contains `stable_materials_summary.csv`, `stable_materials_r2scan.csv`, three CIF archives, elemental references and auxiliary data. The summary header has composition, IDs, atom count, volume, energies, stability metrics, bandgap, training flag and data directory, but no AIRSS trial ID, completed-run count, failure cause, initial structure, INCAR/OUTCAR or relaxation trajectory. A 20,001-byte range sample of the summary was saved locally and confirms the header. Therefore GNoME's public release cannot by itself identify the first failed electronic or structural step for PC-1909.

The current evidence supports the following bounded statement. The GNoME papers establish a composition-level failure and right-censoring phenomenon and explicitly leave its cause unresolved. Cheon et al. provide a public, trajectory-level analogue showing two distinct failure modes and a tested minimum-separation intervention. The Li1O1_01/Li2O1_01/Li2Si1_03 summaries provide a real comparison of difficult and reliable compositions under a fixed AIRSS/VASP family of settings. A full PC-1909 claim about GNoME-specific compositions still requires the unpublished trial structures and VASP logs, or a new DFT rerun using the exact GNoME formulas, seed, composition-volume estimator, pseudopotentials and stopping rules.

Network and retrieval failures preserved in the trajectory include: arXiv and Nature DOI endpoints initially failed DNS/404; Europe PMC supplementary ZIP requests returned truncated responses; GitHub API returned 403; a shallow clone of the GNoME repository created an empty git directory because the fetch did not complete. The successful fallback routes were Europe PMC XML, Springer static supplementary PDF, raw GitHub files, Google Cloud Storage JSON API and direct public object URLs.

## 2026-12-30T03:53:36Z · GPT-6.1 Terra continuation and full Cheon summary audit

The session resumed under GPT-6.1 Terra with ultra reasoning at the user's request. Earlier GPT-6.3 Astra work remains in the preceding sections and commits. I checked `git status`, `git log`, saved result files and processes before continuing. No unrelated computation was running. The working tree at resume contained the new stratification script and result from the prior session, both uncommitted.

The previous four-summary stratification was conditional. `scripts/stratify_cheon.py` reported `(ionic + explicit electronic) / (converged + ionic + explicit electronic)`, which excludes `job_error`, malformed/partial rows and rows with no numeric formula-unit field. It therefore understated the non-convergence rate when read as a total failure rate. For the four original summaries, the correct denominators are:

| summary | completed rows | converged | ionic right-censored | explicit electronic-false | malformed/partial | job/error | all completed non-converged | intended 5,000-trial failure count |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Li1O1_01 | 4,221 | 2,086 | 1,798 | 23 | 277 | 37 | 2,135 (50.58%) | 2,914 (58.28%) |
| Li2O1_01 | 4,906 | 4,590 | 141 | 14 | 123 | 38 | 316 (6.44%) | 410 (8.20%) |
| Li2Si1_03 | 5,000 | 4,898 | 5 | 0 | 20 | 77 | 102 (2.04%) | 102 (2.04%) |
| Li1Si1_02 | 4,999 | 4,853 | 93 | 0 | 24 | 29 | 146 (2.92%) | 147 (2.94%) |

The intended-trial column adds `5,000 - completed rows` to the completed non-converged rows. The paper's Table 1 uses 5,000 initial structures for these batches, while `summary.txt` contains completed-job rows. The malformed count includes rows whose message explicitly also says electronic convergence was false. The parser assigns those rows to `electronic_false` first, so the plain malformed counts are 272 for Li1O1_01 and 119 for Li2O1_01, with 23 and 14 overlapping electronic-false rows respectively. I corrected the wording in this log by recording the overlap explicitly.

I queried all 27 non-MD composition directories in the public Cheon bucket and saved their `summary.txt` files under ignored `sources/raw/`. After auditing warning rows, `scripts/aggregate_summary.py` now reproduces 113,092 completed rows across these summaries, with 75,090 blank-message converged rows, 19,268 ionic right-censored, 1,639 explicit electronic-false, 16,018 malformed/partial, 3 finite-energy `Float overflow` warning rows, and 1,074 job/error rows. The three warning rows are `Li2Si2O5_01_700004`, `Li4Si1O4_01_500044` and `Li4Si1O4_01_600213`. They have finite energies but nonempty warning messages and are kept out of the converged count. This reproduces the coordination-session cross-check that blank-message success is exactly 75,090 and fixes the earlier 75,093 overcount. The total matches the 116,200 initial-structure total in Cheon Table 1 after adding 3,108 jobs that did not complete because of cloud/time causes. The aggregate result is saved in `results/cheon_all_aggregate.csv`. The family totals in that file are completed-job totals and must not be interpreted as independent random samples of GNoME compositions.

The saved `results/cheon_stratified.txt` from the earlier session was stale after the additional downloads. I regenerated the aggregate outputs from the full 27-summary set and changed the scripts to resolve their input root from `__file__`, so they work when invoked from either `PC-1909/` or the repository root. A parallel read-only audit also normalized four literal-backslash filenames created by a shell quoting mistake and removed their duplicates. Those files were ignored raw downloads, and the rename/unlink event is disclosed here because it changes the local raw-input snapshot.

A complete Li2O1_01 ionic-right-censored trajectory was reconstructed from four HTTP Range requests after the first download was truncated by a connection reset. The object metadata reported 3,675,944 bytes. `scripts/validate_full_trajectory.py` rebuilt valid JSON with 2,000 force, stress, energy and structure frames. `scripts/analyze_one_trajectory.py` reports six sites, force 13.9513 to 3.9186 eV/Å, stress 1,408.76 to 207.12 kBar, and a final volume oscillation near 57.25 Å³ at the 2,000-step cap. The matching Li2O1_01 electronic-failure trajectory has five frames, 30 sites, force 16.2757 to 516.0289 eV/Å and stress 590.78 to 2,701.16 kBar. These two trajectories come from the same composition and give a controlled stage comparison within the public analogue dataset.

The current full-summary evidence strengthens the mechanism diagnosis for the analogue dataset. Electronic failures are concentrated in specific difficult runs and often have malformed XML or explicit electronic-false flags after a few steps. Ionic right-censoring is identified by an exact 2,000-step cap with electronic convergence true, and its frequency rises sharply in larger-cell or higher formula-unit batches. The effect is visible within the same composition under the Li15Si4 calculation variants, where the `p` variant has 8 ionic-censored rows out of 800 and the default batch has 548 out of 4,916. These are controlled workflow variants from the public dataset, but they remain an analogue rather than a GNoME-specific causal proof.

The same-composition Li1Si1 volume series gives the cleanest public volume comparison. With eight formula units per cell and target volumes 320, 400 and 560 Å³, the intended-trial non-convergence counts are 147/5,000 = 2.94%, 125/3,000 = 4.17% and 88/2,000 = 4.40%. The 560/320 target-volume ratio is 1.75 and the observed failure-rate ratio is 1.50. The sample sizes and cloud completion counts differ, so this is a dose-response observation rather than a causal estimate. It is generated by `scripts/controlled_volume_compare.py` and saved in `results/controlled_volume_LiSi.txt`.

Three trajectories from the same SiO2_03 composition pin the stage distinction to raw frames. The electronic-failure run `03_600873` has 12 sites and 23 steps. Its maximum force rises from 5.57 to 8,415.08 eV/Å, maximum stress from 162.18 to 6,477.14 kBar, and volume reaches 507.82 Å³ before the run ends. The converged run `03_101083` has 6 sites and 268 steps, with force 3.42 to 0.00489 eV/Å, stress 179.45 to 0.795 kBar and final volume 118.07 Å³. The electronically converged but ionic-right-censored run `03_400866` has 3 sites and 2,000 steps. Its final force is 3.09 eV/Å and its final volume alternates near 32.08 and 25.45 Å³. These raw frame summaries are in `results/SiO2_03_stage_trajectories.txt` and `results/SiO2_03_min_distances.txt`. The same-composition structures have different atom counts and random initial cells, so the comparison diagnoses failure stage without isolating a single structural variable.

For the SiO2_03 electronic-failure trajectory, the minimum periodic pair distance falls from 1.85 Å at the first frame to 0.246 Å at the last frame while the force and stress diverge. The converged trajectory stays between 1.41 and 1.67 Å, and the ionic-censored trajectory starts at 2.20 Å and remains above 1.62 Å in the sampled frames. This supports a close-contact collapse mechanism for that individual electronic-failure path. Cheon et al.'s separate intervention result that increasing the AIRSS minimum separation reduces failures makes the mechanism testable, but the GNoME paper does not disclose the corresponding initial-separation distribution for its failing compositions.

The Terra continuation's read-only audit checked GCS metadata for the four original summary objects. Their sizes are 713,683 bytes for Li1O1_01, 483,873 for Li2O1_01, 463,766 for Li2Si1_03 and 467,129 for Li1Si1_02. The completed-row counts used above are 4,221, 4,906, 5,000 and 4,999.

The ionic cap is composition-dependent. `results/cheon_ionic_cap_distribution.txt` records 22 Li13Si4_02 rows capped at 1,000 steps and 1,934 at 2,000, 1,431 Li2Si2O5_01 rows capped at 3,000, and 597/600/792/915 rows capped at 3,000 for SiO2_06/07/08/09. All other listed ionic-censored groups in this release use 2,000 steps. The diagnosis therefore uses the explicit cap from each summary row and never treats 2,000 as a universal structural stopping rule.

I attempted a read-only GCS JSON listing of one stable GNoME `Data Directory` from `stable_materials_summary.csv`, under bucket `crystal-design`. The bucket returned HTTP 401 without credentials. This confirms that the public GNoME summary's `Data Directory` field does not itself expose unauthenticated VASP outputs through the storage API. No GNoME failure log or initial AIRSS structure was obtained from this route.

## 2026-12-30T12:16:00Z · Coordination verification package replay

I read and replayed `../research/verification/PC-1909/protocol.md`, `baseline.py`, `budget.py`, `work.py`, `size_weights.py`, all four text outputs, `curves.csv`, `oracle.csv` and `attempt-1.txt`. The local copies are in `verification/li15_budget/`. I patched only path resolution so the scripts read this repository's ignored Cheon summaries. `baseline.py`, `budget.py`, `work.py` and `size_weights.py` all reproduce the copied outputs byte for byte. The first failed attempt in `attempt-1.txt` is retained.

The Li15Si4 audit uses 800 distinct POTIM 0.8 IDs. It checks exact textual agreement of initial space group, initial volume and formula-unit count on overlaps, then counts the first clean terminal step recorded in each arm. It gives one credit per start and makes no interpolation. Missing, generic error, partial and electronically failed comparator rows receive the documented optimistic free success. Explicit electronic-true/ionic-false trajectories at the cap are not credited. This is an archived ionic-step envelope.

The replay output confirms 781 clean P terminations at cap 2,000. The default, fa, k and k2 comparator upper envelopes are 702, 686, 688 and 700. P lower success first exceeds the maximum comparator upper envelope at cap 1,068 with 703 versus 702. The adversarial oracle credits at most 764 distinct comparator successes inside P's 448,379 archived ionic-step cost, and the next requires 449,591. All 781 P successes cost 478,042 archived steps. The formula-unit weighted frontier gives strict P lead for `0 < q < 9257/1829 ≈ 5.06124` under the source's step-pricing definition.

Two of eight ID blocks have negative margins under the same optimistic oracle. The source output also reports 671 common clean default/P pairs, median step change -314, mean -381.25, 657 faster, one equal and 13 slower. Mean absolute energy difference is 0.002737 eV/atom, with 26 P energies at least 0.01 eV/atom lower and 16 at least 0.01 eV/atom higher. These energy values are conditional on both arms being clean and do not certify a common local minimum. The paper's eight-core default versus 96-core variant settings prevent an equal CPU-cost interpretation.

I also read and replayed `../research/verification/PC-1909-silica/` and copied the audit into `verification/silica_audit/`. After local path fixes, `audit_source.py` reproduces `source_report.txt` byte for byte. The report preserves the seven-batch SiO2 planned-trial bounds, post-hoc normalized-volume windows, pair-identity null result, early electronic-failure step distributions and the 3,000-step caps for batches 06–09. These bounds treat missing metadata adversarially and remain descriptive evidence from Cheon data.

The coordination package states that an independent recalc will later appear under `PC-1909-independent/`. No such directory was read or modified in this session.

The directory is now available and was read-only audited. Its independent `audit.py` and separate `check_total_histogram.py` were copied to `verification/li15_budget_independent/`, patched only for local paths, and rerun under `python3 -I`. Both outputs match the copied coordination outputs byte for byte. The independent histogram confirms `POTIM successes=781`, `total_upper=448379`, `maximum_successes=764`, `minimum_steps_for_next=449591` and `minimum_steps_for_781_successes=478042`. This is a second implementation of the archived ionic-step oracle, not a new GNoME trajectory or equal-CPU calculation.

Verification replay hashes: `verification/li15_budget/replay_baseline.txt` `f36d1bd37fbcab8262652e192968614ca44370a75a9eb88c5ae08834607caa6a`, `replay_budget.txt` `451f4b2ceed584c4470c47998759354351744bc1decc8b6ab63c0ffd5b2c5424`, `replay_work.txt` `6fc544d8696da8408bff124128433c6a9a98af6a33da1d8f071cccfd3d210234`, `replay_size_weights.txt` `76b8e14ea5e45e28863d2ddaca0cf61001f68f7bd1c8352260cf52edee7c08dc`, `curves.csv` `95be803ed213e3adc69dbdf3d4a0ae68cd93b3811f312bfafd59f815ca9f5b7c`, and `oracle.csv` `849fb044da6a40d6b5990ccf56de0cdb22c94829cc5bc8fdde512452becc13a4`. The silica replay report hash is `55b3768b06be96f0c9078f9dddea9d16c0e1e0ce4f4d2068a67f22f680aaf706`. The redacted root trace manifest is `trace/manifest.json` with SHA-256 `aa72e3b8ab7d8038e38cd34e2664244259f78111b3921ef3b6c30fc583315857`; it records the Astra-to-Terra model string and the omitted separate subagent rollout files.

## 2026-12-30T12:31:00Z · Final official refresh

I refreshed `join.txt`, the PC-1909 page, `commons_contributions.json`, `records/index.json`, `records/graph.json`, and GitHub issue search. The refreshed page still reports `partly solved · push it further`, open part `On those compositions, what causes the repeated relaxation failures?`, last literature check 2026-11-30 and expert review with no checker. The refreshed contributions export contains 8,580 solutions and no solution whose `problem` field is PC-1909. The refreshed records index has no PC-1909 record. The broad all-state GitHub query returned 11 incidental hits, while the exact `in:title "PC-1909"` query returned 0. No new accepted result or relevant thread was found in the refreshed data.

## 2026-12-30T04:56:24Z · Terra ultra continuation, issue-form repair and verification integration

The host clock was checked with `date -u --iso-8601=seconds` and `date --iso-8601=seconds`, returning `2026-12-30T04:56:24+00:00` and `2026-12-30T12:56:24+08:00`. The earlier headings `2026-12-30T12:16:00Z` and `2026-12-30T12:31:00Z` were written using the Asia/Shanghai wall clock with a literal `Z`. They are retained unchanged as original records, with the corrected interpretation `2026-12-30T04:16:00Z` and `2026-12-30T04:31:00Z`. The correction is supported by the host timezone, Git commit times (`+08:00`), file mtimes around 12:30 local, and the trace manifest ending at `2026-12-30T04:16:52Z`. Earlier entries that already carry explicit UTC or `+00:00` offsets were not altered.

I copied the complete English derivation from `../research/verification/PC-1909/README.md`, its coordination log, `compare.py` and `comparison.txt` into `verification/li15_budget/coordination_README.md`, `coordination_log.md`, `compare_all_caps.py` and `comparison.txt`. The copied comparison script was changed only to resolve the local sibling directory `verification/li15_budget_independent/`. Replaying `python3 -B verification/li15_budget/compare_all_caps.py` produced `Matched all 22,000 group-cap rows, all four control envelopes, POTIM counts and margins.` The replay output and copied-file hashes are retained in `verification/li15_budget/replay_compare_all_caps.txt`.

The issue draft was reformatted to the official `night-issues.yml` field order. It now has the official `[PC-1909] Solution: ...` title, a three-sentence Result containing the `94/98`, `781 versus 764`, `448379` and `1068` increments, the exact checker text `no checking program for this problem`, explicit Astra-to-Terra model stages, and all four required confirmation/credit boxes left unchecked for the user. No identity, consent or publication field was filled on the user's behalf.

A read-only attempt to enumerate the public Cheon Li15Si4 object directory with the Google Cloud Storage JSON API failed in the current sandbox with `URLError: [Errno -2] Name or service not known` for both `Li15Si4_02` and `Li15Si4_02_p`. The existing summary files and independent matched-start replays remain the available verified evidence. This failed retrieval and its command are preserved rather than treated as atom-level trajectory evidence.

## 2026-12-31T15:26:00Z–15:40:00Z · Independent volume and finite-budget continuation

This continuation is confined to `PC-1909/`. The prior-result refresh in `../research/submission-refresh/round3-20261231/` was supplied by the coordinator and is copied as `verification/sequential_budget/prior-screening.json`. Its accepted export contains 10,426 entries and no exact PC-1909 result. The records index and graph report no PC-1909 record or thread, and the completed all-state GitHub search has no exact matching issue. The official form recovered through the GitHub contents API has SHA-256 `db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f`, identical to the earlier form. The raw form download attempt timed out as recorded in the screening JSON. The snapshot retains retry timeout messages alongside the eventual HTTP 200 responses. No priority beyond this screening is asserted.

I read the refreshed `join.txt`, task package, old README, source manifest, old issue, git log, previous work log and `verification/volume_equal_budget/` code, report and log. Source sections and Table 1 of the cached Cheon v3 paper were read directly, along with the title of the cached UniMat paper. The data are public Cheon summaries already present locally. No VASP run or external publication was performed.

Initial read commands ran from the openrsi workspace unless scoped to `PC-1909/`.

```sh
pwd
git status --short -- PC-1909
rg --files PC-1909 | head -160
git log -8 --oneline -- PC-1909
cat research/submission-refresh/round3-20261231/research/cache/join.txt
cat datasets/physics-commons-git/tasks/PC-001909/environment/task/task.md
ls -la
rg --files research/submission-refresh/round3-20261231
cat research/cache/join.txt
cat research/submission-refresh/round3-20261231/join.txt
cat PC-1909/README.md
cat PC-1909/issue.md
cat PC-1909/sources/README.md PC-1909/verification/README.md
cat PC-1909/verification/volume_equal_budget/README.md PC-1909/verification/volume_equal_budget/report.txt
cat PC-1909/verification/li15_budget_independent/README.md PC-1909/verification/li15_budget/README.md
cat PC-1909/verification/volume_equal_budget/analyze_volume.py
cat PC-1909/verification/volume_equal_budget/commands.txt PC-1909/verification/volume_equal_budget/log.md
rg -n -i 'PC-1909|001909' research/submission-refresh/round3-20261231/results.json research/submission-refresh/round3-20261231/graph.json research/submission-refresh/round3-20261231/index.json
```

The parent directory is not a Git repository, so the two initial Git commands failed. `PC-1909/` is the Git repository. The first path for the refreshed rules was wrong and `cat` returned no such file. The correct path is `research/submission-refresh/round3-20261231/join.txt`. A later search for `../datasets/physics-commons-git/.github/ISSUE_TEMPLATE` also failed because that directory is absent. The correct template is `../research/submission-refresh/round3-20261231/solution-api.yml`.

The following scoped commands were run from `PC-1909/` during source and baseline inspection:

```sh
git status --short
git log -8 --oneline
cat README.md
cat verification/volume_equal_budget/README.md
cat verification/volume_equal_budget/analyze_volume.py
cat verification/volume_equal_budget/commands.txt verification/volume_equal_budget/log.md
cat verification/li15_budget_independent/audit_source.py
head -n 10 sources/raw/Li1Si1_02_summary.txt
head -n 10 sources/raw/Li1Si1_03_summary.txt
head -n 8 sources/raw/Li2Si1_03_summary.txt
rg -n -i 'Li1Si1|LiSi|Li2Si|Table 1|volume|density|steps' sources/text/2012.02920.txt
sed -n '100,176p' sources/text/2012.02920.txt
sed -n '180,202p' sources/text/2012.02920.txt
sed -n '390,445p' sources/text/2012.02920.txt
sed -n '564,610p' sources/text/2012.02920.txt
head -n 22 sources/text/2311.09235.txt
head -n 18 sources/text/2012.02920.txt
cat scripts/parse_cheon_summary.py
cat verification/volume_equal_budget/replay.txt | head -45
cat .gitignore
python3 -B verification/volume_equal_budget/analyze_volume.py > ./pc1909-volume-round3-replay.txt && cmp ./pc1909-volume-round3-replay.txt verification/volume_equal_budget/report.txt && echo 'BASELINE REPLAY IDENTICAL'
cmp ./pc1909-volume-round3-replay.txt verification/volume_equal_budget/report.txt
sha256sum sources/raw/Li1Si1_02_summary.txt sources/raw/Li1Si1_03_summary.txt sources/raw/Li1Si1_04_summary.txt
```

The previous audit reproduced `report.txt` byte for byte and left its tracked output unchanged. A separate CSV-parser implementation then matched all 18,000 prior lower, strict-upper and liberal-upper values at all 2,000 caps. The new seven-input hashes and the full output are in `check_output.txt`.

Exploratory Python probes read the three LiSi files, Li2Si1_02, Li2O1_01 and SiO2_03–04 with `csv.reader`, tabulated categories by formula-unit count and by initial space group, checked that all blank-message LiSi energies are finite and their steps lie in 1..2000, and calculated conservative bounds with missing sizes assigned adversarially. The probes were then replaced by the documented portable implementations `verification/sequential_budget/verify.py` and `check_independent.py`, whose full output and assertions retain the actual analysis. Specifically, a direct separate scan over the 2,000 common suffixes produced clean-step sums 1,058,294, 1,113,740 and 1,187,163. With non-clean starts charged 2,000, the totals are 1,148,294, 1,267,740 and 1,363,163. The value 1,148,294 is an upper charge under a one-run-per-start cap, including full cap charges for all 45 320-volume failures or unresolved slots. Recorded clean exits stop at their terminal steps. Initial generation, setup, restarts, electronic iterations and wall or CPU cost are not recorded by this accounting.

A second probe checked whole-batch core-hour ratios directly from the rounded Cheon Table 1 inputs:

```sh
python3 -B - <<'PY'
from fractions import Fraction
for n,h in [(4853,414000),(2875,511000),(1912,231000)]:print(n,h,100000*n/h)
print('320/560 throughput',float(Fraction(4853,414000)/Fraction(1912,231000)))
PY
```

It returned 1,172.22, 562.62 and 827.71 clean exits per 100,000 reported core-hours, and a 320/560 ratio of 1.41623. These are ratios of different whole batches using rounded aggregate values, not measurements at a common finite budget. The paper labels its numerical volume column per formula unit, whereas its raw summary records a total cell volume close to those nominal numbers and eight formula units. This conflict is disclosed in the readme and derivation.

The sequential policy assigns every non-clean start a 2,000-step cost and zero lower-bound credit. For the comparator upper bound it assigns partial, missing, generic-error and explicit electronic-failure records zero cost and one success, while retaining the explicit ionic-limit rows as 2,000-step failures. Pseudorandom orders are hash-derived from seed, batch and suffix before examining the status. At B = 1,000,000, the 320 lower minus 400 upper has median 86 and 2.5%–97.5% order statistics 48–123, and the corresponding 560 difference has median 218 and range 180–259. Both differences are positive for all 1,000 sampled order pairs. The seed set was chosen after the data existed and the order statistics are conditional on the archive.

The strong order-independent result is 1,955 recorded 320-volume clean exits within B = 1,148,294, against maxima 1,953 and 1,940 in the two comparator pools even if every non-ionic row is credited as a success at zero cost. The 15–18 atom composition bound is 813/881 for Li2Si1_02 versus 1,868/2,105 for SiO2_04. Missing-size assignments, malformed rows, ionic limits and known electronic failures are treated as specified in the derivation.

The first attempt to replace `issue.md` used one `apply_patch` request containing both delete and add operations on the same file. The patch tool rejected it as `multiple operations target .../issue.md`, leaving the file unchanged. The draft was then written with the official 18 fields and four unchecked confirmation boxes. The contributor and model strings were supplied by the user. The local issue's materials link and the present session's full redacted trajectory remain pending.

The online search tool was queried for the GNoME random-relaxation convergence problem and for AIRSS volume and electronic/ionic failure; it returned no usable search results in this session, so no claim here relies on those queries. The results and issue-screening exports were instead read from the coordinator's local official snapshot.

Reproduction and checks, from `PC-1909/`:

```sh
cp ../research/submission-refresh/round3-20261231/prior-1909.json verification/sequential_budget/prior-screening.json
sha256sum ../research/submission-refresh/round3-20261231/solution-api.yml ../research/submission-refresh/pair-20261231/solution.yml
python3 -B verification/sequential_budget/fetch_inputs.py
python3 -B verification/sequential_budget/check_independent.py
sh verification/sequential_budget/check.sh > check_output.txt
git diff --check
```

The input fetch command found all seven public summary files already present and checked their hashes locally, so no network transfer was needed. The direct independent seed-zero replay matched all six pessimistic and optimistic outcomes. The full check passed, including every previous curve entry, 1,000 per-batch permutations at five budgets, subgroup bounds and the independent replay. The machine checker verdict remains `no checking program for this problem`.

### Final replay and local commit preparation

The source audit and initial verification were run with Python 3.10.12. I removed the interpreter version from the generated report so that an otherwise identical replay can compare byte for byte on other supported Python versions.

```sh
python3 -B - <<'PY'
import ast
from pathlib import Path
for path in sorted(Path('verification/sequential_budget').glob('*.py')):
 ast.parse(path.read_text())
 print(path,'syntax OK')
PY
sh verification/sequential_budget/check.sh > ./pc1909-check-final.txt
sh verification/sequential_budget/check.sh > check_output.txt
sed '/^Python /d' ./pc1909-check-final.txt > ./pc1909-normalized-check.txt
cmp check_output.txt ./pc1909-normalized-check.txt
git diff --check
```

One attempted `cmp check_output.txt ./pc1909-check-final.txt` ran concurrently with a fresh shell redirection into `check_output.txt` and saw the temporarily empty destination. It reported `EOF on check_output.txt which is empty`. I waited for the replay to finish, normalized the one removed version line in the prior output, and repeated `cmp`; the comparison passed. The earlier and final computational results are otherwise byte-identical. The second implementation's six seed-zero outcomes match independently, all three Python scripts parse successfully, and `git diff --check` passes. The issue draft was checked against all 18 official field labels.

## 2026-12-31 · Coordinating replay

The coordinating session ran `sh verification/sequential_budget/check.sh > ./openrsi-round3-1909.txt` from PC-1909 after the independent audit was complete, then compared both copies with cmp and sha256sum. The full [output](check_output.txt) matched byte for byte, SHA-256 3d940709bc6c854a97454cb8c0d020f28819c5fb699959011032b68391f2cd51. The result uses the archived Cheon records and a specified step budget. The GNoME first-failure question remains open. The cross-project search, original sessions and partial research tool records are retained locally. The issue is a local draft.

## 2026-12-31 16:07–16:11 UTC · Isolated replay and final inventory

Ran the workspace driver `python -B research/submission-refresh/round3_clean.py` from the parent project, which uses `git archive --format=zip` at df2d5a2c413b81923e63483462565739bd6abd7a and executes the following entry points in a fresh temporary directory with one thread per numerical library. The seven public summary input files were copied from the local source cache and revalidated with fetch_inputs.py before the run. The output matched byte for byte. The full replay stdout, stderr and SHA-256 records are in the local workspace under research/submission-refresh/round3-20261231/clean-20261231T160934Z/. The reference outputs are included with this study.

~~~sh
sh verification/sequential_budget/check.sh
~~~

The coordinator ran `python3 -B research/submission-refresh/capture_round3.py` to convert and check the available timestamped research tools from the study sessions and joint continuation. The private snapshot tools-20261231T160802Z passed the pc-trace/1 format check (OK {'tool_call': 884, 'tool_result': 856}). This is a partial research tool history. Original sessions are retained separately. The joint history requires a privacy review before publication.

The read-only [all-state GitHub update search](https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+is%3Aissue+updated%3A%3E%3D2026-12-31T15%3A23%3A00Z&per_page=100&sort=updated&order=desc) covered three pages with 225 unique records updated since 15:23 UTC. The most recent indexed timestamp returned was 16:02:32 UTC. The exact problem identifier with optional zero padding had no additional title/body matches in this update. Earlier searches and primary materials are documented above. The 18 headings in the local issue draft were checked against the current solution form.

## 2027-01-01T02:31:30Z · Final Terra ultra continuation and delivery closeout

This continuation used GPT-6.1 Terra ultra after an interruption. The host clock read 2027-01-01T02:31:30+00:00 (2027-01-01T10:31:30+08:00). An earlier local entry mentioned a different session's interruption time. That attribution was unverified and is excluded from this chronology.

I read ../research/submission-refresh/round6/refresh-20270101T022518Z/review.json, pc-1909.html, accepted.json, index.json, graph.json, issues-1909.json, discussion-13890.json, discussion-4734.json, join.txt and solution.yml, plus the clean archive outputs in ../research/submission-refresh/round6/clean-20270101T022521Z/. The PC-1909 snapshot remains partially_resolved, has no accepted result, no record and no exact issue. The PC-1909 HTML still states the GNoME 100-trial, 0.4–1.2 volume-sweep problem and asks where electronic or structural relaxation first fails and which starting changes help at the same budget. The two cached discussions are PC-1910 discussions and do not alter PC-1909.

The GNoME public-release check was repeated against the local copies of sources/raw/DATASET.md, sources/raw/gcs_listing.json, sources/raw/stable_summary_head.csv, sources/text/gnome.txt and sources/text/gnome_supp.txt. DATASET.md lists stable summaries, CIF archives and auxiliary data. The stable-summary header has composition, IDs, atom count, volume, energies, stability metrics and Data Directory, with no AIRSS trial ID, failure category, initial cell or trajectory. The GNoME paper text states that some compositions have only a few converged initializations, the DFT relaxation fails or does not converge over the volume range, and prospective analysis did not uncover why most AIRSS initializations fail. No readable GNoME failed trial, initial structure or VASP trajectory was found. The prior unauthenticated crystal-design listing returned HTTP 401, and the current sandbox retry of the public Cheon Li15Si4 directory returned DNS URLError [Errno -2] Name or service not known. Neither result was used as positive evidence.

The final local replay was run sequentially with Python 3 standard-library scripts:

    sh verification/sequential_budget/check.sh > results/final_replay_20270101/sequential_check.txt
    python3 -B verification/sequential_budget/check_independent.py > results/final_replay_20270101/sequential_independent.txt
    python3 -B verification/volume_equal_budget/analyze_volume.py > results/final_replay_20270101/volume_equal_budget.txt
    python3 -B verification/li15_budget/compare_all_caps.py > results/final_replay_20270101/li15_compare.txt

All four commands exited successfully. sequential_check.txt is byte-identical to check_output.txt with SHA-256 3d940709bc6c854a97454cb8c0d020f28819c5fb699959011032b68391f2cd51. volume_equal_budget.txt is byte-identical to verification/volume_equal_budget/report.txt with SHA-256 f2bb16adb83224f4b77b8e8d1119678a8d2a71e9f23860cd7dac39296c14a3f1. li15_compare.txt is byte-identical to verification/li15_budget/replay_compare_all_caps.txt with SHA-256 d1d3ba5b55d482ceb9ce91f466cc1fb8e8ee00ae42b122673dc7f58dd203f008. The independent sequential seed-zero replay passed and has SHA-256 2a9298a302c10395f5e900a829313fcc2b4af7a36ae576e89af3b524bb1c809e.

The strongest volume result is an order-independent finite-pool bound over fixed suffix slots 1–2,000. The 320 A3 batch has 1,955 observed clean exits, with clean-step sum 1,058,294 and an upper charge of 1,148,294 after reserving 2,000 steps for the other 45 selected slots. At that same budget, the 400 A3 comparator has at most 1,953 successes and the 560 A3 comparator at most 1,940 under the liberal error/electronic-failure credit policy, while explicit ionic-limit rows remain failures. Equal suffixes have zero exact starting-volume/formula-unit matches across the three batch intersections, so they are labels for independent random structures rather than paired trials. The sequential 1,000-order sensitivity at B=1,000,000 was positive for all 1,000 orders against both comparator upper curves, but the order statistics are conditional on this archive and are not population confidence intervals.

The composition-size audit gives Li2Si1_02 a clean lower bound of 813/881 = 92.2815% for known 15–18 atom cells with unknown sizes assigned adversarially. SiO2_04 has a liberal upper bound of 1,868/2,105 = 88.7411% after crediting every known non-ionic status and assigning missing sizes favorably. This difference is descriptive across different chemistry and random-structure distributions and is not a GNoME or causal intervention result.

The issue draft at this stage was updated to the 18 headings in solution.yml, with the local materials path, the contributor line Chen Zhong | Wuhan University | | | solver, current-stage model GPT-6.1 Terra ultra and four open confirmation and credit-consent boxes. That version of the Result had three sentences and stated that fixed suffixes are independent labels.

## 2027-01-01T02:44:38Z · Equal-core-hour finite-archive proof and independent exhaustive check

The coordinating research session proposed a stronger core-hour result for the final delivery. I checked the Cheon v3 Table 1 wording and the local Li1Si1_02 and Li1Si1_03 summaries before implementing it. Table 1 reports eight cores for both batches, 5.18e4 computation hours and 4.14e5 total core-hours for Li1Si1_02, and 6.38e4 hours and 5.11e5 total core-hours for Li1Si1_03. The local parser independently gives Li1Si1_02 counts clean=4853, ionic=93, error=29, partial=24, missing=1 across 5000 planned slots, and Li1Si1_03 counts clean=2875, ionic=77, error=27, partial=19, missing=2 across 3000 planned slots. These counts match the Table 1 completed/converged/ionic/error totals after keeping missing and unresolved rows explicit.

The new package is verification/corehour_budget/. It contains derive_corehour.py, small_exhaustive.py, check.sh, README.md, derivation.md and check_output.txt. The main script parses and hashes the two local public summaries, uses exact Fraction arithmetic, computes the status bounds, the 03 scoreable-opportunity bound, the hypergeometric independent-permutation bound, the no-independence bound and rounded-total, omitted-fee and budget sensitivities. The second script is independent and imports no code from the first script.

The cost model is explicit. Every planned slot has a nonnegative additive archived core-hour cost c_i, T is their total, a uniform random permutation is scanned until the next cost would exceed B=414500, and the result is a finite archive reordering calculation. The 02 full-batch statement requires T_02 <= B. The displayed 5.18e4 hours times eight give 414400 core-hours, leaving 100 core-hours of headroom. The displayed 4.14e5 aggregate gives 500 nominal core-hours, subject to conventional nearest rounding. If missing jobs were not charged, the theorem is a reported-cost theorem unless their omitted costs are bounded. For 03, T_min=510500 is used as a lower bound under conventional nearest rounding of 5.11e5. Larger nonnegative omitted costs only reduce the 03 upper bound because T/(T-B) decreases with T. If the 5.11e5 figure is not a lower bound on the all-slot total, the relaxed T_min=500000 sensitivity row is the conservative fallback.

For the 02 lower result, 147 non-clean planned slots imply at least 3000-147=2853 clean slots in every 3000-slot subset. Uniform sampling gives exact expectation 3000*4853/5000 = 14559/5 = 2911.8. If the full archive fits the budget, any order of the selected slots fits as well.

For 03, excluding the 77 explicit ionic-limit rows leaves M=2923 optimistic scoreable opportunities. Every error, partial and missing row is credited as a potential success. Let R_x be the cost after the x-th scoreable slot in a uniform permutation. The event of x scoreable completions within B implies R_x >= T-B. A fixed scoreable slot is in R_x with probability (M-x)/M. A fixed non-scoreable slot is in R_x with probability (M+1-x)/(M+1). Therefore E[R_x] <= T(M+1-x)/(M+1), and Markov gives P(S_B >= x) <= min(1, (M+1-x)T/((M+1)(T-B))). Substituting T_min=510500 and summing x=1,...,2923 gives the exact fraction 495642689/187136 = 2648.569430788304. The earlier all-slot bound was 2717.423489583333, so the explicit 77-row exclusion is a stronger core-hour result.

The reverse stopping identity was also proved and checked. If K is the number of all slots left incomplete, then for T>B, K equals the minimum k for which the sum of the last k costs in the permutation reaches T-B. This is an equality, not just the one-way implication used in the first derivation. small_exhaustive.py enumerates all permutations for six N=5 cost vectors, every nonempty scoreable mask and every integer budget below the total. It checks 338,520 permutations, 338,520 reverse-stopping identities, 2,821 expectation bounds and 15,867 tail inequalities. It exits with small_exhaustive_reverse_suffix PASS.

With independent uniform permutations for the two archives, the 02 non-clean count Q in the first 3000 slots has mass C(147,q)C(4853,3000-q)/C(5000,3000). Weighting one minus the 03 tail bound at x=3000-q gives the exact lower bound printed by the script, decimal 0.9777373596121202. Without independence, the deterministic 02 lower 2853 and the same 03 tail bound give 0.8708764392384861. The 03 comparison is optimistic because it counts every non-ionic row as scoreable, so these are lower bounds for 02 clean wins.

The core-hour check was run with python3 -m py_compile and sh verification/corehour_budget/check.sh. The complete output is verification/corehour_budget/check_output.txt. The current issue draft was changed to the core-hour title and three-sentence Result, retains the exact 18 solution-form headings, keeps all four confirmation/credit boxes unchecked and uses the required contributor line. The draft contains no relay detail. No VASP run, public submission, push, post, identity substitution or consent was performed.

The core-hour output SHA-256 is da4612b22f0df030e4d9cdce634f05e98acffa08e436a3aab6613f15c0ecc2d8. The same output was copied to results/final_replay_20270101/corehour_budget.txt. The source parser SHA-256 values are 07e40745a5c0ad45350def2c1ea7b7470b2df4ea77539a9486660c9202829b1a for Li1Si1_02 and d1d8a079cffef483bcaa87acd7f39c57f8758f13b0b09616260b3482177d5f0a for Li1Si1_03.

Both new scripts were also run under python3 -I in an isolated standard-library process. Their outputs match the corresponding split sections of check_output.txt byte for byte, and the isolated outputs are retained in results/final_replay_20270101/corehour_derive_isolated.txt and corehour_exhaustive_isolated.txt.


## 2027-01-01T02:57:46.946461+00:00 · Direct comparison on the original AIRSS population

The January 1, 2027 02:25 UTC official snapshot found no exact PC-1909 submission or research thread. Before extending the archive work, a clean export at 96aa656 replayed the seven-summary baseline byte for byte. The single-run evidence and earlier failed searches for GNoME trajectories remain above.

Opened Yang et al. arXiv:2311.09235v2, Section 3.3 and Appendices 7–8. Inspected sources/text/2311.09235.txt lines 542–580 and 1000–1015 against the original PDF. The trial counts, sample design, source hash and complete probability derivation are in [the retry report](verification/retry/README.md). Reproduced the two published aggregate rates before extending them. First attempted a count-only comparison. Multiplying 25,738 by 1/4 would condition on the wrong set. Applying the joint-event bound to all 57,655 and using Hoeffding instead gives 14,739 and a 3,165 advantage. The sharper integer calculation uses binomial domination. An anticorrelated pair with identical marginal rates shows why a dependence assumption matters.

Exploratory SciPy checks used scipy.stats.hypergeom.sf(x-1,N,K,n) inverted by integer bisection, and binom.isf(alpha,57655,p) at p=0.25 and 0.3025. At alpha 0.025, 0.0125, 0.01, 0.015 and 0.02, respectively, lower net counts were (3286,247), (3064,23), (2997,-45), (3120,80), (3212,173). The 0.01 drift sensitivity loses positivity. Final statements each use two 0.025 tails with individual 95% guarantees. The upper failure-stratum success endpoint was independently obtained by inversion on 78 observed failures. The resulting between-stratum lower contrast is 12773921/821479746.

Executed from PC-1909 with no input download or random seed:

~~~sh
sha256sum sources/raw/2311.09235.pdf
python3 -B verification/retry/retry.py
python3 -B verification/retry/check.py
sh verification/retry/check.sh > verification/retry/check_output.txt 2>&1
~~~

The last runner uses isolated Python (-I -B). It includes both stratum inversions, exact endpoint comparisons for both binomial bounds, the contrast, the dependence example and the concentration check. [Complete captured output](verification/retry/check_output.txt). Core-hour decimals in the summaries were rounded outward. The original printed fractions are the authority for those comparisons.

## 2027-01-01T03:21:12.085299+00:00 · Simultaneous count of probability gains

I tested whether the two observed AIRSS strata also constrain genuine per-composition changes. At one-sided size 1/60, hypergeometric inversion gave 17,789 recoveries and at most 6,231 losses. An exploratory bounded-difference calculation gave a 687.1091 error allowance for the net sum. A conditional sign test using the loss cap suggested a positive-effect count near 11,318 but addresses the zero threshold alone. These exploratory calculations use the same data and are superseded by the simultaneous product proof.

Explored fixed product rates 0.01 through 0.05, including 0.025. A fixed-rate guarantee after looking across rates would be optimistic. The final calculation covers all powers 2^-j by allocating 1/[60 j(j+1)] to each maximum. The rate 1/32 gives lower counts 11,117, 8,630, 5,866, 2,777, 743, 31 and 0 at margins 0, 5, 10, 15, 18, 19 and 20 percentage points. Added the 20-point zero and explicit fixed-frame, dependence and coverage limitations. The two exact arithmetic checks and the four-composition enumeration passed. The experimental unit remains 100 candidate structures.

~~~sh
python3 -B verification/retry/effect.py
python3 -B verification/retry/effect_check.py
sh verification/retry/check.sh > verification/retry/check_output.txt 2>&1
~~~

[Proof and inputs](verification/retry/effect.md) · [Captured output for all four scripts](verification/retry/check_output.txt). The coordinator's earlier clean replay at 15157d2 matched the sequential, core-hour and initial retry entries. The final replay repeats them including this extension.

## 2027-01-01 03:46–03:55 UTC · Archive replay and submission audit

The clean export of revision 01fd127 in research/submission-refresh/round6/clean-20270101T034648Z reproduced all three outputs byte for byte. Run `python3 -B research/submission-refresh/round3_clean.py round6` in the parent workspace. The seven Cheon objects were supplied from the cache and verified by SHA-256. The retry output including the simultaneous effect tests has SHA-256 `eafdedb0417261e39b19ec04b55fb822dbaa3c6d230881f9337cb5962af31b72`. Re-read page 18 of the Yang et al. v2 PDF with pdftotext to check both strata and the author page separately. The published sample results are 137/157 and 231/309. The physical first-failure location remains unavailable.

A read-only repeat of the problem page, accepted results, graph and GitHub all-state issue search used the workspace command `python3 -B research/submission-refresh/refresh_five.py round6`. The snapshot is research/submission-refresh/round6/refresh-20270101T035334Z, review.json SHA-256 `f051e2308ca8f9dcd3c3f763d21a008deef534bc74c601a71132986af9d2ce4c`. The current solution form has SHA-256 `db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f`. Checked all 18 official field names, attribution and four open confirmation fields in the local draft. The official task uses expert review. The workspace command `python3 -B research/submission-refresh/capture_round6.py` records available timestamped research tools in a private, redacted export and runs the format check. Native sessions remain in private storage.

The 03:53 UTC query found zero exact matches, accepted contributions or linked threads for PC-1909. Corrected fourteen stale links in the imported Li15 audit to the packaged files. Earlier local copies of the notes preserve the original paths and operational handoff text. The draft uses the research chronology and omits routing details.

## 2027-01-01 04:22 UTC · Clean snapshot verification

Exported local revision `983a3d0c6f9731e4074ea2c168fef8c1d2e06045` with Git. The clean run used Python 3.10 in the recorded experiment environment with one BLAS and OpenMP thread. The following commands reproduced the listed outputs byte for byte. SHA-256 refers to each command's stdout.

| Command | Archived output | SHA-256 |
|---|---|---|
| `sh verification/sequential_budget/check.sh` | [check_output.txt](check_output.txt) | `3d940709bc6c854a97454cb8c0d020f28819c5fb699959011032b68391f2cd51` |
| `sh verification/corehour_budget/check.sh` | [verification/corehour_budget/check_output.txt](verification/corehour_budget/check_output.txt) | `da4612b22f0df030e4d9cdce634f05e98acffa08e436a3aab6613f15c0ecc2d8` |
| `sh verification/retry/check.sh` | [verification/retry/check_output.txt](verification/retry/check_output.txt) | `eafdedb0417261e39b19ec04b55fb822dbaa3c6d230881f9337cb5962af31b72` |

Inputs staged from the locally verified upstream cache or rebuilt features, as described in the reproduction instructions.

- `Li1Si1_02_summary.txt 07e40745a5c0ad45350def2c1ea7b7470b2df4ea77539a9486660c9202829b1a OK`
- `Li1Si1_03_summary.txt d1d8a079cffef483bcaa87acd7f39c57f8758f13b0b09616260b3482177d5f0a OK`
- `Li1Si1_04_summary.txt 9621b8ec0646e716faad1c19e3b7dbf9bb9cd581c9faac33c3e1119c761d7a48 OK`
- `Li2Si1_02_summary.txt 8ff007d3e67c50143dc0b4f17631881965a1c27d06835a5bd3737ca61bc42dd5 OK`
- `Li2O1_01_summary.txt 23855102c0eb188cdaa84669a0717ddb9fa85beab792d55dc746515c323c725e OK`
- `SiO2_03_summary.txt 6c4cc26cc42e3d81c334a26f8272adbddc19361716c70d375f7f78a7cde09b1d OK`
- `SiO2_04_summary.txt 6856d4207befb7af00d9747eeb66b2c2cff6c8608e44fbdcf39a3d7b0c0ad986 OK`

The 2027-01-01T04:22:41.741437+00:00 all-state search and the official results and thread indices returned 0 same-problem issues, 0 accepted results and 0 indexed threads. The posted issue describes prior work. Full tool histories and third-party discussion caches are retained locally.


## 2027-01-01 04:36 UTC · Publication

The coordinator reran `python3 -B research/submission-refresh/round3_clean.py round6` at 04:22 UTC and matched all 3 outputs for PC-1909 byte for byte. The [pinned log](https://github.com/Zhong-Chenchen/openrsi/blob/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1909/log.md) contains the command and digest table. The official results, research graph and GitHub discussions were refreshed at 04:22 UTC and the all-state GitHub search was repeated immediately before issue creation. The three-problem archive checks, redaction history and release commands are in the coordinator's research log.

Published [issue #17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784) at 2027-01-01T04:35:58Z as a partial result. Public read-back at 2027-01-01T04:36:21.850578+00:00 matched the title and body. Body SHA-256 `18d27f0d4ac12d13c4e6af26ccb70309b3f77166fc7773937812dd842100d3b2`. The exact submitted copy is in issue.md. Expert review is pending at this timestamp.

## 2027-01-01T04:41Z–04:49Z · Follow-up: frozen matched-trajectory protocol

Continued PC-1909 in this session under the requested GPT-6.1 Terra ultra configuration. The worktree at the start was clean at 62ec3bd32492d6e08f645fa9d3ea292eed164ce4. The previous public issue #17784 and issue.md are retained unchanged. The 04:38:47 UTC official refresh at ../research/submission-refresh/round6/refresh-20270101T043847Z/ reports that issue #17784 is open and needs review, with no accepted PC-1909 contribution, record or research thread. I read the issue body and its sole automatic acknowledgment dated 04:37:56 UTC, the problem page, join.txt and solution.yml. The latest supplied clean replay was ../research/submission-refresh/round6/clean-20270101T042214Z/PC-1909.json. No claims of an accepted result or grade are inferred from that snapshot.

Re-read GNoME paper and public release inventory in sources/text/gnome.txt, sources/raw/DATASET.md, sources/raw/gcs_listing.json and the prior source manifest. The public descriptor lists stable summaries and CIFs; it does not describe original failed AIRSS SCF logs or per-step failed initializations. The first direct sandbox curl request to the public Cheon GCS summary failed with curl (6), DNS resolution. An authorized read-only request outside the restricted network then succeeded for https://storage.googleapis.com/storage/v1/b/gresearch/o?prefix=crystal-relaxations%2FLi15Si4_02_p%2Fdata%2F02_&maxResults=20. The ignored local metadata is sources/raw/li15_p_listing_20.json, SHA-256 ff7c64897c86d87b85ad308e320eec3a00ec9efda538d98869134e996473b712. It lists real per-trajectory JSON objects. No Li15 trajectory contents had been opened at protocol freeze.

The written protocol verification/trajectory_followup/protocol.md specifies a SHA-256-ranked sample of 12 ionic-limit to clean pairs, six clean/clean controls, all four ionic-limit/ionic-limit controls and the single clean/ionic-limit control. Rescue and clean-control samples are split by alternating hash rank into discovery and holdout. Labels were already known from the summaries, so this is a status-stratified archive analysis, not a blinded randomized experiment. The protocol fixes first-frame identity tolerances, a tail-volume 2-cycle criterion, force summaries and failure/missing treatment before any trajectory contents are opened. The fixed seed is PC1909-trajectory-20270101. The commands were:

    python3 -B verification/trajectory_followup/select_pairs.py > verification/trajectory_followup/selection_output.txt
    sha256sum verification/trajectory_followup/protocol.md verification/trajectory_followup/selection.csv sources/raw/li15_p_listing_20.json

Selection reproduces the existing transition populations 94, 671, 4 and 1. The selection file has SHA-256 b5ed0dc9f243fa268a5a677498fe4dbfd56a716a88d7846e708d8a2f1e167f50 and protocol SHA-256 b2affadec20e4e128820f2ea569a2a886bc26a54f1b3167792cc373722960d38. An earlier attempt to create the protocol in a single JavaScript template failed to parse because embedded backticks terminated the template; no file was produced by that failed call. The subsequent patch and selection succeeded.

## 2027-01-01T04:51Z · Prespecified first-detection window and archive acquisition

Before opening trajectory contents, added the same amplitude/ratio test on every consecutive 100-frame window. The earliest qualifying window end is the algorithmic first-detection index, not a claimed first physical or SCF failure. This amendment was made while the read-only downloader was running. The downloader verification/trajectory_followup/fetch.py requests at most two objects concurrently, saves partial files inside ignored sources/raw/trajectory_followup/, records timestamped attempts, checks metadata length and GCS MD5, and records SHA-256 before promoting a complete object. It uses frozen selection.csv and does not replace missing cases. The initial patch for fetch.py failed to parse because of newline escaping; the corrected file passed Python syntax compilation. The acquisition command is python3 -B verification/trajectory_followup/fetch.py, authorized only for read-only public objects.

## 2027-01-01T05:01:41Z · Frozen SiO2 extension

After the user requested an independent-composition check, inspected the already-public SiO2_03 summary by formula-unit count and terminal category. In the six-atom subset (two SiO2 formula units), the eligible populations are 44 clean, 271 electronic-true/ionic-false and 12 explicit electronic-false. Initial space group and volume are recorded but differ across the three groups, so the comparison is controlled for chemistry and atom count, not matched atomic coordinates or a causal experiment. The baseline summary SHA-256 is 6c4cc26cc42e3d81c334a26f8272adbddc19361716c70d375f7f78a7cde09b1d.

Before opening any newly selected SiO2 trajectory, froze verification/trajectory_followup/silica_protocol.md and selected 12 IDs per status by SHA-256 rank using seed PC1909-silica-20270101, alternating into six discovery and six holdout per status. The selection hash is 72a4e97f6f25f75b97317dd7f60d87923fbbc684b2abdaea8bb5fa3bad809906, and the protocol hash is 565857e53d1ca4d739c58d4f8b6e8a6225e30fb00c8809513154b206de675bed. The same frozen 100-frame and tail-volume rule will be applied, and short trajectories will be marked not evaluable, not counted as negative. No replacement of unavailable objects is allowed. The selection command is python3 -B verification/trajectory_followup/select_silica.py.

## 2027-01-01T05:10–05:11Z · Frozen independent SiO2_04 validation

The user requested a sample-out validation without duplicating the coordinator's larger Li15Si4 audit. The first composition's SiO2_03 scan was explicitly exploratory: after inspecting its terminal force summaries I chose a force threshold max(10 eV/Å, twice the first-frame maximum force) and an intersite periodic-contact threshold 0.75 Å. I then used all 12 explicitly electronic-false six-atom SiO2_03 cases and the frozen 12 clean and 12 ionic-limit controls. The resulting 12/12 force excursions, 10/12 short contacts and control counts are recorded with every ID in verification/trajectory_followup/silica_explore_output.txt. The SiO2_04 validation thresholds are fixed from these observations before opening any SiO2_04 trajectory.

For SiO2_04, read the previously downloaded summary only. The six-atom populations are 14 explicit electronic-false, 47 clean and 257 ionic-limit, plus 473 unresolved and other rows. The first matching draft, retained as silica04_protocol_v1.md and silica04_selection_v1.csv, prioritized exact space group without a volume caliper and produced one 47.2% initial-volume mismatch. Before reading any SiO2_04 trajectory, I revised the matching plan to require within 5% volume, then prioritize exact reported space group, then nearest absolute volume with deterministic tie-breaks. The final selection includes all 14 electronic-false IDs and one unused clean and one unused ionic-limit control for each, with 3/14 and 10/14 exact space-group matches respectively. The maximum relative volume difference is 0.037525. Selection is deterministic, outcome-stratified and based on summary metadata; structures are not matched or paired interventions. The fixed seed is PC1909-silica04-validation-20270101. Protocol SHA-256 is 8c02effb073c8ec8ace3860e3e6e1fbf7c47681d2f5715e5984f5572d95af268, selection SHA-256 is 0a265beda78f510b4319c0a884a9bcd32d4d5f945353e114855348a71a0b8432, and summary SHA-256 is 6856d4207befb7af00d9747eeb66b2c2cff6c8608e44fbdcf39a3d7b0c0ad986. Earliest event and the number of returned frames remaining will be reported, including last-frame events, missing or indeterminate cases, and outcome-dependent controls. The plan does not infer the first failed SCF iteration.

## 2027-01-01T05:05–05:16Z · Frozen-rule results and exploratory force/contact analysis

All 46 selected Li15Si4 trajectory objects and all 36 selected SiO2_03 objects were fetched from the public GCS URLs in the selection files, with successful HEAD, HTTP GET, expected length and matching public GCS MD5 for each. Timestamped attempts, generation IDs, per-object SHA-256 and URLs are in verification/trajectory_followup/fetch_events.jsonl and fetch_silica_events.jsonl. The original JSON objects are locally retained under ignored sources/raw/trajectory_followup/ (about 609 MiB for these first 82 objects). No replacement or private data were used.

The frozen Li15Si4 analysis and independent checks were run with:

    python3 -B verification/trajectory_followup/check_metric.py > verification/trajectory_followup/metric_check.txt
    python3 -B verification/trajectory_followup/analyze.py > verification/trajectory_followup/analysis_output.txt
    python3 -B verification/trajectory_followup/check_identity.py > verification/trajectory_followup/identity_check.txt
    python3 -B verification/trajectory_followup/check_temporal.py > verification/trajectory_followup/temporal_check.txt
    python3 -B verification/trajectory_followup/counterexample.py > verification/trajectory_followup/counterexample_output.txt
    python3 -B verification/trajectory_followup/policy_replay.py > verification/trajectory_followup/policy_output.txt

All 23 first archived frame pairs matched in species order, lattice components and fractional coordinates at 1e-6 tolerance, independently checked. All 46 arms passed the independent rolling-volume check. Among 12 selected default ionic-limit / P clean pairs, neither arm triggered the frozen volume rule, in either six-case split. Their default final maximum forces range 0.013286–0.121518 eV/Å, median 0.025115; all 12 P terminal maxima are below 0.01 eV/Å. These are status-selected examples, not a population causal estimate.

The one selected clean-default / ionic-limit-P pair, Li15Si4_02_600044, has an identical first archived frame in both branches. Default finishes clean at frame 181 with maximum atomic force 0.009669 eV/Å. The P branch has a qualifying 100-frame volume window at frames 14–113, then reaches the 2000-frame ionic cap with maximum force 0.917693 eV/Å. Its final 200 frames alternate between mean volumes 421.872746 and 428.166023 Å³. An exploratory independent geometry calculation gives mean consecutive-frame index-matched periodic RMS displacement 0.032417 Å, lag-two RMS 0.00001551 Å, and consecutive force-vector cosine -0.99999886. This establishes a visible two-cycle in this archived path; it does not identify a first failed SCF iteration or show that POTIM alone caused it independently of hardware or numerical implementation.

The post hoc restart-policy replay detects the P oscillation at frame 113, restarts the archived default path from the original matching frame, and credits success after 113+181=294 archived ionic steps under a per-start 2000-step cap. For the 23 selected pairs the replay triggers once, changes 18 to 19 clean exits and charges 26955 versus 25249 archived ionic steps. The rule was used after outcomes were observed, assumes the archived paths replay after restart, and omits restart, electronic and core-hour costs. This is not an established operational safety guarantee.

For the separately frozen SiO2_03 extension, python3 -B verification/trajectory_followup/analyze_silica.py and check_silica.py reproduced the fixed volume classifier on all 36 objects. Among six-atom clean paths, 10/12 have an evaluable tail and 2/10 meet the tail rule; 6/12 are long enough for the 100-frame rule and 1/6 triggers at frame 641, despite clean termination at frame 1325 (SiO2_03_100444). Among ionic-limit paths, 7/12 meet the tail rule and 10/12 trigger in a 100-frame window. Among explicitly electronic-false paths, 0/7 evaluable tails meet the tail rule and 1/3 paths long enough for a 100-frame window triggers. Shorter paths are reported as not evaluable, rather than negative. This clean trajectory is a counterexample to using the fixed oscillation rule as a safe universal early-stop signal.

After seeing terminal force summaries I ran the clearly post hoc silica_explore.py force/short-contact scan, retaining silica_explore_output.txt. The 12 explicitly electronic-false six-atom rows include all such labeled rows in SiO2_03, while each control group has 12 selected rows. All 12 electronic-false trajectories cross the force rule, and 10/12 first exhibit a distinct-atom periodic distance below 0.75 Å in their last three returned frames. Of the 12 clean and 12 ionic-limit controls, respectively 1 and 5 cross the force rule, and none exhibits the short-contact criterion. These exploratory thresholds were frozen before the independent SiO2_04 acquisition. No unreturned electronic step or SCF iteration is included in these counts.

## 2027-01-01T05:22–05:27Z · SiO2_04 held-out result and non-finite-force correction

Completed all 42 frozen SiO2_04 public-object downloads. verification/trajectory_followup/fetch_silica04_events.jsonl records 42 HEAD, 42 download and 42 verified events, with no missing objects and no replacement. Each object's public MD5 and locally computed SHA-256 are recorded, and the raw objects remain ignored under sources/raw/trajectory_followup/. Independently checked that all 14 eligible explicit electronic-false six-atom cases appear exactly once, all 28 controls are unique, each control has the same formula-unit count and an initial-volume difference below 5%, and the actual maximum relative difference is 0.0375244773. There are 3/14 exact initial space-group matches for clean controls and 10/14 for ionic-limit controls. Verification command: python3 -B verification/trajectory_followup/check_matching.py > verification/trajectory_followup/matching_check.txt.

The fixed force and periodic short-contact rules were applied by python3 -B verification/trajectory_followup/silica04_analyze.py > verification/trajectory_followup/silica04_output.txt. All 42 trajectories parsed and had the expected archived frame counts and six-atom composition. In the 14 electronic-false cases the force rule triggered in 14, in all 14 before the last returned frame, with at least 5 frames of lead in 13 and at least 10 in 11. Short contact below 0.75 Å appeared in 10/14, in 7 before the final returned frame, and at least 5 frames before the end in only one (25 returned frames). In all ten cases with both events, the force threshold occurred first. Among the matched controls, the force rule also triggered in 4/14 clean and 9/14 ionic-limit trajectories. Short contact was not observed in any of 14 clean or 14 ionic-limit controls. Returned-frame lead is not a known lead to an SCF failure or to a usable restart point.

The first independent NumPy check failed on SiO2_03_100167: ordinary Python max had ignored one NaN force component at frame 30 while NumPy max propagated it. Preserved the initial output and sanitized failure in contact_independent_attempt1.txt and contact_independent_attempt1_error.txt, plus v1 results. A scan of all 78 selected SiO2_03 and SiO2_04 files found exactly one non-finite force component, in that frame, and none in the SiO2_04 validation objects. Revised the code to take the maximum only over complete finite atom-force vectors, record every affected frame, and regard that maximum as a lower bound when a component is non-finite. In SiO2_03_100167, another fully finite atom's norm already exceeds the threshold at frame 30; earlier frames have no non-finite components, so the observed onset remains frame 30. The group counts and event leads did not change. The non-finite audit is verification/trajectory_followup/nonfinite_audit_output.txt.

A separate vectorized NumPy implementation then scanned all 78 SiO2 objects and reproduced every first force and first contact event. It uses 27 periodic images after fractional wrapping, and independently checks a reciprocal-vector bound on each examined frame to prove no image outside that cube could lie within 0.75 Å. The maximum observed bound is 0.59452745, below the sufficiency limit 1.5. Complete output is verification/trajectory_followup/contact_independent_check.txt; NumPy 2.0.1 was run with OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1. Synthetic contact tests cover a strict 0.75 Å boundary, wrapped cells, skew cells and a degenerate cell. These comparisons concern the earliest of two specified observable proxies in returned JSON frames, not an SCF history.

A subsequent overlap audit of the actual summary messages found that all 12 discovery and all 14 validation electronic-false lines also say the XML is malformed and partial data were available. The lines additionally contain an ionic-true flag, and 7/12 discovery and 10/14 validation lines explicitly mention float overflow. The full overlap counts for all selected categories are in verification/trajectory_followup/label_audit_output.txt, generated by audit_labels.py. These flags do not establish the physical order of first electronic and ionic failures. The returned JSON frames can contain artifacts from a partial or overflowed XML. This materially limits the interpretation of the force/contact observations.

The post hoc contact-details script finds that, of the 20 observed first short contacts across both SiO2 batches, nine involve O-Si, six O-O and five Si-Si pairs. The largest finite atomic-force site belongs to the closest contact pair in 18/20. Exact per-ID frame, species, indices, periodic shift, distance and force are in contact_details.csv and contact_details_output.txt. These descriptive details were not frozen before inspecting the validation outcome and have no independent held-out interpretation.

## 2027-01-01T05:46–05:48Z · Read-only official refresh and follow-up trace

Ran the read-only verification/trajectory_followup/refresh.py against join.txt, the PC-1909 page, commons_contributions.json, records index and graph, all-state GitHub issue search, issue #17784 and its comments. All eight requests returned HTTP 200. Exact URLs, request times, response byte counts and SHA-256 values are in refresh_events.jsonl; ignored raw responses are under sources/raw/trajectory_followup_refresh/. The accepted export and record graph/index were unchanged from 04:38 UTC and contain no exact PC-1909 entry. The complete all-state search returned 11 broad hits with #17784 as its only literal PC-1909 match. Its issue API now reports closed and accepted, and the new 05:28:55 UTC comment says accepted with status AI-checked. The export appears not yet synchronized; no grade is stated. The two comments were both read. A reproducible compact summary is refresh_summary.json. issue-followup.md now cites #17784 as accepted and describes only the new trajectory work. The original issue.md remains byte-identical to HEAD, SHA-256 da64c09205bac4c1853b0fba6cc03140251d64f3ddc2f8c576fbfef015df4964.

The official pc_trace.py converter was run locally on the native original session into ignored private-cache/trajectory-followup-converted/. verification/trajectory_followup/export_trace.py created a preliminary private export containing only 352 timestamped follow-up tool calls and results through 05:40:11 UTC, after removing one privacy-marker event and redacting 176 username occurrences. System and developer content, private reasoning, conversation messages and later events are omitted; the manifest marks the export incomplete. The official checker reports OK with 158 tool calls and 194 tool results. Native records remain private. The redacted session SHA-256 is b9231434f568a11e94a05badf71ec143162558525b52e29553d51d4e40f99541.

The complete end-to-end check NP_PY=python3 sh verification/trajectory_followup/check.sh > verification/trajectory_followup/check_output.txt completed with TRAJECTORY FOLLOW-UP CHECK PASS and empty stderr. It reverified 124 raw inputs, fixed selections, labels, first-frame matching, volume and contact measurements, independent NumPy checks and generated CSV files. Its SHA-256 is f128d20b571f02dd8a93c43cb129f6e1c6a276da5a0d452a3dfa4921e29387b6. The SiO2_04 output SHA-256 is 4dd1d5ddb8793ad48070b0a39ab18652e266770a40bf4c92c7a75c133abc83b5, and the independent contact-check SHA-256 is 12c4a4a0ae707d7e0bbc6b04864edcd23e7d4f51cee7f253055f980a3f12f13f.

## 2027-01-01T05:54:37Z · Clean archive replay

Exported local commit 2b89c9f6e0410611d61d47b51fc2590ed3d1d404 using git archive into private-cache/followup-clean-2b89c9f/ inside this repository. Copied the four required public summary inputs and hard-linked the 124 already downloaded public trajectory files into that isolated export. The hard-linked objects were read only and all input lengths, GCS MD5 values and SHA-256 values were rechecked by verify_downloads.py. With one numerical-library thread, ran:

    NP_PY=python3 sh verification/trajectory_followup/check.sh > clean_replay_output.txt 2> clean_replay_stderr.txt
    cmp clean_replay_output.txt verification/trajectory_followup/check_output.txt

The full clean replay passed byte for byte, both outputs having SHA-256 f128d20b571f02dd8a93c43cb129f6e1c6a276da5a0d452a3dfa4921e29387b6. The clean replay stderr has zero bytes. The isolated output and scratch records remain under the ignored .private directory. This is an isolated code replay with locally cached, hash-verified public inputs, not a second independent data acquisition.

Corrected the root and verification README wording around the earlier Li15Si4 crossing: at an equal cap, P's lower curve exceeds all four comparator upper curves on 73–77 and 79–2000. The 1068-step count of 703 first exceeds the largest comparator upper bound evaluated at its full 2000-step cap, 702. The underlying tables and published issue.md were not changed. The user-requested follow-up draft has 18 official headings, four unchecked confirmation/credit boxes, and separately identifies the increment relative to accepted issue #17784.

At 05:55 UTC the private native-session conversion and redacted follow-up tool-event export were refreshed through 2027-01-01T05:55:04Z, now covering the official acceptance refresh and the clean-replay result. The earlier 352-event snapshot remains in commit 2b89c9f. The updated pc-trace/1 export contains 442 timestamped tool events, omits system/developer content, private reasoning, conversation messages and later events, removes 13 events with privacy markers, and redacts 180 username occurrences. The official format checker reports OK for 196 tool calls and 246 tool results. Its SHA-256 is a7fb1cb7c787cf60fa570298ee354a97575950c1d7965a1801fbfcc2ae5ff96f. The manifest marks the export incomplete, and the native session is retained privately.

## 2027-01-01 UTC, paired-path extension

The [complete coordinator log](verification/paired/log.md) records source refreshes, all commands, thresholds, failures, controls, timings and results from 04:22 to 06:14. [Offline arithmetic](verification/paired/audit.log), [two raw-frame calculations](verification/paired/independent.log), [transport proof verification](verification/paired/transport-verify.log) and [the follow-up manuscript](verification/paired/README.md) accompany the revised local draft. The earlier silica text was committed at f559e0d. The integrated version adds the 770 paired histories, clock-versus-path test, rule failure and matched controls. In the 06:05:36 read-only refresh the old #17784 had the accepted label and an AI-checked decision.

## 2027-01-01 UTC · Official review and reproducibility

The 06:33:17 UTC Physics Commons snapshot lists [#17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784) as B, AI-checked. It identifies an earlier audit dependency on private local documents. The [repair record](verification/paired/log.md) details the missing initial-volume field, embedded five public summaries, explicit hash checks, first clean run, line-ending mismatch and successful 10-command replay. It records all four attempts, including the original failures. The new [standalone command](verification/advance-replay/replay.py) and [complete outputs](verification/advance-replay/manifest.json) cover 17 archived checksums. The raw path verification and silicon dioxide validation have separate data instructions. [Follow-up submission](issue-followup.md) · [Paired path study](verification/paired/README.md) · [Silica control](verification/trajectory_followup/README.md)

## 2027-01-01 UTC · Research trajectory

The [research-only export](trace/) contains 169 dated events selected from the earlier research and follow-up. The [manifest](trace/manifest.json) lists omissions. All native identifiers and execution metadata are omitted. Storage paths in the public logs are portable or redacted. Trace SHA-256 `63405d08512dca844bbc18260dd31ec454a3bce6e17278d441e072f4809f9a2e`. The [official format check](trace/trace_check.txt) passed. Native records and earlier exports are retained privately.

## January 1, 2027 · Publication checks

At 2027-01-01T07:41:26.706769+00:00 the all-state GitHub search, official page, accepted results, records graph and status records were checked again. Earlier accepted results for PC-1909 were #17784. The official find.py keyword search used `AIRSS failed DFT relaxation trajectories lithium silicon`. The title, result, credit and other fields are archived in the [submission](issue-followup.md). The [follow-up trajectory](trace/) supersedes preliminary local exports. The earlier audit output is in check_output.txt and the follow-up output is in [standalone.log](verification/advance-replay/standalone.log).
