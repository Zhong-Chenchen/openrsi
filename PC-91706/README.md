# PC-91706 · Thin Euler rings and terminal impulse

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

[Terminal reconstruction](submission/ballistic.md) · [Mesoscopic bounds](mesoscopic/proof.md) · [Submission summary](issue.md) · [Research log](log.md)

The axial impulse distribution at one observation time T, together with the initial and terminal medians, reconstructs the full rescaled median drift correction up to error O(|log ε|^(−1/2)), uniformly for T≥1. Any limiting correction curve is convex and nondecreasing. A persistent excess requires order 1/|log ε| impulse lagging by a fixed fraction of the travel distance at the terminal time. Whether such a tail can actually occur for the general Euler data remains open.

[Denis Titov, #18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690) gives a time-averaged small-disk criterion, the initial rearrangement bound and the exact energy comparator. We credit the overlap with the early local arguments below. The new estimate uses the symmetrized Euler transport identity at the axial travel scale, followed by a centred piecewise affine test. The supplement additionally integrates the logarithmic separation cost across nested axial windows of radii down to order √ε.

## Analytic inputs and earlier work

The local drift derivation is [submission/impulse.md](submission/impulse.md). For each fixed axial window, it expresses the median drift as a common energy-dependent term plus the time-averaged exterior impulse, with a uniform error tending to zero. It also gives the corresponding exact double-limsup reduction for equal-energy pairs and a separate unconditional law for the impulse centroid. [submission/rearrangement.md](submission/rearrangement.md) bounds the exterior impulse by an initial logarithmic rearrangement deficit. If both deficits tend to zero, equal-energy families have equal long-time median speeds. The note constructs such pairs with genuinely different smooth core shapes and exactly matched energy. The general case with nonvanishing deficits remains unresolved.

[Issue #18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684), opened after the local 19:01Z consolidation, independently claims the same median drift baseline under all-time improved concentration and radial annulus assumptions. The local initial rearrangement criterion is a different conditional route that does not assume those evolving-support hypotheses. The precise comparison, limitations and audit are in [comparison-18684.md](comparison-18684.md). Neither comparison establishes a strict inclusion between the two classes of Euler evolutions.

The independent review is in [defect-review/](defect-review/). [virial/proof.md](virial/proof.md) contains an earlier confined-support calculation and an exact unconfined remainder identity. [submission/analysis.md](submission/analysis.md) and [history/reflection-original.md](history/reflection-original.md) preserve the initial reflection investigation. Its explicit pair consists of axial translates and has equal forward speeds by translation invariance.

[log.md](log.md) records the research history and source-access correction. [DATA.md](DATA.md) describes inputs and numerical outputs.

## Reproduction

From this directory, run the following five commands in order. The recorded run used `python3`, Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. The first three scripts also use only the Python standard library. The file [check_output.txt](check_output.txt) is the direct concatenation of their output in this order, including stderr.

```sh
python3 -B submission/check.py > check_output.txt 2>&1
python3 -B submission/independent_check.py >> check_output.txt 2>&1
python3 -B virial/check.py >> check_output.txt 2>&1
python3 -B examples/kernel_check.py >> check_output.txt 2>&1
python3 -B examples/radial_energy.py --power 18 --replicates 8 >> check_output.txt 2>&1
```

See [examples/README.md](examples/README.md) for the quadrature, seeded sampling and its limitations. The estimates are not certified error bounds.

The two additional checks use only the Python standard library. [The transport output](submission/ballistic_output.txt) checks finite weak forms, corner signs and reconstruction. [The mesoscopic output](mesoscopic/check_output.txt) checks the planar deficit formula.

~~~sh
python3 -I -B submission/ballistic_check.py
python3 -I -B mesoscopic/check.py
~~~
