# Independent finite periodic displacement diagnostic

This experiment is a controlled surrogate for the missing source coordinates. It is intentionally labeled finite and periodic. Every realization is a periodically repeated supercell, so it cannot satisfy the PC-1335 no-Bragg condition in the infinite-volume sense. The output is evidence about the geometry/spectrum tradeoff of a fixed honeycomb topology, not a construction for the problem.

## Method

finite_disorder_baseline.py starts from the rho=1 regular honeycomb with an 8 x 8 primitive-cell supercell and 128 vertices. Each vertex receives an independent Cartesian Gaussian displacement with standard deviation sigma, using NumPy default_rng(seed=1234). The trivalent graph and the periodic supercell are kept fixed. For each sample the script computes

- bond-length CV over all 192 bonds,
- RMS deviation of the three pairwise bond angles at every vertex from 120 degrees,
- polygon areas from a directed-face traversal, and the fraction below half the measured mean area,
- a finite face-center six-fold order diagnostic and a far-distance pair correlation,
- a rasterized phase indicator equal to the union of disks of radius 0.24 and wall tubes of width 0.08,
- the FFT power of that union mask at reciprocal supercell modes with chi_2 <= 0.24 and chi_2 <= pi^2/32.

The pixel grid is 96 x 96. The spectral number is a normalized FFT power, |FFT(mask-mean)|^2, so it is a diagnostic scale rather than the continuum spectral-density normalization used in the source.

## Reproduction

~~~sh
~/.conda/envs/swift/bin/python finite_disorder_baseline.py | tee finite_disorder_output.json
~/.conda/envs/swift/bin/python - <<'PY' | tee finite_size_output.json
import json
import finite_disorder_baseline as f
rows = [f.run_one(0.06, n=n, seed=1234) for n in (4, 8, 12)]
print(json.dumps(rows, indent=2, sort_keys=True, default=float))
PY
~~~

## Results for the 8 x 8 supercell

| sigma | bond CV | angle RMS (deg) | low-k max power (chi<=0.24) | target max power (chi<=pi^2/32) | far g6 diagnostic |
|---:|---:|---:|---:|---:|---:|
| 0.00 | 4.36e-16 | 3.99e-14 | 0 | 0 | 1.0000 |
| 0.01 | 0.01722 | 1.5504 | 3.9751e-6 | 3.9751e-6 | 0.99965 |
| 0.03 | 0.05174 | 4.6255 | 2.3645e-5 | 2.3645e-5 | 0.99688 |
| 0.06 | 0.10338 | 9.1859 | 5.7174e-5 | 5.7174e-5 | 0.98758 |

The union mask volume fraction ranges from 0.20139 to 0.23090 across this sweep. All 64 faces remain six-sided and the measured mean face area stays 2 to floating-point precision. Thus the small-cell fraction remains zero in this fixed-topology experiment even while low-k power grows by more than an order of magnitude.

At a much larger displacement, sigma=0.4, on a 16 x 16 supercell, one deterministic run gave bond CV 0.4712, angle RMS 48.35 degrees, small-cell fraction 0.14, mean |psi_6|=0.613, and far-distance order correlation 0.276. The same run still had nonzero low-k FFT power. This is a deliberately over-distorted regime and remains periodic.

## Finite-size check at sigma=0.06

For n=4,8,12 the outputs were

~~~text
n=4:  vertices=32,  bond_cv=0.09957, angle_rms=10.3354, low_k_max=4.3197e-5, target_max=6.6074e-5
n=8:  vertices=128, bond_cv=0.10338, angle_rms=9.1859,  low_k_max=5.7174e-5, target_max=5.7174e-5
n=12: vertices=288, bond_cv=0.09918, angle_rms=8.7997,  low_k_max=2.8879e-5, target_max=3.5740e-5
~~~

The non-monotone maximum reflects discrete reciprocal-mode sampling and the fixed pixel resolution. It is not evidence for vanishing continuum spectral density. The geometry statistics are stable across these sizes, while the low-k maximum changes with the available mode set.

## Interpretation

Independent displacements of a fixed honeycomb topology quickly create measurable low-k diffuse power before they destroy the local hexagonal geometry. The displacement family also retains strong six-fold orientational order, so it does not reach the required g_6(r)->0 regime at the small distortions relevant to the source baseline. This supports the source's statement that a naive fixed-topology deformation is not a valid route to the PC-1335 target. It does not provide an upper bound for general topology-changing disordered networks, and it does not reproduce the source's optimized chi_2=0.24 ensemble.
