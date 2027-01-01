# PC-1909 verification supplements

These folders contain locally replayed, read-only audits of the public Cheon et al. random-relaxation data. They are auxiliary evidence for PC-1909. The GNoME paper does not release the failing GNoME trial structures or VASP logs, so these audits do not identify a GNoME-specific first failed step.

## Equal core-hour finite-archive bound

`corehour_budget/` contains an independent exact-fraction implementation and a separate exhaustive N=5 permutation checker. It validates the 2,853 lower count for any 3,000-slot Li1Si1_02 subset when its full archived cost fits B = 414,500 core-hours, and the 2,648.5694307883 expected-success upper bound for Li1Si1_03 after crediting every non-ionic row. It also prints the independent-permutation win lower bound 0.9777373596121202, the no-independence bound 0.8708764392384861, and the sensitivity to rounded totals and omitted costs. The proof assumes a nonnegative additive archived core-hour model and is not a causal or GNoME-specific result.

## Li15Si4 matched-start ionic-step budget

`li15_budget/` compares the five Li15Si4_02 batches from Cheon Table 1. The POTIM 0.8 batch (`p`) has 800 IDs. The other four arms are compared on the same ID set. `baseline.py` verifies the published row counts and means. `budget.py` verifies exact start metadata where present, produces the lower and conservative upper completion curves, transition counts, block partitions and formula-unit partitions. `work.py` computes an adversarial optimistic oracle that lets each comparator choose its best available arm per ID and treats missing, generic error, partial and electronic-failure records as free comparator successes. `size_weights.py` gives the two formula-unit step-price frontier.

Replay from this directory with one CPU thread:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 baseline.py > replay_baseline.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 budget.py > replay_budget.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 work.py > replay_work.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 size_weights.py > replay_size_weights.txt
```

The replay matches the copied source outputs byte for byte. At a 2,000 ionic-step cap, `p` has 781 clean terminations. The four comparator upper envelopes are 702, 686, 688 and 700. At equal caps, the P lower curve is strictly above all four comparator upper curves on steps 73–77 and 79–2,000. At 1,068, the P count of 703 first exceeds the maximum comparator upper bound at the full 2,000-step cap, 702. The all-ID optimistic oracle can credit at most 764 distinct comparator successes within the P upper cost of 448,379 archived ionic steps. The next distinct comparator success requires 449,591 steps. The total cost to credit all 781 P successes is 478,042 steps. The same comparison gives a strict two-formula-unit step-price threshold `q < 9257/1829 ≈ 5.06124` for P to lead under the documented allocation.

This is an archived ionic-step budget. It does not equal CPU time, SCF iterations, memory, parallel efficiency or GNoME calculation budget. The paper reports eight cores for the default arm and 96 for the variants. Two of the eight ID blocks have a negative P margin under the same optimistic oracle, so the aggregate result does not imply every block is favorable. Energy changes are conditional on both arms having clean terminations. In 671 common clean default/P pairs, the median P-minus-default ionic-step change is -314, the mean is -381.25, 657 are faster, one ties and 13 are slower. The mean absolute energy difference is 0.002737 eV/atom, 26 pairs are at least 0.01 eV/atom lower in P and 16 are at least 0.01 eV/atom higher. A clean exit does not certify the same local minimum.

## SiO2 batch audit

`silica_audit/` replays the seven-batch SiO2 audit from the public summaries. `audit_source.py` writes `report.txt` and reproduces the copied source report byte for byte. The audit keeps planned trials, missing rows, unresolved messages, explicit electronic-false rows and ionic caps separate. It confirms that SiO2_03 and SiO2_04 have early electronic-failure records, while SiO2_06–09 use a 3,000-step ionic cap. The volume-window bounds are post-hoc descriptive bounds with missing metadata assigned adversarially. They do not establish causality or equal compute cost.

The source protocol, copied scripts and original output snapshots are retained beside the replay outputs. `attempt-1.txt` records the earlier failed ID-range assertion and is preserved as a failure record.

The complete coordination derivation is retained as `li15_budget/coordination_README.md` and `li15_budget/coordination_log.md`. `li15_budget/compare_all_caps.py` independently joins the local `curves.csv` with the second implementation's 22,000 group-cap rows, and `replay_compare_all_caps.txt` records the exact all-row match. The copied `comparison.txt` is the source snapshot. The local script changes only the relative path to the sibling independent replay directory.

## Independent Li15Si4 replay

`li15_budget_independent/` contains a second implementation of the Li15Si4 audit. Its main output and independent cost histogram match their copied source outputs byte for byte after local path normalization.
