# Li1Si1 initial-volume equal-budget audit

This folder is an independent, read-only analysis of the three public Cheon
Li1Si1 batches. The batches use the same LiSi composition, eight formula units
per cell wherever the starting metadata is present, eight cores, the same
VASP workflow in Table 1, and a 2,000 ionic-step cap. The target cell volumes
are 320, 400, and 560 A3 in Li1Si1_02, Li1Si1_03, and Li1Si1_04.

The main comparison fixes 2,000 planned suffix slots, 1 through 2,000, in all
three batches. This gives every condition the same cap budget B = 2000*t at
cap t. Equal suffixes are labels only. They are not treated as the same
random structure. The raw starting volume ranges are disjoint, and no shared
suffix has the same exact recorded formula-unit count and initial volume.

analyze_volume.py parses the local public summaries and writes the report and
CSV tables. It keeps the following categories separate.

* clean is an empty-message row with a finite terminal energy and a reported
  terminal step.
* ionic_right_censored is explicitly electronically converged and ionically
  unconverged. These rows reach the 2,000-step cap and receive no success
  credit.
* electronic_false and error are explicit non-success rows.
* partial_or_unresolved has no usable clean-convergence status, usually a
  malformed partial output. It is an unknown result.
* A planned suffix without a summary row is missing, also unknown.

The strict upper envelope gives every partial or missing slot a free success
credit and keeps explicit errors, electronic failures, and ionic right-censored
rows as failures. A second liberal envelope also credits explicit errors and
electronic failures. The lower curve contains only observed clean exits by the
cap. At the common 2,000-slot budget, the strict bounds are

| target volume | clean lower | conservative upper | lower rate | upper rate |
|---:|---:|---:|---:|---:|
| 320 A3 | 1,955 | 1,967 | 97.75% | 98.35% |
| 400 A3 | 1,923 | 1,934 | 96.15% | 96.70% |
| 560 A3 | 1,912 | 1,926 | 95.60% | 96.30% |

Therefore the 320 A3 condition has a strict lower-bound lead over both the 400
and 560 A3 conditions at this equal slot and cap budget. With the liberal
error-credit envelope, the 320 A3 lower curve first exceeds the 400 A3 upper
curve at cap 112 and the 560 A3 upper curve at cap 89. Under the strict
partial/missing envelope, the corresponding intervals begin at caps 75 and 66,
with a one-cap tie at 83 for the 400 A3 comparison.

The ten 200-slot partitions of suffixes 1 through 2,000 are retained in
window_sensitivity.csv. The aggregate 320 A3 lead over 560 A3 is positive in
9 of 10 windows under the strict bound. The 320 A3 versus 400 A3 result is
positive in 6 of 10 windows, with ties or reversals in the remaining windows.
This is a sensitivity check on the fixed-slot selection, not a paired trial
analysis.

archived_budget.csv is a separate sensitivity calculation over all available
starts. It chooses the cheapest observed clean terminal paths and grants
unknown rows free success credit. This is an optimistic archived-path oracle
with advance outcome knowledge, so it is not an operational scheduler. At a
4,000,000-step allowance, the full-batch 320 A3 lower rate is 97.06%. The
strict and liberal upper rates for 560 A3 are 96.30% and 97.00%. If every 320
A3 clean-path step is assigned an unknown multiplicative price q relative to
the 560 A3 step price, the archived-path lead remains strict for

* q < 2,000,000 / 1,294,559 = 1.544927655 under the strict partial/missing
  upper policy.
* q < 2,000,000 / 1,327,817 = 1.506231657 when explicit errors are also
  credited.

These q thresholds are a sensitivity result for the archived path oracle. The
public summaries do not report SCF iterations, memory, wall time, or a
volume-dependent CPU price, so the equal ionic-step analysis is not an equal
CPU-hour claim.

## Reproduction

Run from the project root with Python 3.10 or later.

    python3 -B PC-1909/verification/volume_equal_budget/analyze_volume.py \
      > PC-1909/verification/volume_equal_budget/replay.txt

The script reads only these local source objects, downloaded from the public
Cheon release paths.

* https://storage.googleapis.com/gresearch/crystal-relaxations/Li1Si1_02/summary.txt
* https://storage.googleapis.com/gresearch/crystal-relaxations/Li1Si1_03/summary.txt
* https://storage.googleapis.com/gresearch/crystal-relaxations/Li1Si1_04/summary.txt
* https://arxiv.org/abs/2012.02920

The input SHA-256 values are printed at the end of report.txt. The command
list, replay output, and a deliberately failed exact-volume assertion are kept
in this folder.

## Limits

The three batches are independent random draws. They do not share atom-by-atom
initial structures, and their planned counts differ. The equal-budget result
uses a fixed suffix-slot subset to equalize the number of starts. Initial
volume ranges are separated, so the data cannot identify a smooth causal
volume response independently of the random starting-structure distribution.
The result concerns clean convergence within the Cheon AIRSS/VASP workflow.
It does not identify a GNoME-specific failure trajectory or prove a causal
mechanism for GNoME's undisclosed trials.
