# Model, observables and interpretation

## Model and initialization

Lengths use σ=1 and energies use ε=1. The pair energy for r<4 is `exp(-r*r) - exp(-16)` and zero outside. This shifted truncation is an implementation choice. The paper uses the Gaussian potential and does not document the identical truncation here. Density is ρ=0.628 and the lattice constant is

\[
a = \sqrt{\frac{2}{\sqrt3\rho}} = 1.3560\ldots\,.
\]

A box with `side` by `side` triangular sites has N=`side²` and lengths `(side*a, side*sqrt(3)*a/2)`. The number of pinned particles is the nearest integer to 0.035N. The quantities compared with the paper use

\[
\Gamma^{-1}=T\,e^{\sqrt3/(2\rho)},\quad
T=0.25182488253565133\,\Gamma^{-1}.
\]

The high-temperature RP pin map comes from a 4000-sweep Gaussian-core fluid at Γ⁻¹=0.2, after which 3.5% of particles are sampled without replacement. In the fluid-cooled preparation all mobile particles retain their fluid positions and cool through Γ⁻¹=0.05, 0.02 and 0.01, each for 2000 sweeps. In the implanted preparation the same pin positions are assigned distinct ideal triangular sites with minimum total squared periodic displacement and the remaining particles occupy the unassigned lattice sites. This construction changes the mobile initial state and the cooling schedule while keeping the pin map. It is an initial condition for the same pinned-particle dynamics. The implanted state was chosen after inspecting a short pilot.

CP pins are sampled from the ideal triangular lattice and the remaining particles start at the other lattice sites. Every reported main-history measurement follows 4000 warm-up and 4000 acquisition sweeps at each of Γ⁻¹=0.0056 and Γ⁻¹=0.0140 for RP or Γ⁻¹=0.0182 for CP. Each acquisition contains eight equally spaced snapshots. Some runs then follow 4000+4000 sweeps at Γ⁻¹=0.0162 for RP or Γ⁻¹=0.0210 for CP. Each sweep proposes N−Np independent randomly selected mobile-particle moves. Proposals are uniform in a square with component half-width `min(0.32, 0.12 sqrt(Gamma_inverse/0.0145))`. Pinned particles never move. The C++ sampler uses the Metropolis criterion and linked cells whose width is at least the cutoff plus the maximum component jump. The independent endpoint energy calculation verifies each stage's accumulated energy increment.

This is a finite-length Monte Carlo study. It does not reproduce the 2×10⁷ molecular-dynamics steps, Berendsen thermostat, or demonstrated equilibration protocol of Jami et al. Equal Γ values do not map 4000 MC sweeps to the original molecular dynamics time. The primary paper reports roughly 0.75 for RP ψ₆ at Γ⁻¹=0.0056 in its Fig. 2, while our fluid-cooled histories remain much less ordered. The implanted histories approach that one observable but are not thereby validated as equilibrium samples.

## Periodic defects and orientational order

`src/analyze.py` triangulates the central copy with a periodically padded Delaunay mesh. It checks that all circumdisks touching the central cell have diameter below the padding and expands the padding if necessary. It requires the 6N directed bonds of a triangulated torus and verifies every directed bond has a unique reverse. The degree qᵢ defines a defect by qᵢ≠6. The orientational and translational order parameters are

\[
\psi_{6,i}=q_i^{-1}\sum_{j\in N_i}e^{6i\arg(r_j-r_i)},\qquad
\psi_6=\left|N^{-1}\sum_i\psi_{6,i}\right|,\qquad
\psi_T=\left|N^{-1}\sum_i e^{iG y_i}\right|,
\quad G=\frac{4\pi}{\sqrt3a}.
\]

The reported connected-defect fraction counts non-sixfold sites in connected components of six or more using only Delaunay edges with both endpoints defective. In a perfect triangulation the degree sum is 6N. A dislocation candidate is an adjacent 5–7 pair with separation at most 1.5a. A bipartite matching first maximizes the number of disjoint pairs, then minimizes their total separation. Higher-coordination defects and unmatched 5 or 7 sites remain in the denominator of every defect fraction.

## Dislocation linking statistic

For each matched 5–7 pair, let its midpoint be c and rotate the vector from the 5-site to the 7-site by 90 degrees to define a signed normal. Link two midpoint candidates when their separation is ≤5.6a, their normals agree within 60 degrees and their connecting vector lies within 35 degrees of the tangent to both normals. A connected component must contain at least three dislocations. Around each midpoint, form means of ψ₆ on both sides, in radius-1.8a disks centered at c±2a times the candidate normal. Each side must contain at least four sixfold sites with |ψ₆,ᵢ|≥0.5 and the modulus of its averaged ψ₆ must be at least 0.6. The inferred signed angular jump is one sixth of the phase difference of those two means. A component is counted by the primary proxy if at least two local jumps are available and their signed median has magnitude at least 3 degrees. The numerator is twice the number of dislocations in counted components and the denominator is the total number of non-sixfold sites.

The link statistic uses local signs, alignment, finite spatial reach and a local orientation jump. The review controls in [paper §4](submission/paper.md) show why the legacy `gb_fraction` field and size comparisons cannot be interpreted as measured boundary fractions. They cannot unambiguously classify all boundaries or calibrate the false-positive rate of a noisy liquid. Candidate normals from distorted 5–7 dipoles need not equal topological Burgers vectors. At small misorientation the physical separation can exceed any fixed cutoff. The threshold was calibrated using synthetic bicrystals and must be varied. The original paper's distance 2.15a is a separation criterion for bound pairs of opposite-sign dislocations in the pure system. It is not a general bound on the spacing of same-sign dislocations in a grain boundary.

For each pin map, ratios pool counts over its eight acquisition snapshots or 20 aging snapshots. Ensemble means and standard errors treat independent pin maps, rather than snapshots, as independent observations. If no defects occur across a map, its defect fraction is undefined and omitted from ratio summaries. The number of contributing maps appears in the summary CSV. The difference between the mean of the second and first halves of each stage is recorded as a basic drift diagnostic. It is not a proof of equilibration and does not measure long-time correlations.

## Known-angle bicrystal

Let θ=atan(1/(5√3)). Triangular-lattice vectors `(m,n)=(-2,5)` and `(-3,5)` in basis `a₁=(a,0)`, `a₂=(a/2,√3a/2)` have Cartesian coordinates `a(±1/2,5√3/2)`. After rotations by ±θ these vectors both become vertical with length √19 a. A rectangular cell of height 4√19 a can therefore contain two oppositely rotated lattices with exact periodicity along the interface. `src/bicrystal.py` joins them at x=0 and x=15a, removes sites separated by less than 0.7a at the joins and adds reproducible 10⁻⁵a jitter to break Delaunay degeneracies. The two interior crystal orientations differ by `2θ=13.1735511°`. Four periods of the primitive interface height permit four dislocations at each interface. This is a geometric diagnostic, with no thermal relaxation or claimed equilibrium.

At four offsets between 0 and 0.6a, every defective vertex belongs to one of eight isolated 5–7 pairs, with the largest connected defect component having size two. Two differently oriented crystal domains are nonetheless separated by interfaces. The six-site connected-cluster fraction is zero. At 2.15a the array proxy also returns zero. With the calibrated 5.6a gap its fraction varies from 0.375 to 1 across these offsets. A fifth offset, 0.8a, gives 11 pairs and 0.364. The measured interior orientation difference agrees with the prescribed angle to about 1.2×10⁻⁵ degrees. This example demonstrates both a false-negative mechanism of defect-connectivity clustering and the gap/registration sensitivity of the proxy.

## Continuation and source-paper comparison

For two CP maps and two implanted RP maps at N=4356, `src/age.py` continues the above-reference-transition stage for 40000 sweeps and records 20 snapshots, each separated by 2000 sweeps. The additional maps use seed 335511, and the original maps use 335510. These are four individual, correlated histories; two maps per protocol do not supply a reliable equilibrium uncertainty estimate. The high-temperature seed-fluid global ψ6 values are recorded in `results/fluid-check.csv`.

The source identifies the CP transition from susceptibilities near Γ⁻¹=0.0187. The short CP histories retain ψ6≈0.763 at Γ⁻¹=0.021. The short implanted RP histories retain ψ6≈0.618 at Γ⁻¹=0.0162, where the source describes exponentially decaying orientational correlations. A single global order parameter and a spatial correlation function are different diagnostics, but their persistence and the small simulation duration make an equilibrium phase assignment unjustified. Both RP and CP melting behavior need substantially stronger dynamical and finite-size checks.

The independent orientation audit in `src/orientation_audit.py` rebuilds the periodic graph with all nine complete tiles, forms ψ6 from bond angles, and evaluates the real, unconnected annular pair average in 2–4a, 8–10a and 16–18a by weighted periodic cKDTree counts. For one frame in each invocation, a separate direct O(N²) pair loop verifies the pair counts and sums. These correlations include pins and are not fitted phase exponents. `src/verify_orientation.py` compares all 72 selected frames against the final primary order and defect counts. `src/aging_report.py` averages the first and last five aging frames separately and pools proxy numerator and denominator within each such block.

`src/tile_bicrystal.py` applies a uniform similarity transformation to the earlier 0.6a-offset control to bring its density to ρ=0.628. A full-tile Delaunay mesh and independent union-find verify 1×1 through 4×4 tilings. All defective vertices remain within 0.787a of an interface and the maximum defective component has size two. The scaled structure is still only a prescribed geometric control: it is not equilibrated and is not drawn from either pinned ensemble.
