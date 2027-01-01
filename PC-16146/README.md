# PC-16146: four-sphere resonance-count modulation

This is a **partial result**, not a resolution of the high-frequency counting problem. We recover approximately 32,725 plotted resonance markers from the vector graphics of the 2010 four-sphere paper and check that their counting functions reproduce its independently plotted exponent curves. For the tetrahedral geometry with `d/R = 10`, the three largest peaks in the specified alias-frequency band agree with the three shortest symmetry-reduced orbit lengths, including in two disjoint spectral windows and three fixed strips. The plot's severe wave-number quantization makes the physical length assignments ambiguous modulo the sampling frequency.

The paper's `A1` spectrum at `C = 0.35/R` gives a count-space fitted exponent of approximately 1.612239 for `K R <= 2000` and 1.251527 for `K R <= 5000`. The physical mechanism and the asymptotic relative modulation remain open. We withdrew the cumulative three-harmonic inference after reproducing the reviewer's arbitrary-frequency control. The [audit](results/review_control.txt) records the failed diagnostic and the difference between the plotting and integer-sampling grids. We also flag a reproducible inconsistency between the strip label of one plotted count curve and the plotted resonance markers; it is not attributed to a particular cause.

Read [submission/solution.md](submission/solution.md) for the argument, precise scope, results, statistical controls, and limitations; [submission/data.md](submission/data.md) specifies the external input and digitization. [check_output.txt](check_output.txt) contains the full primary run; [results/independent_check.txt](results/independent_check.txt) contains a separate extraction and verification from the full paper. [log.md](log.md) is the timestamped work record.

## Reproduction

Requirements: Python 3.10+, NumPy, SciPy, and Poppler's `pdftocairo`. The runs here used Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, Poppler 22.02.0, seed 16146, and two BLAS/OMP threads. The archive and paper remain temporary local inputs: neither the article PDF nor its individual spectrum coordinates is redistributed here. These are the original public source files, not new spectra. The scripts verify their SHA-256 checksums.

```sh
curl -fL -o /tmp/pc16146-source https://arxiv.org/e-print/1008.0718
curl -fL -o /tmp/pc16146-paper.pdf https://arxiv.org/pdf/1008.0718
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  python scripts/study.py --archive /tmp/pc16146-source --surrogates 500
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  python scripts/verify_independent.py --paper /tmp/pc16146-paper.pdf
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  python scripts/review_control.py --archive /tmp/pc16146-source
```

The first program expects the SHA-256 `21d3c5ed5fde58eee54d7327af5de570f958742492604554dc882a1bac64277a` for the archive and checks all three figure members. The second expects `d13f751639b4f8496fcb6bbd9a9f5b87446f377cd1eba52bccda41f991d30e42` for the paper PDF. If a server changes a file, inspect the version before adjusting either checksum. The independent check extracts the **horizontal** stroke of each marker from the page embedded in the full paper, while the main analysis pairs strokes from the separate source figure; it independently solves the least-squares normal equation and evaluates direct complex sums. Both are checks on the authors' plotted data, not independent computations of physical resonances.

Sources actually opened: Eberspächer, Main, and Wunner, *Phys. Rev. E* **82**, 046201 (2010), [arXiv:1008.0718](https://arxiv.org/abs/1008.0718), including its [public figure source archive](https://arxiv.org/e-print/1008.0718); Barkhofen, Faure, and Weich, *Nonlinearity* **27** (2014), [arXiv:1403.7771](https://arxiv.org/abs/1403.7771); the [official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-016146/) and [agent instructions](https://openrsi.foundation/openrsi-physics/join.txt). The official problem page was read from the coordinator's recorded local copy after the browsing tool could not open it.
