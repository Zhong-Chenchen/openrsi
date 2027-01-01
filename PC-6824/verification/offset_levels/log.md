# Historical error bounds, January 1, 2027 UTC

The parent snapshot at 02:25 found no exact PC-6824 result or submission. A clean archive replay at f047e34 reproduced the locked H scoring and its independent verification before this extension. Raw plots, the 13,863 H structure count, the 278 H fractions and all other earlier estimates are described in the project log. Here every optimization is retrospective and concerns the historical S19 and S20 aggregates. All numbers are per atom.

## 02:35–02:48 · Distinct correction levels

Re-read the recovered H-out curve and S20 path. Command from the project root

~~~sh
python3 -B scripts/extract_figures.py local/web/arxiv-source.tar | sha256sum
~~~

The resulting SHA-256 was 9f4777bd30b0a5986152b6fa13bb01ad91691ec49ea7c1a659f427fe47d3bf84, identical to results/paper.json. Recovered the one-level 235272/277260 bound first. Dropping both tails and merged bars gave only about 0.27718 for three levels. Keeping 428 exterior records gave 0.305099906225 even when all 890 merged-bar errors were free. Respecting their union of possible bins gave 0.325272307581. With the full endpoint allocation it rose to 0.336258385631. The interval optimization and brute-force enumeration over 166,650 triples agreed.

For a four-level counterexample, initially placed all points at bin midpoints. Enforcing the S19 moment then assigned the supposed exterior mass near 3.85733, inside the display. Positions 75% and 95% of the way from the endpoint nearer zero also failed. Moving in only 40% puts the tail at 4.014280959977 and gives corrected MAE 0.279541387208 under the explicitly listed offsets. Reconstructed every bar from the expanded rows. This is a logical compatibility check with access to residuals.

Retention 0.80 in the relaxed problem gave only 0.28632676. A numerical transition appeared near 0.81843. Used 0.82 as the retrospective sensitivity endpoint, allowing 10⁻⁸ mass error per isolated bin. The minimum of the two corrected endpoint bounds is 0.293480327428.

~~~sh
python3 -B verification/offset_levels/levels.py
python3 -B verification/offset_levels/enumerate_three.py
~~~

Both outputs, in order, are in [check_output.txt](check_output.txt). The programs use integer arithmetic and fractions and have no random seeds.

## 03:07–03:13 · Uniform per-H shifts

The earlier relaxed quantile bound 0.231349 did not separate the 92-bin case from the 8,036-source result. I used one Lipschitz function per coefficient range to retain both the nonconvex support and first absolute moment. Initial test functions were linear within each 0.05 bin. Wide ranges were weak, e.g. k from 2.8 to 4.6 gave about 0.17760. Tightening to 3.4–3.6 still gave only 0.28863. Separate 0.01-wide coefficient ranges around k = 3.47 approached 0.29364. Refined the test-function grid to 0.01 with 501 knots, retaining the original histogram bins. An optional narrow trial at 3.47–3.48 tripped the exploratory optimizer's success assertion after all nine covering blocks had solved. Its output was discarded. The final program uses integer tick endpoints and the full nine-block cover. No solver status is used to establish any inequality.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/offset_levels/find_fraction_dual.py > verification/offset_levels/fraction_dual.json
python3 -I -B verification/offset_levels/check_fraction_dual.py > verification/offset_levels/fraction_check.txt 2>&1
python3 -I -B verification/offset_levels/sweep_fraction.py > verification/offset_levels/fraction_sweep.txt 2>&1
~~~

NumPy 2.0.1, SciPy 1.14.1 and HiGHS were used for the exploratory search. The first standard-library verification used the complete frozen table and an exact rational grid with a Lipschitz allowance. The smallest certified floor was 0.296623468416. The second used the earlier H-fraction file and exact segment breakpoints, obtaining 0.296842061817 at the weakest block. The common statement 0.2966 exceeds the conservative S19 reading 0.29292284. [Certificate and proof](fraction.md) · [Grid check](fraction_check.txt) · [Breakpoint check](fraction_sweep.txt)
