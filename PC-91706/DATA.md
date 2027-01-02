# Data and numerical outputs

No external dataset is required. All input profiles are defined by the scripts. The numerical outputs illustrate moment matching, kernel identities, and initial-energy matching. They do not evolve the Euler equations or certify the analytic drift and rearrangement estimates.

`check_output.txt` contains the direct concatenation of the five commands in README order. `examples/output.txt`, `examples/kernel-output.txt`, `examples/smoke-output.txt` and `virial/output.txt` preserve earlier runs. The radial-energy calculation uses a fixed Sobol seed, eight scramblings, and 2^18 points per replicate. Its reported standard errors and numerical roots are not rigorous enclosures. The original Monte Carlo energy estimate likewise has no certified error bound.

The coordinator's local source snapshots are outside this repository in `../research/submission-refresh/round17/`. They include proposal #17966, PCR-16062, Guo–Jeong–Zhao arXiv:2602.20131, Abe–Woo arXiv:2611.32919, and Burchard's rearrangement notes. The notes' Theorem 2.10 appears on lines 723–731 of `sources/burchard-rearrange.txt`. The first attempted curl encountered DNS failure, followed by an authorized successful retry and `pdftotext` conversion. Two previously misreported sources were withdrawn from consideration and are not cited here.

## Terminal and mesoscopic checks

The [additional transport test](submission/ballistic_check.py) constructs a three-atom circulation with rational coordinates, two axial rescalings, three shifts and four test degrees. The formal kernel entries are rational symmetric numbers for checking the symmetrization. The separate ramp check uses 81 nonnegative release profiles at times 0, 1/4, 1/2, 3/4, three values of L and three endpoint perturbations at each L, with 17 evaluation fractions per curve. The [full transport output](submission/ballistic_output.txt) includes three deliberately decreasing rates as negative controls. These tests use exact fractions. The [mesoscopic example](mesoscopic/check.py) evaluates the stated static two-disk formula for a=0.10, 0.30, 0.49, γ=0.7 and L=50, 200, 1000, 10000. [Full output](mesoscopic/check_output.txt).

The later comparison examined [#18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690) at commit d451668d6e8f9c9777a8180402f6bee63217d428. Its proof was read from the public source, with SHA-256 990a97b57c1b0cce9137f63b789e31aa383522376e1f211882fa18e5854a13b0. The local comparison folder is ../research/submission-refresh/round1703/refresh-20270101T195905Z/pinned/.
