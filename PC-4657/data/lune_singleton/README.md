# Lune-law computation and source audit

The calculation ran from the PC-4657 directory, using Python 3.10.15,
NumPy 2.0.1, SciPy 1.14.1 and mpmath 1.3.0. Set PYTHON to a Python interpreter
with these packages; the shell commands are relative to the PC-4657 project
root:

    PYTHON=python3
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/lune_singleton.py --out results/lune_singleton.json
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/verify_lune_geometry.py --trials 1500 --seed 46570202 --out results/lune_geometry_independent.json
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/compare_lune_baseline.py --out results/lune_baseline_compare.json

theory_stdout.txt, geometry_stdout.txt and baseline_comparison_stdout.txt
are full command outputs; each records its actual generation time. The
original geometry output before adding independent cross-section area
quadratures is geometry_v1_stdout.txt. The area quadratures compare five
angles to the closed formula, and the Delaunay computation enumerates every
finite-patch triangle circumcenter, including nonadjacent predecessors.

The already-opened Folena et al. source and Physics Commons issue records are
described in notes_literature.md. The following public sources were opened in
this audit. Their PDFs and extracted texts are omitted from this package:

- David Aldous, Spatial Networks (2013), https://www.stat.berkeley.edu/~aldous/206-SNET/p1-73.pdf, SHA-256 b2fd4b4a9b5abcd4d32087ee24a4cece39d76753d7d7c71f47c63cd5c4fb8fc0.
- Draganov, Edelsbrunner, Rosenmeier and Saghafian, Expected length of the Euclidean minimum spanning tree and 1-norms of chromatic persistence diagrams in the plane, https://pub.ista.ac.at/~edels/Papers/2026-06-EMSTlength.pdf, SHA-256 953e694d125467db0ba4df539574ad53f5f4cfeef86fa3450d26271472a7c939.

The first sandboxed read attempt could not resolve the public host. The same
read-only fetch was retried with approved network access and succeeded. The
prior sources establish the Gabriel/critical-edge criterion. Kuang's #19342
establishes the planar singleton-basin connection and conditional probability.
The variance statement is scoped in submission/solution.md.
