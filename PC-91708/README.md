# PC-91708 · Three strict bounds on directed percolation

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

For the probability ε of adding the second outgoing arrow, the two proofs give

- **Corner** threshold greater than 5/8.
- **Stick** threshold strictly between 1/2 and 47/50.

The two intervals overlap. The proposed strict ordering remains open. These are analytic bounds with finite computational lemmas. The problem calls for expert review.

[Canonical geodesics](submission/geodesics.md) give both lower bounds. The corner calculation charges on-path alternative turns to forward chords and accounts for different turns sharing an off-path site. The [recursive contour proof](submission/recursive.md) gives the upper bound. It builds on Feng-Yuan Kuang's [#18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613). We reproduce its 0.95 test and improve it to a strict bound below 0.94 by keeping the first seven compressed blocks in the actual lattice. At the new parameters, the unrestricted and three-block tests fail to certify the inequality.

## Reproduce

Use a 64-bit machine, Python 3.10 or newer, NumPy and a C++17 compiler with unsigned 128-bit integers. Retain assertions. Our scientific environment used NumPy 2.0.1. The exploratory eigenvalue calculations also use SciPy. The following six program outputs, in order, form [check_output.txt](check_output.txt). All data are generated from the local model. No source downloads are needed for these checks.

```sh
mkdir -p scratch
python3 -I -B submission/baseline.py
g++ -O3 -Wall -Wextra -std=c++17 submission/paths.cpp -o scratch/paths
scratch/paths corner 18 1000 68 625
scratch/paths stick 18 1000 85 500
python3 -I -B submission/contour.py 12 15/4 .025 --iterations 60
OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 8 12 9/4 .05 .04 --depth 0 --iterations 240
OPENBLAS_NUM_THREADS=1 python3 -B submission/excursions.py 32 24 11/5 .060 .044 --depth 7
```

The path code uses a normalized window, a grid denominator, an iteration limit and one or more numerators. The recursive code takes spatial side, winding modulus, tilt, δ = 1 − ε and one or more proposed excursion bounds. Intermediate inconclusive lines at depths zero and three belong to the final successful seven-block calculation. The older 39/40 contour bound is retained as a cross-check on a different method.

## Independent checks

```sh
python3 -B review/check_paths.py
python3 -B contour-review/check_matrix.py
python3 -B contour-review/check_polygons.py
OPENBLAS_NUM_THREADS=1 python3 -B recursion-review/independent_check.py
```

- The [geodesic review](review/review.md) includes separate finite-path bookkeeping through length 12 and exact local probabilities through length 9. The large width-18 matrices are rerun with the submitted implementation.
- The [older contour review](contour-review/review.md) reconstructs all 81,233 rows and checks polygons through length 18.
- The [recursive review](recursion-review/review.md) uses the submitted candidate vectors, checks the inequalities independently in unbounded integers and reconstructs 669 stopping prefixes and 129,309 frontier prefixes using integer coordinate pairs.

The [research log](log.md) indexes sources, full outputs and inconclusive trials.
