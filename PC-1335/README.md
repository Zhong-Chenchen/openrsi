# PC-1335 · Angle constraints and the spectrum of a disk-wall union

Partial result for [Physics Commons PC-1335](https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/). Chen Zhong · Wuhan University.

## Stronger angle bound and seven finite periodic refinements

For a straight-edge trivalent tessellation with simple polygonal faces, let $p$ count nonhexagons with equal weight per face and let $b$ be the RMS error in radians using either cyclic sectors or the three smaller pairwise bond angles. Counting corners and using the parity of the neighbors of an odd face gives
$$
 b^2/\pi^2\ge (199/60690)p.
$$
At fixed $b$ this cuts the uncapped upper bound on $p$ by 3.18258% relative to the $315b^2/\pi^2$ consequence in #14842. The proof includes the stationary case under incidence transport as well as periodic counting. [Parity proof](parity_bound.md) · [Exact checks](parity_check.txt) · [Preliminary face-balance proof](face_balance_result.md) · [Earlier checks](face_balance_checks.txt)

We reran the external solver on its N=200 case and recomputed measurements on the saved periodic controls. For the N=2,000 unregularized target sample, six intersecting disk pairs leave a lens overcount outside the wall strips. The maximum target spectral density goes from $7.62\times10^{-16}$ using the signed sum to $2.93\times10^{-7}$ for the union. Four Newton updates of the coordinates reduce the actual maximum to $1.27\times10^{-29}$ by area integration and $1.17\times10^{-29}$ by boundary integration. The resulting $(a,b,c)$ is $(0.153276,12.36945^\circ,0)$. Six N=800 controls also pass both calculations after refinement. A single small disk overlap in seed 102 has no uncovered lens. The effect depends on the intersection geometry. The original disjoint ALM controls are a separate comparison.

These finite networks retain the original bond lists. They give numerical results on finite sets of reciprocal modes. The infinite-system disorder conditions and the best achievable $\chi_2$ at positive $b$ remain open. [Reproduction of #14842](replay14842/README.md) · [Calculation and all seven samples](replay14842/union_repair.md) · [Checks](check_output.txt)

Run the portable audit from this directory with Python 3.10+, NumPy, SciPy and SymPy. The one-line check needs no network access.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B verify.py
~~~

## Exclusion at zero angle error

[Proof and equality case](submission/solution.md) · [Independent geometry audit](b0_geometry_audit.md) · [Stationary correlation lemma](pair_obstruction.md)

A stronger exclusion than the exact zero-distortion corner is available at b=0. Under a stationary, locally finite, connected, straight-edge, non-crossing planar edge-to-edge tessellation with three edges at every vertex, finite second local count moment, rho=1, cell centers defined as vertex means or area centroids, and six shared-edge neighbor directions used for the local bond-orientational mark, the pair-normalized g6 correlation cannot tend to zero when

~~~text
a <= sqrt(192456/802009) = 0.489864656728951.
~~~

The proof treats variable edge lengths exactly. It uses b=0 to obtain convex hexagonal cells, parameterizes every hexagon by three positive lengths and an alternating closure parameter, bounds normal and tangential center offsets, applies a weighted Cauchy inequality, and then contradicts g6 decay with a stationary pair-count second-moment argument. The earlier candidate threshold sqrt(4050/16919)=0.489260513056698 is recovered by weight 6. Weight 11/2 gives the stronger value above.

Therefore the admissible disordered set is empty for every c throughout this b=0 strip, including the equality endpoint, and chi_2=pi^2/32 is unreachable there. A separate sufficient exclusion for Delaunay neighbors recomputed on the final centers is a < 1/sqrt(2310)=0.0208062594644120. An exact triangle-centroid dual before unrestricted second-stage refinement is periodic for every a under the audit's reflection-propagation assumptions.

The result is conditional on the center and neighbor convention because the card says cell centers without fixing how they are computed. If assigned progenitor centers are distinct, jointly stationary, retain the same six-neighbor incidence, and have RMS displacement delta from vertex means, the same proof replaces a^2 by a^2+8 delta^2/3, including equality after the Cauchy sign repair. The source gives no general delta bound after refinement. equality_endpoint_check.py verifies the rational six-side contradiction needed to include the endpoint. The result does not claim the threshold is optimal or give a full reachability theorem for b>0.

## Earlier positive-angle diagnostic

With cyclic sector angles in radians and b^2 equal to the stationary corner mean-square deviation from 120 degrees, planar trivalent face counting gives E_face|N-6| <= 18 b/pi and p_nonhex <= 378 b^2/pi^2. This is a weak geometric bound. It does not give a positive g6 lower bound because sparse defects can change the six-fold phase at large distances. The Poisson--Voronoi samples in bpositive_output.json are finite diagnostics only.

## Independent baseline

The source paper arXiv:2607.13199 was downloaded and opened locally. It reports chi_1=0.37, chi_2=0.24, rho=1, disk radius 0.24, wall width 0.08, 500 realizations of 2,000 vertices, contrast 13, and a 14.7% complete TE/TM gap-to-midgap ratio. The source archive contains the main TeX and figures but no optimized coordinates, raw spectral-density arrays, or optimization implementation, so the 2,000-vertex ensemble was not byte-level reproduced.

The deterministic ordered reference and formula checks are in baseline_repro.py, honeycomb_structure_factor.py, zero_tolerance_check.py, and geometry_audit_check.py. The independent threshold replay is in independent_threshold_check.py. The finite periodic random-displacement diagnostic is in finite_disorder_baseline.py. It rasterizes the union of disks and walls, computes geometric statistics, and reports normalized low-k FFT power. It remains periodic and is explicitly not claimed as a disordered solution.

## Reproduction

~~~sh
python3 baseline_repro.py | tee baseline_output.txt
python3 honeycomb_structure_factor.py | tee honeycomb_structure_output.txt
python3 zero_tolerance_check.py | tee zero_tolerance_output.txt
python3 -B geometry_audit_check.py | tee geometry_audit_output.txt
python3 -B independent_threshold_check.py | tee independent_threshold_output.txt
python3 -B equality_endpoint_check.py | tee equality_endpoint_output.txt
python3 -B stationarity_pair_check.py | tee stationarity_pair_output.txt
python3 -B bpositive_explore.py | tee bpositive_output.json
python3 finite_disorder_baseline.py | tee finite_disorder_output.json
~~~

The task package confirms expert review V6 and no machine checker. The original tool histories are held privately for review. The full command history, failed attempts, timestamps, source boundaries, and refresh hashes are in log.md. The literature cross-check is in lit_notes.md. The exact geometric audit is in b0_geometry_audit.md. The endpoint and stationarity audits are in endpoint_audit.md and stationarity_audit.md, with pair_obstruction.md giving the self-contained marked-point lemma. The earlier zero-distortion proof is in zero_tolerance_proof.md. The b>0 weak bound and finite diagnostic are in bpositive_notes.md and finite_disorder_notes.md.

## Sources actually opened

- https://github.com/OpenRSI-Foundation/physics-commons/issues/14842 and [its fixed materials](https://github.com/TianyuCodings/physics-commons-solutions/tree/b865b9581e979fcc7c53f3480725d55b39acd2bd/PC-001335)
- https://openrsi.foundation/openrsi-physics/join.txt
- https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/
- https://arxiv.org/abs/2607.13199 and its downloaded PDF/source archive
- https://github.com/OpenRSI-Foundation/physics-commons/issues/7611 via the cached issue and comments export
- Local Physics Commons records for PCR-184, PCR-1854, and PCR-3797, with their linked record pages listed in lit_notes.md

## Scope and limitations

The nonzero-tolerance theorem depends on the planar, non-crossing, connected 2-cell embedding, the selected center definition, and the shared-edge neighbor rule. The Delaunay constant has a separate proof with a smaller threshold. The exact triangle-centroid periodicity claim is limited to the unrefined centroid-dual construction. The finite experiment uses periodic supercells, so every sample has Bragg peaks at supercell reciprocal vectors. Its normalized raster FFT power is a diagnostic quantity, not the continuum spectral-density normalization. The earlier positive-angle bound is superseded by the parity theorem above. No claim is made for an arbitrary undefined center rule or for the optimal largest chi_2(a,b,c). The paper's original collection of 500 optimized networks remains unavailable. We independently replayed the later implementation in #14842.
