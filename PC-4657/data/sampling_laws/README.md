# Singleton basins under two sampling laws

The main computation reuses the 777 stored basin rows and the existing analytic
acute-shape formulas. It does not generate new obstacle samples. Run from the
PC-4657 directory with Python 3, NumPy, SciPy and mpmath:

    PYTHON=python3
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/compare_sampling_laws.py --out results/sampling_laws.json
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/verify_sampling_laws.py --nodes 256 --out results/sampling_laws_independent.json
    "$PYTHON" data/sampling_laws/verify_baseline.py

main_stdout.txt and independent_stdout.txt preserve the full output and actual
UTC generation times; independent_baseline_stdout.txt records a separate
Decimal replay of all 777 stored rows. The first program uses direct integration in acute
triangle angles and an analytic inner integration for the positive-part shape
functional; it checks the closed TV constant with 60-digit outward-rounded
intervals. The verifier independently uses tensor Gauss-Legendre quadrature in
different angular coordinates and numerical Gamma-integral checks. The
positive-part quadrature has a kink, so its numerical value is a cross-check;
the reported rigorous lower bound uses the closed expression.

Each data row's singleton condition uses equality of basin and root areas,
including all periodic clipped pieces. Each sample's uniform-start fraction
is the sum of those basin areas divided by L^2, while its state fraction is
the number of such basins divided by its state count. The stored obstacles
are 64 iid uniform points per periodic sample; correlations and fixed-count
effects limit any comparison with the infinite Poisson Palm law.
