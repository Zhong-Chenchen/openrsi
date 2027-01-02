# PC-13444: conditional orientation and two measures of quadrupole–octopole alignment

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

This is a partial computational investigation of the CMB alignment problem. It reproduces the published multipole-vector statistic on all eight public maps and three sky cuts, computes the angular-momentum dispersion axes in the problem statement, and calibrates a specified choice between these two statistics using the same simulated skies. It does not identify the origin of the alignment. The maps are alternative treatments of one observed sky, not independent observations.

The 94 GHz full-sky map has an axis separation of 10.4178 degrees. Its exact ideal isotropic-Gaussian axis tail is 1.6485%. Its previously published oriented-area statistic has an empirical upper tail of 71/100,000 = 0.071%. If the smaller of these two tails is selected, calibration using 100,000 jointly simulated skies gives 160/100,000 = 0.160%, with a conditional 95% binomial interval of 0.1362% to 0.1868%. The interval treats the separate 100,000-sky reference distribution used for the SQO tail as fixed. Its finite uncertainty and any wider search over maps, masks, statistics and studies are not included. The map and the two-statistic search were examined after the observation, so this is an explicitly scoped sensitivity calculation, not a global discovery probability.

Holding the observed shape of each multipole fixed and randomizing their relative orientation, the exact union tail for choosing between the axis and shape-conditional SQO tails is 1.802165% for 94 GHz. This conditional experiment differs from the unconditional Gaussian simulations above. A second calibration ranks both statistics among the observed sky and 100,000 simulated skies and returns 171/100,001 = 0.17100%.

The result is a new calculation in this analysis relative to the sources read, not a claim of literature-wide novelty. The SQO baseline itself reproduces Herold et al. See [submission/method.md](submission/method.md) for the assumptions, derivation, numerical results and limitations. [check_output.txt](check_output.txt) contains the complete final analysis, conditional calculation and independent verification output.

## Reproduction

Use Python 3.10 or newer with NumPy, SciPy, healpy and astropy. The recorded run used Python 3.10, NumPy 2.2.6, SciPy 1.14.1, healpy 1.20.1 and astropy 6.1.7. From this directory run:

```sh
python submission/fetch.py --data data
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python submission/analysis.py --data data --sims 100000 --seed 13444
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python submission/shape.py --data data
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python submission/verify.py
```

The downloader verifies SHA-256 and length for all 15 files, pinned to the authors' repository commits. Inputs are public upstream data and are not included in this repository. For a previously downloaded copy, `--cache /path/to/cmb` copies and checks the same files without a network connection. The source files marked `.npy` containing simulated SQO values are text, while `SQO_real.npy` is a binary NumPy array.
