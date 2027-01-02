# PC-91711 numerical counterexample scan

All times below are real UTC timestamps taken from date -u --iso-8601=ns or the scan's UTC clock. The work stayed inside PC-91711; no network access was used.

## Reproducibility metadata

- Main scan started at 2027-01-01T17:34:11.071061940+00:00 after the metadata command. The Python scan clock reports started_utc=2027-01-01T17:34:14 and finished_utc=2027-01-01T17:35:02.
- Command: ~/.conda/envs/swift/bin/python numeric_scan.py --seed 91711 --haar 5000 --schmidt 3000 --out numeric_scan_output.json > numeric_scan_stdout.txt.
- Interpreter: Python 3.10.15 (main, Oct 3 2024, 07:27:34) [GCC 11.2.0].
- NumPy 2.0.1.
- Platform: recorded in numeric_scan_output.json.
- NumPy generator: numpy.random.default_rng(91711). No other random source was used.
- Scan dimensions: (m,n)=(2,2),(2,3),(3,2),(3,3). Thus the requested 2x3 and 3x3 cuts are included.
- Exponents: alpha_W=1.3608021083178212 computed from the stated binary-entropy formula, and alpha=2.0.
- A row was called a numerical counterexample only if lhs-rhs > 2e-10, leaving a margin above observed eigensolver and entropy roundoff.

## Computation

For each pure state, E was computed as -Tr rho_A log2 rho_A. Every rho_{A_iB_j} was obtained by reshaping the state tensor and tracing all other qubits. For each two-qubit reduction I used Wootters' spin-flip matrix rho (Y tensor Y) rho* (Y tensor Y), sorted the four square-root eigenvalues, set C=max(0,lambda_1-lambda_2-lambda_3-lambda_4), and evaluated E_F=h2((1+sqrt(1-C^2))/2). The script clips only negative roundoff in eigenvalues and concurrence.

The scan included the following families.

- haar: 5,000 Haar random pure states per dimension, 20,000 states total.
- schmidt2: 3,000 random Schmidt-rank-2 states per dimension, 12,000 states total. Local Schmidt vectors were Haar-orthonormal and the Schmidt weight was uniform on [0.001,0.999].
- schmidt2_extreme: 300 beta-perturbed Schmidt-rank-2 states per dimension, 1,200 states total, with weight Beta(0.35,0.35).
- dicke: every excitation number k=0,...,m+n for each dimension. This includes W (k=1 and its bit-complement) and product endpoints.
- ghz: (|0...0>+|1...1>)/sqrt(2).
- graph_path, graph_cycle, and graph_complete_bipartite: deterministic graph states from controlled-Z phases on |+>^{m+n}.
- paired: products of one or more crossing Bell pairs, including the integer-entropy saturation cases.
- paired_product: products of partially entangled crossing pairs with independent Beta(0.35,0.35) pair probabilities, 750 states per dimension.

Total records: 36,249. Numerical failures: 0. Counterexamples above the 2e-10 threshold: 0 for both exponents.

## Results

The exact Bell-pair products give the expected equality at integer E. For example, the two crossing-pair state has E=2, pair EOF list (1,0,0,1) up to ordering, and lhs-rhs=-2.22e-16 at alpha_W and -4.44e-16 at alpha=2. This is floating-point equality, not a violation.

The closest nontrivial random-family margins were negative. For alpha_W, the largest margins among the Haar scans were -0.456639 (2x2), -1.030514 (2x3), -1.114398 (3x2), and -1.817625 (3x3). The corresponding alpha=2 margins were -0.315986, -1.012056, -1.041318, and -1.743839.

For W/Dicke states, the requested 2x3 W state has E=0.9709505944546687, six equal pair EOFs e_ij=0.2502249116110703, and margins -0.0499300492 at alpha_W and -0.5670700185 at alpha=2. The 3x3 W state has E=1, nine equal e_ij=0.18729859856877246, and margins -0.0789017415 and -0.6842731148.

The random Schmidt-rank-2 maxima were -0.00246661 (2x3, alpha_W) and -0.000146931 (2x3, alpha=2) among the requested dimensions. Extreme-weight Schmidt-rank-2 samples approach product states and therefore approach zero margin from below. Graph and GHZ families had margins at most -1 for alpha_W in the scanned dimensions. Partially entangled paired products approached equality only when one or more pair probabilities approached 0, 1, or an integer-entropy combination. Their largest negative margins in the main scan were at floating-point scale, -9.91e-11 for alpha_W and -2.24e-11 for alpha=2 in 2x3.

## Fixed paired-product grid

Command at 2027-01-01T17:41:51.025164070+00:00 used date -u --iso-8601=ns > numeric_grid_stdout.txt followed by ~/.conda/envs/swift/bin/python numeric_grid.py >> numeric_grid_stdout.txt, using the same interpreter and no random numbers. For each dimension I enumerated pair probabilities on the 15-point grid {0.01,0.08,...,0.99}. Counts were 225 states for 2x2, 2x3, and 3x2, and 3,375 for 3x3. The largest raw margins were small positive roundoff values, 6.66e-16 (alpha_W) and 8.88e-16 (alpha=2) in the 2-pair grids, and 8.88e-16 / 4.44e-16 in the 3-pair grid. They are many orders below the 2e-10 counterexample threshold and disappear under exact pair-product arithmetic. The grid source is numeric_grid.py and full output is in numeric_grid_stdout.txt.

## Formula self-checks and limitations

At 2027-01-01T17:36:04+00:00 I checked the implementation on a Bell state and a computational-basis product state. Wootters returned (E_F,C)=(0.9999999999999991,0.9999999999999994) for Bell and (0.0,0.0) for the product state. The scan is numerical evidence only. It does not prove the conjectured inequality for arbitrary states, and Haar/Schmidt random sampling is not an optimizer or an exhaustive search. Near-zero margins are dominated by floating-point effects. Raw records and summary are in numeric_scan_output.json, with stdout in numeric_scan_stdout.txt; source is numeric_scan.py.
