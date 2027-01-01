# PC-1909 · Matched Li₁₅Si₄ relaxation budgets

The public Cheon Li₁₅Si₄ data permit a matched study of changing VASP POTIM from 0.4 to 0.8. The source reports the five aggregate rows and discusses final energies. This audit adds paired transitions, conservative envelopes at every cap, a total-work allocation bound and its exact sensitivity to relative cell-size prices. These are exploratory, deterministic finite-data results. The undisclosed GNoME failure mechanism and its starting-volume intervention remain open. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/) · [Cheon et al., v3](https://arxiv.org/abs/2012.02920)

## Data and replay

Use the five public summary.txt files in the Cheon Google Research release. Their SHA-256 values are in [baseline.txt](source_baseline.txt). The scripts default to PC-1909/sources/raw in the project. A fresh replay in this audit folder uses curl and the Python 3.10+ standard library.

~~~sh
mkdir -p inputs
for d in Li15Si4_02 Li15Si4_02_fa Li15Si4_02_k Li15Si4_02_k2 Li15Si4_02_p
do
  curl -fsSL "https://storage.googleapis.com/gresearch/crystal-relaxations/$d/summary.txt" -o "inputs/${d}_summary.txt"
done
python3 -B baseline.py inputs
python3 -B budget.py inputs
python3 -B work.py inputs
python3 -B size_weights.py inputs
~~~

Section 0.1.3 describes reuse of the selected starts. The p and k2 arms share all 800 IDs, default has 784 of them, fa 798 and k 799. Initial space group, exact printed volume and formula-unit count match in all intersections. Nine IDs lack these fields throughout. The measured triples on this support are unique in each arm. Summary fields alone cannot establish atom-by-atom identity. The IDs cover 1 through 100 in each of eight leading-digit blocks. Treating these as a partition avoids any independence assumption.

Clean exits have empty messages and reported terminal energies. All five Table 1 counts and mean clean step counts reproduce at published precision. The control arms are default, the Li pseudopotential with the alternate electronic optimizer (fa), and two altered k-mesh spacings (k and k2). Arm p changes the ionic step size. Table 1 lists eight cores at default and 96 for each variant. K meshes, potentials and algorithms influence the work per step and physical target. The unit here is an archived ionic step. [Baseline](source_baseline.txt)

## Fixed cap per start

For arm a, let L_a(t) count clean records that terminate by step t. Set U_a(t) equal to L_a(t) plus one for every missing ID, generic error, partial output or explicit electronic failure of that arm. This credits even electronic failures as hypothetical successes to favor the competitor. A clean run ending later than t scores zero at t. An explicit electronically converged, ionically unconverged run reaches step 2,000 and scores zero throughout. Treating these archive-prefix counts as shorter reruns requires the same trajectory prefix and stopping at the first clean convergence.

| Cap | Clean p | Default upper | fa upper | k upper | k2 upper | Minimum lead |
|---:|---:|---:|---:|---:|---:|---:|
| 250 | 230 | 103 | 89 | 81 | 77 | 127 |
| 500 | 456 | 256 | 249 | 239 | 220 | 200 |
| 1,000 | 678 | 491 | 485 | 461 | 455 | 187 |
| 1,500 | 756 | 620 | 610 | 608 | 609 | 136 |
| 2,000 | 781 | 702 | 686 | 688 | 700 | 79 |

Strict inequality L_p(t) > max U_a(t) over the four controls holds on the integer intervals 73–77 and 79–2,000. The margin at 78 is zero. L_p(1,067)=702 and L_p(1,068)=703. At 1,068 steps the observed count first exceeds the largest fixed-arm upper bound at 2,000. All eight blocks individually exceed their own four fixed-arm 2,000-step upper bounds by a cap of 1,429. [All 22,000 comparisons](curves.csv) · [Transitions](source_budget.txt)

Of the 98 default ionic-limit cases, 94 finish cleanly in p and four again hit the limit. Of 674 default successes, 671 also finish in p, one reaches the ionic cap and two have partial output. Among the 671 common clean exits, p takes fewer steps in 657, exactly the same number in one and more in 13. The median change is −314 steps. Scaling reported cell energies by 19 atoms per formula unit gives a mean absolute change of 0.00273749 eV/atom. There are 26 decreases and 16 increases of at least 0.01 eV/atom, with maximum absolute change 0.279374 eV/atom. Different terminal minima remain possible.

## Total-work bound allowing per-start control selection

Charge every clean p run its recorded step count and every other p ID the maximum 2,000. Running all 800 costs at most 410,379 + 19 × 2,000 = 448,379 units under this convention and supplies 781 clean exits. Give a comparator advance knowledge of all control outcomes. Allow a different control for every start and permit skipping starts. Each ID counts at most once. For each control and start the most favorable cost of one success is the observed clean time, infinity for a certified ionic-limit miss, and zero for every other status including absent. Let c_i be the minimum across the four controls for ID i. Credit all 32 zero-cost opportunities. Fourteen starts have no available control success even under these rules.

Any k distinct starts cost at least the sum of the k smallest c_i. The optimistic relaxation attains that sum by choosing the cheapest opportunities, since costs are additive and the rewards are unit counts. The 764 cheapest sum to 448,000 and the 765 cheapest to 449,591. Thus **at the same budget of 448,379 ionic steps, the controls can supply at most 764 distinct successes, compared with 781 observed for p**. Matching 781 would require at least 478,042. These claims concern selection among fixed archived paths, with up to 2,000 steps per path. New algorithms or switching optimizers midway would require new observations. [Cost curve](oracle.csv) · [Full comparison](source_work.txt)

At a p cap of 1,068 the mixed control upper bound is 735 at the corresponding p budget, above 703. Under the 2,000-step cap the separate total-budget comparisons in blocks 4 and 6 admit control leads of one and two. The aggregate comparison allows reallocation among all 800 starts.

## Sensitivity to cell-size prices

Define a common price 1 for one-formula-unit steps and q>0 for two-formula-unit steps, across all workflows. Charge the nine unknown-size p jobs at the higher price. The p cost is at most 142433 + 287946 q + 18000 max(1,q). The comparator gets all nine unknown-size credits for free, so must still find 772 credits among known sizes. Its feasible counts are limited to 388 one-unit and 389 two-unit successes. For each of the six possible one-unit counts 383 through 388, sort costs separately within the two size classes. Taking the minimum of the six allocation costs proves strict separation for **0 < q < 9257/1829 ≈ 5.06124**. For q≥1 the first tie uses 388 and 384 successes with cost 179461 + 298630 q. The difference from the p upper charge is 37028 − 7316 q. At q=5 the minimum gap is 448 and at q=6 it is −6,868. The endpoint belongs to this conservative price model. Workflow-dependent SCF and wall-clock costs remain unmeasured. [Cost lines](source_size_weights.txt) · [Exact arithmetic](size_weights.py)

An independent implementation reproduced the five baselines, metadata agreement, budget intervals, transitions and uniform-price total comparison. Its frequency-table cross-check also recovers the three adjacent cost totals. [Independent run](../li15_budget_independent/source_output.txt) · [Independent cost check](../li15_budget_independent/source_total_histogram.txt)
