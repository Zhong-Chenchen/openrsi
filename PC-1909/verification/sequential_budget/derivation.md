# Derivation and verification protocol

## Data and classifications

For Li1Si1 batches 02, 03 and 04, use precisely the planned identifiers ending in integers 1 through 2,000. A row with a blank message, a finite numeric energy in eV and a recorded terminal step between 1 and 2,000 is clean. A row explicitly reporting electronic convergence true and ionic convergence false at step 2,000 is an ionic-limit failure. A missing summary row, malformed or partial XML, a generic error, and any explicit electronic-failure row are unresolved for the conservative comparisons. Generic errors and explicit electronic failures receive success credit in the comparator upper bounds, although the source labels them as non-clean.

The table lists exact counts for the selected slots. `Other` includes generic error, partial and missing rows. It is a success only in the comparator upper bound.

| nominal volume | clean | ionic limit | other | clean-step sum |
|---:|---:|---:|---:|---:|
| 320 Å³ | 1,955 | 21 | 24 | 1,058,294 |
| 400 Å³ | 1,923 | 47 | 30 | 1,113,740 |
| 560 Å³ | 1,912 | 60 | 28 | 1,187,163 |

The initial cells have eight formula units where recorded. The initial-volume and size fields in the summaries supply the directly observed cell-volume ranges in the companion README. The 2,000-step ceiling is from Cheon Table 1 and is verified for every explicit ionic-limit row in these pools.

## Deterministic finite-pool bound

For a pool of N starts with C recorded clean exits and clean terminal steps `s_i`, define

```
W = sum(s_i for each recorded clean exit) + 2000 * (N - C).
```

Run the N starts in any order, stopping each at its first terminal event or at 2,000 steps. Each unknown or failed row receives a reserved 2,000-step charge even if it stops earlier. Therefore `W` is an upper bound on the total ionic-step charge needed to realize all C recorded clean exits, under the recorded-trajectory and single-run cap assumptions. If an unresolved row would also succeed, the actual clean count can only increase. This bound does not include structure generation, setup, restarts, electronic iteration counts, core-hours, wall time or other costs outside the counted ionic steps.

For the 320 pool, `W = 1,058,294 + 45 * 2,000 = 1,148,294`, and `C = 1,955`. For a comparator with I explicit ionic-limit failures, at most `N-I` starts succeed even if every other result is free and successful. The 400 and 560 comparator upper bounds are `2,000 - 47 = 1,953` and `2,000 - 60 = 1,940`. Thus the 320 lower bound strictly exceeds each comparator upper bound at the same 1,148,294-step budget. No success-cost sorting, hindsight selection of starts, distributional assumption or confidence interval is needed for this finite-pool statement. The selection of the suffix range and comparison was made after inspecting the dataset.

## Sequential randomized replay

For each seed `0..999`, label `02`, `03` or `04`, and slot `1..2000`, form the UTF-8 string `PC1909|<seed>|<label>|<slot>` and sort the slots by its SHA-256 digest. This is an outcome-blind, deterministic pseudo-random ordering with independent batch-specific keys. A running prefix receives one of two accounting policies.

* **Lower policy.** A recorded clean exit costs its terminal step and earns one success. Every other slot costs 2,000 and earns none. This pessimistically reserves the whole cap even for an error that terminated early.
* **Upper policy.** A recorded clean exit costs its terminal step and earns one success. An explicit ionic-limit row costs 2,000 and earns none. Every other row is a free success. This can only favor the comparator under the stated cap and recorded-status assumptions.

At budget B, take the longest prefix whose assigned cost is at most B. If the remaining budget only partially funds the next start, it contributes no success. Free upper-policy rows at exactly exhausted budget can be credited, further favoring that bound. The source script evaluates B = 250,000, 500,000, 750,000, 1,000,000 and 1,250,000. For each B it prints all means, medians, nearest-rank percentiles, minima and maxima. At B = 1,000,000 the median and the nearest-rank 2.5% and 97.5% points are:

| quantity | median | 2.5% | 97.5% |
|---|---:|---:|---:|
| 320 lower | 1,702 | 1,678 | 1,726 |
| 400 upper | 1,616 | 1,588 | 1,643 |
| 560 upper | 1,484 | 1,449 | 1,511 |
| 320 lower minus 400 upper, per sampled order pair | 86 | 48 | 123 |
| 320 lower minus 560 upper, per sampled order pair | 218 | 180 | 259 |

The 1,000 paired-by-seed differences are positive in both comparisons. The labels within a pair represent different structures and are not a matched physical experiment. The finite set of seed outcomes is not a confidence interval for a new set of AIRSS draws. The percentile rows are order statistics of the fixed archive, with no additional interpolation.

## Size-stratified composition bounds

Let N be the number of recorded starts whose cell size is in a specified set, C the recorded clean exits within them, I their explicit ionic-limit failures, and U the number of planned starts whose size is unrecorded. For any assignment of those U starts to the selected cell-size group and any resolution of the unknown statuses, the success fraction is bounded by

```
C / (N + U) <= actual fraction <= (N - I + U) / (N + U).
```

The lower bound adds all unknown-size starts as failures. The upper adds them as successes and treats every recorded non-ionic row as a success. Adding a failure to the denominator can only lower a fraction, while adding a success can only raise it, so the bounds cover all assignments to the size group.

For Li2Si1_02 with 5 or 6 formula units (15 or 18 atoms), N = 838, C = 813, I = 17 and U = 43. Its lower bound is `813 / 881 = 0.92281498`. For SiO2_04 at the same atom counts, N = 1,632, C = 9, I = 237 and U = 473. Its liberal upper bound is `1,868 / 2,105 = 0.88741093`. The lower exceeds the upper by 3.540406 percentage points. These are observed-size categories with adversarial treatment of unknown sizes. They do not control the chemical species, initial-volume distribution, cell shapes, atomic separations, space-group distribution or undisclosed calculation differences.

## Independent check of the earlier volume audit

The verifier reads each summary with Python's CSV parser and independently classifies records. It constructs clean counts by sorting terminal steps and using a cumulative search. It checks all 2,000 caps against the prior `equal_slot_curves.csv`, for the clean lower count, partial-or-missing upper count, and additional error-credit upper count in each batch. This is 18,000 count comparisons, with the budget column checked as well. It separately verifies finite clean energies, 2,000-step ionic limits and the hashes of all seven raw summaries. The official problem has no machine checker.
