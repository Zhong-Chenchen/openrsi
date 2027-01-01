# Volume equal-budget audit log

This folder records the independent second-round analysis for PC-1909 item 2.
Only local copies of public Cheon data were read. No DFT jobs, network writes,
or external submissions were made.

## Inputs and parameter match

The three Li1Si1 summaries are the cleanest same-chemistry comparison in the
Cheon release. Table 1 of arXiv:2012.02920 lists 5,000, 3,000, and 2,000
planned trials at target volumes 320, 400, and 560 A3, with eight formula units
per cell, eight cores, and a 2,000 ionic-step maximum. The local parser verifies
that every row with recorded starting volume and formula-unit count has nfu=8.
The recorded starting volume ranges per formula unit are 38.0028–41.9972,
47.5014–52.4977, and 66.5042–73.4940 A3, respectively.

## Status classification

The parser uses the summary message and energy fields. Empty-message finite-
energy rows are clean. Explicit electronic-false rows are electronic failure.
Explicit electronic-true plus ionic-false rows are right-censored at the ionic
cap. The literal error rows are known VASP-error non-successes. Malformed or
otherwise unresolved rows have unknown success status. Planned suffixes without
a row are missing. The report never merges missing, right-censored, and clean
rows.

## First failed probe retained

The first probe assumed the recorded initial volume field was exactly equal to
the Table 1 target volume. It failed on the first Li1Si1_02 row because the
recorded random-cell volume is 321.84418542901994 A3 rather than exactly 320.
The failed command and traceback are in failed_attempt.txt. The final analysis
uses the Table 1 target to label the batch and the recorded volume only for
metadata range checks.

## Strict equal-budget construction

The planned counts differ across batches, so the strict comparison fixes the
same natural suffix slots 1 through 2,000 in all three batches. It is a fixed
selection rule and does not use status outcomes. Every slot receives the same
cap t, giving a common allowance B=2000*t ionic steps. At each cap, the lower
curve counts clean terminal rows with steps at most t. The strict upper curve
credits every partial or missing slot as a success and leaves explicit errors,
electronic failures, and ionic right-censored rows as failures. A liberal upper
curve also credits explicit errors and electronic failures.

At t=2,000 and B=4,000,000, the strict bounds are 1,955/1,967 for volume 320,
1,923/1,934 for volume 400, and 1,912/1,926 for volume 560. Therefore the
320-volume lower bound is strictly above both comparator upper bounds. The
strict lower-vs-upper intervals begin at cap 75 against volume 400 and cap 66
against volume 560. With the liberal error-credit policy they begin at 112 and
89. The full curves are in equal_slot_curves.csv.

## Selection sensitivity

The fixed 2,000-slot range is partitioned into ten 200-slot blocks in
window_sensitivity.csv. The 320-volume lower bound exceeds the 560-volume
strict upper in 9/10 blocks. It exceeds the 400-volume strict upper in 6/10
blocks. This partition result keeps the aggregate claim from being read as a
universal block-level effect.

## Equal-total archived-path sensitivity

archived_budget.csv uses all available starts and sorts observed clean terminal
step counts. For a total budget B it chooses the cheapest known clean paths and
credits unknown rows at zero cost. This is an optimistic path-selection oracle
with advance knowledge and is included only as a sensitivity analysis. At
B=4,000,000 the 320-volume lower rate is 97.06%, while the volume-560 strict
and liberal upper rates are 96.30% and 97.00%. Pricing every volume-320 clean
step by q relative to a volume-560 step gives exact q thresholds 1.544927655
(strict unknown policy) and 1.506231657 (liberal error credit).

## Replay

The script was compiled and run with Python 3.10. A second run was compared
byte-for-byte to report.txt. The source SHA-256 values are printed in report.txt
and the command sequence is in commands.txt.

## Limitations

The batches are independent AIRSS random draws, not paired structures. Shared
suffixes have no exact initial formula-unit and volume matches. Initial volume
ranges are separated, so starting-volume effects remain confounded with the
random structure distribution. Ionic steps are an archived work unit. The
public records do not provide SCF iterations, wall time, memory, or
volume-dependent CPU pricing. The result is evidence for this Cheon workflow,
not a GNoME-specific trajectory or causal proof.
