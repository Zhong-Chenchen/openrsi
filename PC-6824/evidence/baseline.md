# OQMD published baseline audit

We recovered the source population, sampling rule, plot abscissas, two error series and three displayed residual distributions. These are measurements of the published plots and a reproduction of the split procedure. Training runs are tracked separately. See [protocol and sources](protocol.md) and [population](../results/population.json).

## Data check

The Xiao–Tadano CSV matched the size and SHA-256 in the LFS metadata. We read atomic numbers and counted hydrogen before processing any energy. Only H-free rows contribute numeric formation energies to the working cache. Every H row in that cache has a NaN label. All 1,018,450 identifiers are unique. Hydrogen membership agrees with the independent ratio column throughout. Site counts use the lengths of the numbers and coordinate arrays, which agree for every row. The natoms column disagrees for 1,216 rows and is missing once. No H-free rows were dropped by the source finite-energy and < 5 eV/atom checks. Historical preprocessing in the archive precedes this isolation.

The 1,004,587 H-free crystals give 803,669 train-pool and 200,918 ID rows at random state 0. There are 13,863 H crystals (within the displayed 1.4 × 10⁴ rounding in Li et al. Fig. S1). The 1.01845M total is consistent with the printed 1M. For each fraction, take floor(fraction × pool size). Independent NumPy permutation indexing matched scikit-learn train_test_split for all applicable seed/fraction pairs and the outer split. At fraction 1, the published script uses the entire pool directly. All 59 ordered training lists in this reconstruction have SHA-256 fingerprints. The 11 size discrepancies versus S19 are all zero. The actual historical ordering and membership hashes are unavailable. [Reconstruction of all lists](../results/splits.json) · [Li et al., Fig. S1](https://arxiv.org/pdf/2406.06489)

## Learning curve

The table reads off the H markers and the one dashed ID curve in S19. Brackets give the two drawn error-bar endpoints where present. The preprint does not define the bars' statistical interpretation. The dashed series uses the same 11 abscissas as H. The article calls the dashed curve representative of ID performance. It does not explicitly identify its element holdout. The 8:2 random-split OQMD result of 0.020 eV/atom in Table I is a distinct experiment. [S19 vectors](https://arxiv.org/src/2406.06489) · [Extracted coordinates and values](../results/paper.json)

| Fraction | Source n | H MAE [bar], eV/atom | Dashed ID MAE [bar], eV/atom | Sampling seeds in code |
|---:|---:|---:|---:|---:|
| 0.0001 | 80 | 0.475724 [0.394341, 0.557107] | 0.462339 [0.446323, 0.478356] | 10 |
| 0.0003 | 241 | 0.415118 [0.366816, 0.463420] | 0.348892 [0.335976, 0.361807] | 10 |
| 0.001 | 803 | 0.376201 [0.348815, 0.403586] | 0.233574 [0.225817, 0.241332] | 10 |
| 0.003 | 2,411 | 0.320199 [0.300176, 0.340221] | 0.152367 [0.150948, 0.153785] | 8 |
| 0.01 | 8,036 | 0.292922 [0.282182, 0.303662] | 0.092448 [0.091272, 0.093623] | 8 |
| 0.03 | 24,110 | 0.308503 [0.291579, 0.325427] | 0.057661 [0.057295, 0.058027] | 4 |
| 0.1 | 80,366 | 0.416329 [0.384823, 0.447835] | 0.037590 [0.037462, 0.037717] | 4 |
| 0.33 | 265,210 | 0.826316 [0.711597, 0.941035] | 0.026311 [0.026260, 0.026362] | 2 |
| 0.5 | 401,834 | 1.071391 | 0.023990 | 1 |
| 0.8 | 642,935 | 1.176733 | 0.021178 | 1 |
| 1 | 803,669 | 1.643566 | 0.020060 | 1 |

The last point divided by the 1% point is **5.61094** for H MAE, about 0.61 above the paper's rounded 5, and **0.21699** for ID. The first four steps descend before six ascending H steps. Using a conservative ±0.000001 eV/atom coordinate tolerance at each endpoint gives a ratio in [5.61091, 5.61097]. This describes plot readout, without quantifying retraining variability. At 25 epochs and batch size 16 with incomplete batches dropped, the 1% and full runs would perform 12,550 and 1,255,725 updates. Sample count and update count are confounded in this comparison.

### Exact extraction procedure

The SHA-256 pinned arXiv source contains two vector PDFs in Suppl_Fig. Their shared filename prefix is ood_alignn25_oqmd21_e_form_. Read object 9 (FlateDecode) of the files ending in greater_than_nelements_scaling.pdf and elements_H_err.pdf. S19's log-axis ticks in PDF points give

\[
 n=10^{6+(x-243)/45.6820012838},\qquad A=10^{-2+(y-38.871875)/86.3648563358}.
\]

The decimal points come from labeled tick and text transforms. The H square-marker transform stack and the stroke vertices agree within 10⁻⁶ pt, and recovered n differs from its nearest integer by less than 0.001 using the marker transforms. At the largest y the derivative is below 0.045 eV/atom per point. The chosen ±10⁻⁶ tolerance exceeds rounding from six-decimal vector vertices. For every bar we check that the two ends average to the plotted central error in linear units to 10⁻⁷. [Executable extractor](../scripts/extract_figures.py)

### Residual information

S20 spans [−1,4] eV/atom with bins 0.05 wide. Heights in the three colored step paths are normalized **within the displayed range** under the ordinary density-histogram interpretation. The conversion to bin mass is \(0.05(y-41.871875)/(5\cdot26.4917649689)\). The smallest positive integer multipliers that make every stored mass an integer to within 0.00005 counts, searched through 120,000, are respectively 109,091, 27,585, and 13,435. Under concatenation of 8, 2 and 1 full H test runs with 13,863 cases each, those are the only compatible denominators up to each total. This implies 1,813, 141 and 428 out-of-window residuals. The run pooling and common membership assumptions need to be stated whenever using these implied counts. They do not follow from the tick labels alone.

The script retains the first and last bin at each simplified horizontal run and records unresolved interior bins as null. The totals left unallocated are 26, 979 and 0 counts. It also supplies a stricter mask using only flat single-bin segments. No missing bins are imputed. The directly represented negative bins contain 43,523, 2,367 and 668 observations, respectively, conditional on the endpoint interpretation. Their mass declines sharply. Mean signed errors need treatment of both missing tails and finite bin widths. In particular, using 1.57304 eV/atom, the full-size histogram's conditional midpoint MAE, as the published full H MAE would understate that MAE by 0.07052 eV/atom.
