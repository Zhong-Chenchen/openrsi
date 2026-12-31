# Exact zero-distortion no-go result

This is a rigorous partial result for the revised PC-1335 statement. It uses the standard geometric interpretation of a two-dimensional trivalent network as a connected, non-crossing planar 2-cell embedding with straight bonds. The conclusion should not be extended to non-planar graphs or embeddings with crossings.

## Theorem

If the bond-length coefficient of variation satisfies `a = 0` and the RMS bond-angle deviation satisfies `b = 0`, no network in the PC-1335 admissible class is disordered. Consequently the feasible set for `chi_2` is empty for every value of the small-cell fraction limit `c`, so `chi_2 = pi^2/32` is unreachable at `(a,b)=(0,0)`.

## Proof

`a = 0` means that every bond has one common length `ell`. `b = 0` means that the three incident bonds at every vertex meet pairwise at `120` degrees. Every face boundary therefore uses a `120` degree interior angle at each of its vertices. If a face has `n` sides, the polygon angle sum gives

```text
(n - 2) pi = n (2 pi / 3),
```

and hence `n = 6`. Each face is a simple equiangular polygon with six equal sides. Its six exterior turns are all `pi/3`, so it is a regular hexagon. A shared edge fixes the position and orientation of the neighboring regular hexagon. Propagating across shared edges in a connected edge-to-edge tiling gives the standard regular-hexagon honeycomb and its triangular Bravais lattice.

The resulting medium has a nonzero discrete translation group, so its vertex and decorated two-phase fields have Bragg peaks. Its six-fold bond orientation is coherent over arbitrary distances, so the bond-orientational correlation does not tend to zero. Both facts contradict the PC-1335 definition of disordered, which requires no Bragg peaks in each realization and `g_6(r) -> 0`. Thus no admissible disordered network exists when `a = b = 0`, independently of `c`.

## Numerical cross-check

`zero_tolerance_check.py` reproduces the face count and the ordered reference values. At `rho = 1`, the regular honeycomb edge length is

```text
ell = sqrt(4/(3 sqrt(3))) = 0.8773826753016617.
```

The shortest reciprocal-vector magnitude is `4 pi/(3 ell) = 4.774188415956813`, corresponding to `chi_2 = pi/(4 sqrt(3)) = 0.4534498410585543`. This ordered Bragg-spacing value is a reference calculation only. It does not constitute a disordered construction.
