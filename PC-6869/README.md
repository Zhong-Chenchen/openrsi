# PC-6869: audit of the published roton benchmark

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

This is a partial research result and a reproducible benchmark audit. It does not construct a closure or solve PC-6869. The problem asks for the position and depth of a local minimum of the unnormalized quantity `U(q) = S(q) - F(q,beta/2)`. The paper used as the principal source instead plots the normalized decay `D(q) = U(q)/S(q)` in its Fig. 16 and calls its dip a roton feature. The problem statement supplies no numerical tolerance or algorithm for locating a minimum.

At `r_s=50`, `Theta=1`, `N=34`, the deposited data show a clear discrete local minimum of D at `q/q_F=2.61488`. The three consecutive D values are 0.474821, 0.458245, and 0.494101, and the corresponding U values are 0.776702, 0.790789, and 0.822955. The endpoint envelopes for each three-point comparison are disjoint. At `r_s=30`, `Theta=1`, `N=34`, the discrete D minimum at 2.50664 has U values 0.702898, 0.736283, 0.766742 on the neighboring shells. In these examples the deposited roton minimum of D is not a discrete local minimum of U. This observation does not exclude a U minimum elsewhere or decide how an evaluator should interpret the wording.

The calculation uses published finite-N PIMC figure tables and published approximation curves. It does not rerun PIMC, solve a dielectric scheme, establish a thermodynamic limit, or reconstruct real-frequency spectra. The notation and interpretation, coverage, exact assumptions, conservative endpoint arithmetic, interpolation sensitivity, independent implementation and baseline results are in [submission/analysis.md](submission/analysis.md). All numeric output is in [check_output.txt](check_output.txt).

To reproduce from this directory, using Python with NumPy and SciPy installed:

```sh
python -B submission/check.py > check_output.txt
python -B submission/independent.py >> check_output.txt
python -B submission/coverage.py >> check_output.txt
```

The calculations here used `python3`. Six title-matched temperature series, all three `N` series at `r_s=50, Theta=1`, and the other directly paired slices available in the copied tables are examined. The 11 deposited tables are included under their original CC BY 4.0 license, with source URLs and SHA-256 in [submission/manifest.json](submission/manifest.json). The scripts verify each included table against that manifest. Dataset and article citations are given in the analysis.

To replay the committed tree from a clean `git archive` and compare its output byte for byte with the committed record, run `python -B replay.py` with the same scientific Python environment.
