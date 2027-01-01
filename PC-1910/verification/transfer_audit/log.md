# Transfer intervention independent audit log

## 2027-01-01 · Stage start

Read-only audit of ../research/verification/PC-1910-transfer. No files in that staging directory and no root README, issue-followup or root log are modified. This directory is the only write target for this audit. The audit uses one CPU thread and no GPU.

The first inspection read interaction-plan.md, intervene.py, interaction_score.py, run-oq.log, run-mp.log, interaction/results.csv, interaction/structures.csv, freeze.py, panels.py, score.py and independent.py. The stage lock reports 42 files with prediction lock timestamp 2027-01-01T05:12:19.770145+00:00. run-oq.log and run-mp.log report successful packed feature hashes and per-seed coefficient checks. A direct replay of intervene.py --pack OQ was also attempted from PC-1910. It failed at m=1 with ValueError while reshaping sparse advanced-index output, after the existing packed OQ feature archive had already been produced. This failure is retained as an input-code defect. The independent implementation will enumerate sparse site rows directly and will not call pack() or trust its advanced indexing.

## 2027-01-01 · First independent OQ replay caught site-index grouping bug

The first independent support pass wrote support-OQ.csv with 365181 and 406447 cover mismatches. The cause was isolated before accepting any forecast result. prepare_test_sites collected colors by motif size but assigned each group a contiguous range from the original crystal-major site order. That made m-group metadata attach to the wrong global sites. The erroneous CSV is retained as support-OQ-index-bug.csv. The replay stopped before any result was accepted. The fix stores an explicit global site-index list for every m group and uses those indices for colors, weights, central species, support flags and structure reduction.

## 2027-01-01 · Post-processing fixes and first complete OQ replay

After fixing the m-to-global-site mapping, support flags matched the packed archives exactly at both OQ sizes. The first complete OQ replay also exposed a separate independent forward mistake in the audit code. It omitted the first SiLU after the layer-0 preactivation and applied a sigmoid to the scalar output, giving raw prediction deltas up to 5.96 and interaction deltas up to 14.36. No result was accepted. The staged implementation applies SiLU to the layer-0 preactivation, then the layer-2 affine plus SiLU, then the layer-4 linear output. The audit code is corrected to that sequence and to flatten the mask batch before the layer-2 matrix product. The completed OQ replay nevertheless verified that all 12 saved weight replays finished, and the earlier replay-OQ.csv with deltas from the correctly assembled layer-0 coefficients is retained for comparison. The post-processing mismatch report was 476 interaction rows and 98,992 structure fields and is retained in the terminal log through the current audit trace.

## 2027-01-01 · Preserve failed OQ replay explicitly

The current replay-OQ.csv was produced by the intermediate forward implementation that omitted the first SiLU and applied the wrong output operation. Its raw deltas range from 3.40 to 5.96 and its interaction deltas from 6.33 to 14.36. It is renamed replay-OQ-failed-forward.csv and will never be used as a success record. No earlier correct replay CSV is claimed to exist. The staged direct.py audit independently passed 3,864 mask-coordinate/model cases at 1e-14 scale. The corrected CSR replay is rerun only where needed, and its scope is reported separately.

## 2027-01-01 · Corrected independent replay outcomes

After the explicit m-to-global-site fix, OQ support flags matched the packed cover arrays at both sizes with zero mismatches. The OQ fixed CSR replay covered 158 structures (95 low and 63 high), all six graph seeds and both sizes. Raw prediction differences were at most 5.377388498928326e-7 and interaction archive differences at most 4.884981308019e-15. Support fixed-sites count was 1,807 at each size with zero cover mismatches.

The MP full CSR replay covered all 3,265 test structures, six graph seeds and both sizes. It reported raw prediction maximum 1.9876569856691617e-6, interaction maximum 4.6629367034256575e-15, and zero exposure or unseen mismatches. The MP fixed CSR replay covered 154 structures (87 low and 67 high), with raw maximum 1.1584868095937395e-6, interaction maximum 2.7200464103316335e-15, and zero support mismatches. Fixed support sites were 6,603 at each size.

The saved-stage post-processing then matched interaction/results.csv and interaction/structures.csv exactly for both datasets. OQ postprocess summary has 95/63 fixed rows, 12 independent replay rows, zero support mismatches, zero interaction CSV mismatches and zero structure mismatches across 12,374 rows. MP has 87/67, 12 replay rows, zero support mismatches, zero interaction CSV mismatches and zero structure mismatches across 3,265 rows. The independently reproduced high-side order4, tolerance .10, both-size values are OQ baseline 49/63, edited 46/63, pooled scalar robust 40/63, independent-term robust 36/63. MP is 35/67, 24/67, 14/67 and 13/67.

The stage direct.py was read and its direct.log copied to staging-direct.log. It reports PASS all direct mask coordinates and outputs 3864 over 332 fixed structures and 30 graph weights, with per-case maxima below 4.56e-15. This is retained as a separate packed-input check. The current stage intervene.py m=1 sparse failure remains in stage-intervene-oq.log even though the stage source and interaction archives now reflect the corrected extraction.

The audit scope does not include a six-seed MP composition model because no such weights are present in the stage lock. OQ composition base prediction replay was already saved as composition-OQ.csv with maximum difference 9.407830909857751e-7. No MP composition result is substituted from the older three-seed root cache.

## 2027-01-01 · Final scope correction

After renaming the failed OQ replay, postprocess-summary-OQ.json correctly reports independent_replay_rows=0. The OQ independent weight evidence is the fixed-csr-replay-OQ.csv file, covering all 158 fixed structures, 12 graph weights, raw deltas below 5.38e-7 and interaction deltas below 4.89e-15. The prior log sentence describing 12 OQ replay rows refers to the intermediate file before the failed-forward rename and is superseded by this explicit scope correction. MP retains replay-MP.csv for all 3,265 structures and 12 weights.

## 2027-01-01 · Formula-level gap closure

compare_gap_summary was corrected to accumulate pair counts and to sort OQ formula keys after conversion to the human-readable element-symbol string, matching panels.py and np.unique ordering. It builds each formula's low/high Cartesian product directly and repeats the 3,999 draw seed-191057 bootstrap. The final OQ and MP postprocess summaries both report gap_csv_mismatch_count 0 in addition to zero support, interaction and structure mismatches. gap-check-OQ.csv and gap-check-MP.csv are the independent formula-level outputs.

The audit scripts accept the temporary stage through --stage ../research/verification/PC-1910-transfer. After integration into the repository, the equivalent invocation is --stage verification/transfer. No file outside verification/transfer_audit was modified by this audit.

## 2027-01-01 · Final artifact naming

Failed intermediate artifacts are explicitly named summary-OQ-failed-forward.json, summary-MP-failed-structure-key.json, run-independent-OQ-failed-forward.log, run-independent-MP-intermediate.log and composition-MP-missing.csv. Passing artifacts are replay-MP.csv, fixed-csr-replay-OQ.csv, fixed-csr-replay-MP.csv, postprocess-summary-OQ.json, postprocess-summary-MP.json, gap-check-OQ.csv and gap-check-MP.csv. No __pycache__ or unrelated temporary file is included.
