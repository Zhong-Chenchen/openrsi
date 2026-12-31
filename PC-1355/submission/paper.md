# Geometric false negatives and finite-history grain-boundary proxies in pinned two-dimensional crystals

## Abstract

We construct periodic triangular bicrystals at the target number density with a
13.17355° misorientation and directly verify four system sizes, 592–9,472
particles. Although all defects lie within 0.787 lattice spacings of an
interface, the defective-vertex graph consists entirely of isolated 5–7 pairs;
a detector requiring at least six directly adjacent defective vertices therefore
identifies none of them. We also analyze saved Monte Carlo trajectories for
commensurate and random pinning at 1,024, 4,356 and 9,216 particles with a
separately specified orientation-sensitive proxy. In two 4,356-particle random
pin maps, heating from Γ⁻¹=0.0140 to 0.0162 changes the map-paired proxy fraction
by +0.03035 ± 0.00067 and the global orientational order by −0.03964 ± 0.00499;
the stated uncertainty is the standard error over **two** maps. This is an
association under a specific finite simulation history, not an equilibrium or
causal result. The equilibrium size scaling and the mechanism of melting remain
open.

## 1. Question and reference

PC-1355 asks how the fraction of defects in arrays separating differently
oriented grains changes with size, and whether such boundaries control loss of
order for random pinning (RP) or commensurate pinning (CP). Jami et al. [1]
studied the Gaussian-core model with density ρσ²=0.628 and 3.5% pinned
particles at N=4,356. They reported low-temperature hexatic-like RP and anchored
solid CP states, transitions estimated near Γ⁻¹=0.0145 and 0.0187 respectively,
and large defect bunches; they identified larger-system grain boundaries as a
future question. Those phase conclusions and transition estimates are **the
reference authors' results**, not results established here. Dutta et al. [2]
report slow cooperative dynamics in related systems. The present construction,
proxy measurements and calculations below are our contributions.

## 2. Reproducible periodic counterexample

Set the reference triangular lattice vectors to
`e1=a(1,0)` and `e2=a(1/2,√3/2)` and let

\[
  a=\sqrt{2/(\sqrt3\rho)},\quad
  \theta=\arctan[1/(5\sqrt3)],\quad 2\theta=13.1735511073^\circ.
\]

The vectors `−2e1+5e2=a(1/2,5√3/2)` and
`−3e1+5e2=a(−1/2,5√3/2)` have the same length √19 a.
Rotating the two lattices by opposite angles θ makes the respective vectors
vertical. Form a periodic `30a × 4√19 a` rectangle from the two rotated
lattices on either side of its vertical midline. At the interfaces remove
overlaps closer than 0.7a, using the deterministic algorithm in
`src/bicrystal.py` with registration offset 0.6a, and add independent Gaussian
coordinate jitter of standard deviation 10⁻⁵a with seed 123. There are 592
remaining sites. Apply a single isotropic rescaling by
`sqrt((592/area)/0.628)`; it sets the number density to exactly 0.628 while
preserving all orientations and Delaunay incidences. This is a geometric
configuration; it is neither a relaxed Gaussian-core state nor a sample of
either specified pinning ensemble.

Tile this rectangle m times in each direction and apply periodic boundaries to
the resulting box. A separately constructed full nine-tile Delaunay mesh and
union-find on the defective subgraph give:

| m | N | q≠6 sites | defective components | largest component | 6-site fraction |
|---:|---:|---:|---:|---:|---:|
| 1 | 592 | 16 | 8 | 2 | 0 |
| 2 | 2,368 | 64 | 32 | 2 | 0 |
| 3 | 5,328 | 144 | 72 | 2 | 0 |
| 4 | 9,472 | 256 | 128 | 2 | 0 |

Every defective component in the four cases is a single 5–7 pair. Every defect
is within 0.786804a of one of the prescribed interfaces. Copying the unit
cell does not change the infinite periodically repeated point set, so its
generic-position Delaunay graph lifts to the larger torus: each isolated edge
has m² copies. This explains why the failure persists in the periodic family,
conditional on the numerically verified unit-cell graph and the stated
tie-breaking jitter. It does **not** prove anything about equilibrium boundary
densities. The entire test and machine-readable table are
`src/tile_bicrystal.py` and `results/tiled-bicrystal.csv`.

The orientation-sensitive proxy in §4 selects all of the defects in this one
registration. Across five registrations in the original unscaled bicrystal,
the fraction selected by a 5.6a linking range varies from 0.364 to 1.000.
At 2.15a it is zero in each. Thus even the proxy's detection rate is
configuration dependent; the bicrystal was used to choose its 5.6a setting and
is not an independent calibration set.

## 3. Model, schedules and observables

We use σ=ε=kB=1 and `Vcut(r)=exp(−r²)−exp(−16)` for `r<4`, zero otherwise,
with minimum-image periodic distances. For a side length `s` the box is
`(sa, s√3a/2)` with `N=s²`; pins are the nearest integer to 0.035N: 36, 152,
and 323 at N=1,024, 4,356, and 9,216. The inverse dimensionless coupling is

\[
 \Gamma^{-1}=T e^{\sqrt{3}/(2\rho)},\qquad
 T=0.25182488253565133\,\Gamma^{-1}.
\]

Each random-scan Metropolis sweep proposes N−Np mobile-particle displacements,
uniform in a symmetric square. Acceptance is `min(1, exp(−ΔU/T))`; symmetry
gives `π(x)q(x,y)A(x,y)=π(y)q(y,x)A(y,x)` for the finite cutoff model with
fixed pins. This detailed-balance identity does **not** establish mixing in a
finite run. The sampler, cutoff, seeds, boxes and stage-by-stage records are in
`src/` and `data/`.

RP pin positions are selected from a high-temperature fluid after 4,000 sweeps
at Γ⁻¹=0.2. In the fluid preparation, mobile coordinates are then cooled for
2,000 sweeps each at Γ⁻¹=0.05, 0.02 and 0.01. In the implanted preparation,
each fixed RP position is assigned a distinct ideal lattice site by minimum
total squared periodic distance; mobile particles are placed at the remaining
sites and cooled for 2,000 sweeps at Γ⁻¹=0.01. The implanted start was chosen
after a pilot and is not independent validation of the reference phase. CP pins
and mobile particles begin on ideal lattice sites. All principal trajectories
then spend 4,000 warm-up plus 4,000 acquisition sweeps at Γ⁻¹=0.0056 and at
the protocol-specific near value, 0.0140 RP or 0.0182 CP. Some continue for
4,000+4,000 sweeps at 0.0162 RP or 0.0210 CP. At N=4,356 two maps per
protocol then receive another 40,000 sweeps, saving 20 frames at 2,000-sweep
spacing. These are sequential heating histories.

For the periodic Delaunay neighbors of site i, define

\[
 \psi_{6,i}=q_i^{-1}\sum_j e^{6i\arg(r_j-r_i)},\quad
 \psi_6=\left|N^{-1}\sum_i\psi_{6,i}\right|,\quad
 \psi_T=\left|N^{-1}\sum_i e^{iG y_i}\right|,
 \quad G=4\pi/(\sqrt3a).
\]

The last quantity uses a **fixed** reciprocal-lattice direction and is not a
rotation-independent translational correlation length. Our additional
spatial check is the unconnected annular pair average
`g6(R1,R2) = mean[Re(ψ6,i conjugate(ψ6,j))]` over unordered minimum-image pairs
with `R1 < r_ij ≤ R2`. We report 2–4a, 8–10a and 16–18a. It includes pinned
particles. It is neither a connected correlation nor a fit to a phase-specific
power law.

Jami et al. used LAMMPS molecular dynamics, a Berendsen thermostat, 2×10⁷ MD
steps at Δt=0.005 and 8–10 pin maps; their supplement describes additional
equilibration and stationarity checks [1]. They report exponential RP g6 decay
at and above Γ⁻¹=0.0162 and CP high-temperature remnant crystallinity. Our
short, local-MC trajectories use a shifted cutoff, fewer maps, different
initialization and temperature paths, and lack an MC-to-MD time conversion.
The fact that implanted RP low-T ψ6 happens to be similar to one reference
figure is not proof of equilibrium. Reference results and present values must
not be interchanged.

## 4. Boundary proxy and uncertainty

A defect has Delaunay degree `q≠6`. Match adjacent q=5 and q=7 vertices at
separation ≤1.5a by maximum cardinality, then minimum total distance. The
signed normal is the 5→7 vector rotated 90°. Link dislocation midpoints when
their distance is ≤5.6a, their normals agree to within 60°, and the connecting
line is within 35° of both tangents. Retain connected arrays with at least three
pairs. A pair's local orientation jump is one sixth the complex phase difference
between averages of ψ6 in disks of radius 1.8a at ±2a along its normal. Disks
must contain at least four q=6 sites each, individual |ψ6,i|≥0.5 and mean
|ψ6|≥0.6. Retain arrays with at least two measurable jumps and absolute median
jump ≥3°. The proxy fraction is twice the number of selected dislocations,
divided by all q≠6 sites, pooled over frames **within** a pin map. It is
undefined when no defects occur. Exact code and all matching, periodic and
threshold conventions are in [methods.md](../methods.md).

Values below are unweighted means over independent pin maps; ± is the sample
standard error across maps. Frames in the same map are autocorrelated and are
not independent samples. With just two maps, standard errors are descriptive,
not a reliable confidence interval. Cross-size samples also share nominal RNG
seed labels, and no independence across sizes is assumed. No false-positive
rate of this classifier in a noisy liquid has been established.

## 5. Results: history, temperature, size and sensitivity

For the *same two RP pin maps* at N=4,356 and Γ⁻¹=0.0056, the fluid and
implanted paths respectively give ψ6=0.2459±0.0062 and 0.7645±0.0050; the
proxy fractions are 0.2642±0.0096 and 0.0417±0.0018. Both the mobile initial
state and cooling schedule differ, so this is a combined history comparison.

For implanted RP at Γ⁻¹=0.0140 the primary proxy gives the following map means:

| N | maps | defect density | ψ6 | proxy fraction |
|---:|---:|---:|---:|---:|
| 1,024 | 3 | 0.06889 | 0.65838 | 0.02791 ± 0.00771 |
| 4,356 | 2 | 0.06292 | 0.65720 | 0.04572 ± 0.00276 |
| 9,216 | 3 | 0.05905 | 0.66871 | 0.05449 ± 0.00519 |

This is an upward trend across these finite histories and this definition,
not an equilibrium scaling law. Replacing the linking range 5.6a by 2.15a
changes the three fractions to 0, 0, and 0.00290±0.00145; a 5° rather than
3° jump threshold gives 0.02791, 0.04430, and 0.04527. The original article's
2.15a pertains to a different opposite-sign dislocation-pair criterion, not a
universal grain-boundary spacing. CP at Γ⁻¹=0.0182 has primary proxy fraction
zero at each size among maps containing defects; CP at the coldest temperature
has no defects and its fraction is undefined, not zero.

For the same N=4,356 maps, compare near with high temperature:

| protocol | Γ⁻¹ near → high | paired Δψ6 | paired Δproxy |
|---|---|---:|---:|
| CP | 0.0182 → 0.0210 | −0.03510 ± 0.00121 | 0 |
| implanted RP | 0.0140 → 0.0162 | −0.03964 ± 0.00499 | +0.03035 ± 0.00067 |

For RP the unpaired map means move from 0.04572±0.00276 to
0.07607±0.00342. At the 2.15a range they move from 0 to 0.00227±0.00009.
Thus the apparent co-occurrence of a larger proxy fraction and reduced global
order is strongly threshold-dependent. For CP, ψ6 decreases while this proxy
remains zero; that zero cannot exclude boundaries missed by the classifier.
Neither temperature comparison establishes that a transition or causal
mechanism was observed in these histories. Tables for all sizes are in
`results/temperature-paired-summary.csv` and `results/final-summary.csv`.

At fixed high temperature the first five aging frames are 2,000–10,000 sweeps
after the aging extension starts, and the last five are 32,000–40,000. For
the two RP maps the fixed-axis ψT changes 0.23168→0.13915 and
0.15873→0.07034, whereas the corresponding pooled proxy fractions change
0.11532→0.11568 and 0.05853→0.05951. Their independent g6(16a,18a) values
change 0.36083→0.37781 and 0.37642→0.36861. For the two CP maps the same
annular correlation changes 0.57594→0.58069 and 0.58239→0.57920, with proxy
zero in both blocks. These are individual trajectories, not independent
equilibrium snapshots; a nearly unchanged ratio is not a calibrated absence of
boundary changes, and a single ψT direction is not an independent phase test.
The raw blocks and per-map changes are in `results/aging-blocks.csv` and
`results/aging-deltas.csv`.

## 6. Independent checks and limitations

1. An all-pairs C++ Metropolis implementation independently replays 9,880
   proposals at each of three temperatures; all accepted counts and final
   coordinates match the linked-cell kernel, with energy-increment mismatch
   at most 1.1×10⁻¹⁴.
2. Replaying the original 400-sweep RP baseline gives identical pins and all
   saved coordinates in its eight stages. The complete-data audit checks 21
   runs, 114 original stages, 24 high stages and four aging stages, including
   hashes, pin immobility, stage boundaries and independently recomputed
   endpoint energies; the largest energy residual is 1.13×10⁻¹⁰. A separate
   lineage audit reconstructs the original random seeds, every stage initial
   state and all nine minimum-cost implantation assignments.
3. An independent full nine-tile Delaunay construction recomputes 72 selected
   high and early/late aging frames and agrees on defect counts and ψ6, ψT to
   1.12×10⁻¹⁶. Its tree-based annular pair sums were checked against a direct
   all-pairs calculation. This independent triangulation does not validate the
   physical grain-boundary proxy.
4. Separate aggregation and coverage code verifies all 464 saved primary
   frames under each of three threshold settings, including 80 aging frames,
   156 map groups and 66 ensemble groups. A fresh complete reanalysis agrees
   with every archived value exactly in the recorded environment. Original
   analysis files are retained.

Further independent runs starting from equilibrated fluids and crystals,
autocorrelation and stationarity tests, calibrated classification of
relaxed boundaries and noisy fluids, many more quenched maps, larger sizes,
and measurements across the actual finite-size transition are required. A
causal test would need a controlled manipulation of boundaries or a validated
mechanistic model; correlation of variables constructed from the same local
orientations is insufficient. The official problem has no machine checker and
requires expert review. Full outputs are in `check_output.txt` and `results/`.

## References actually opened

1. P. Jami, P. Chaudhuri, C. Dasgupta and A. Ghosal, *The effect of disorder on
   phases across two-dimensional thermal melting*, arXiv:2307.09327v2, main
   text and supplement: https://arxiv.org/pdf/2307.09327v2
2. S. Dutta et al., *Cooperative motion in equilibrium phases across
   two-dimension melting in pure and disordered systems*, arXiv:2411.15654v1,
   main text and supplement: https://arxiv.org/html/2411.15654v1
3. Physics Commons, PC-1355 statement and expert-verification status:
   https://openrsi.foundation/openrsi-physics/commons/p/PC-001355/
4. Related public issue #14844, about a different 1/r³ dipolar model and a
   different question, inspected during duplicate checking:
   https://github.com/OpenRSI-Foundation/physics-commons/issues/14844
