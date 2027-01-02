# PC-4657 literature and overlap audit

## Update on previously accepted PC-4657 work, 2027-01-02 UTC

The earlier snapshot below predates two accepted submissions. The live local
refresh at 2027-01-02 04:14 UTC listed Qian's [#18681](https://github.com/OpenRSI-Foundation/physics-commons/issues/18681) and Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342). Both issue bodies and their pinned manuscripts were opened. Qian gives a coupled-ascent example whose basin boundaries and volumes factorize and a conditional count–geometry variance decomposition. Kuang gives the same planar empty-diameter-disk singleton criterion, lune area and conditional singleton probability derived independently in this package, then proves a two-term planar small-basin tail. This package's fixed-dimensional allocation argument and explicit bulk variance and TV bounds are distinct in scope from Kuang's stated tail result. The finite-n product-map calculation is retained as a baseline and should be read alongside Qian's earlier example. The source audit is not a proof of priority or an exhaustive search.

Pinned source texts read during this update were Qian's https://github.com/QingyunQian/OpenProblemHunter/blob/88facea5b32843bee024ca09e3a01f6b53135fc5/problems/soft-matter/PC-004657-conditional-basin-tilt/submission/solution.md and Kuang's https://github.com/fykuang02/open-problem/blob/f59497561a2b3b2f77d1f7750f4426ed0daafd35/problems/PC-4657/README.md. The snapshots are not redistributed in this package.

The third-party PDFs and extracted source texts discussed below were opened in
the research archive and are omitted from this package. Historical source
paths in this audit refer to that archive.

## Fixed-dimensional audit of arXiv:1607.05915

The original PDF https://arxiv.org/pdf/1607.05915 was opened during the source
audit. Edelsbrunner, Nikitenko and Reitzner, Theorem 1, give the Gamma radial
law and critical-simplex
intensities; Eqs. (33) and (34) give single and pair cone moments, Eq. (53)
gives 3pi^2/16 for the d=3 critical-simplex intensity, Eqs. (62)–(67) include
the two-dimensional triple sine factor with cone-area normalization, and
Eq. (81) gives 128/27 for d=4. Their sign-orbit/volume-weighted spherical
shape calculation is prior work. The independent formulas and simulations in
this project reproduce these as checks; they are not a novelty claim.

Folena et al. Eq. (4), Fig. 4, Appendix C and Appendix H already define and
study the Delaunay basins. The opened issue #12744 treats uniform stable-state
shape and sign flips; #13999 concerns an upper bound under VA-edge step-cost
constraints, a different question from all-chain termination. The proposed
increment is the isolated-basin submeasure and explicit variance/TV
consequences and the all-chain/finite-basin argument. Kuang's #19342 also
establishes the planar singleton criterion and conditional probability that
were independently recovered here. The source review is not an exhaustive
priority search.

The fixed-dimensional isolation and allocation argument and the explicit
variance and TV bounds in submission/solution.md are proposed partial
single-tracer contributions. The planar singleton law is also established in
Kuang's #19342. The many-body mechanism remains unresolved. The preliminary
recommendation later in this historical audit is superseded where it would
describe every single-particle result as replication.

## Gabriel graph and singleton overlap check, 2027-01-01

The already-opened Folena et al. text, Fig. 4(a), explicitly discusses the
numerical fraction of basins composed of one Delaunay simplex. The edge
criterion itself is standard: David Aldous, Spatial Networks, 2013,
https://www.stat.berkeley.edu/~aldous/206-SNET/p1-73.pdf, states that an edge
is Gabriel exactly when its diameter disk is empty, and raises Poisson
Gabriel-triangle counting. The original was opened during the source audit.

Draganov, Edelsbrunner, Rosenmeier and Saghafian, Expected length of the
Euclidean minimum spanning tree and 1-norms of chromatic persistence diagrams
in the plane, Section 1, https://pub.ista.ac.at/~edels/Papers/2026-06-EMSTlength.pdf,
states that a critical Delaunay edge has an empty diameter disk, equivalently
both adjacent opposite angles acute, and identifies critical edges with the
Gabriel graph. The original and extracted text were opened during the source
audit. These sources supply prior geometric overlap. Kuang's #19342 gives the
connection between the edge condition and CALiPPSO singleton basins, as well
as the conditional lune probability. The present calculation also gives the
adjacent-predecessor distribution and derives a log basin-area variance bound.
No claim of exhaustive priority is made.

The opened issue #12744 also mentions an escape-lune argument for marginal
stability, a different context; its accepted scope and review limitations are
described below. Neither that record nor the two papers above was found to
state the full conditional singleton/adjacent-predecessor formula here.

Read at 2027-01-01T06:38:28Z (UTC) in the project workspace, using the pinned round-8 snapshot under `research/submission-refresh/round8/`.  The downloaded text files were opened directly (not inferred from titles):

* `sources/2410.05784.txt` (SHA256 `4d1b03327b1d72e3defb312387ee4bba68e555d32c957a089f92895b81c1f96b`), arXiv https://arxiv.org/abs/2410.05784, and the published full text https://pmc.ncbi.nlm.nih.gov/articles/PMC12625824/ (PDF search result https://iris.uniroma1.it/bitstream/11573/1760556/1/Folena_The-geometry_2025.pdf).
* `sources/2409.12113.txt` (SHA256 `215e111ce5652907d78a18374bc84172da7e900d6926c97f41dfede545a0a141`), arXiv https://arxiv.org/abs/2409.12113.  The arXiv record currently uses the title “Mirages in the Energy Landscape of Soft Sphere Packings”; the downloaded v4 text is the later “The Basins of Attraction of Soft Sphere Packings Are Not Fractal”.
* The pinned issue records and comments `issue-{8158,12744,13998,13999,15481,4166}.json`, `comments-{8158,12744,13998,13999,15481,4166}.json`, and `PCR-4241.json` were opened from `sources/`; public issue URLs are listed below.

## Primary baseline: Folena et al., arXiv:2410.05784

The paper fixes a single tracer in a Poisson obstacle field of intensity `rho=1`, with reduced radius/packing fraction `phi_hat = V_d r^d/d`.  An inherent structure (IS) is a stable Voronoi vertex, equivalently the circumcenter of a Delaunay d-simplex whose circumcenter lies inside the simplex.  Unstable simplices fill most of space in increasing dimension.  Equation (1) gives the Delaunay-simplex density at `phi_hat`, proportional to

`p_Gamma(phi_hat) = d^d exp(-d phi_hat) phi_hat^(d-1)/Gamma(d)`.

Equation (2) states that stability is independent of radial size, so the uniformly counted stable ISs have the same normalized Gamma law and `E_flat[phi_hat_IS]=1`; the mode is `(d-1)/d`.  This is an exact single-particle count baseline.

The relevant basin definition is Eq. (4), printed on p. 4 of the downloaded text:

`D_IS = {a: circ(a)=x_IS or there exists b in D_IS with circ(a) contained in b}`.

Here `a,b` are Delaunay simplices.  In d=2, VA-max trajectories from every point in a simplex flow to its circumcenter, so the basin is exactly a union of one stable simplex and surrounding unstable simplices.  In d>2, the same agglomeration is the exact basin for the simplex-to-circumcenter greedy/CALiPPSO map, while the local VA-max edge dynamics has an initial-simplex ambiguity and is only numerically close.  This distinction must be preserved in PC-4657.

Equation (5) makes algorithmic weighting explicit: the algorithmic mean is the sum of `phi_hat_IS` weighted by basin volume `V_B_IS/V_tot`, whereas flat IS counting has mean one.  Thus basin volume, rather than the IS density law alone, is the source of protocol bias.  Figure 4 (p. 5) shows (a) a tree graph of Delaunay basins, (b) a large d=4 tree with hierarchical/ramified structure, (c) the joint cloud of `log(V_D_IS)` and `r_IS`, and (d) conditional log-volume distributions.  The fraction of one-simplex basins falls exponentially with d.  At the uniform-density mode, the conditional log-volume is approximately log-normal; at the density typical of CALiPPSO the distribution is substantially broader.  The cloud has the anomalous non-compact scaling displayed in the paper as approximately `V_D_IS proportional to r_IS^(d^2)`, compared with `r^d` for a compact object.  The authors explicitly say that this is a qualitative fractal-like trend, not a settled exponent.

The paper's interpretation is an open conjecture, not a result: single-particle basins may remain heterogeneous because there are no collective degrees of freedom to optimize, while many-particle configuration-space basins might tessellate more efficiently and narrow the conditional volume distribution.  The text says that the origin of this difference remains open.  PC-4657 should therefore test a mechanism (simplex-shape/branching plus genuine collective coordinates) rather than restate this conjecture.

The supplementary methods were also opened.  Appendix A Algorithm 1: sample M Poisson points radially in a spherical shell; perform d projection steps to a Voronoi vertex; if unstable, move along an expanding Voronoi edge, selecting the first obstacle met, until a stable vertex.  VA-max chooses the largest radius growth edge; VA-min chooses the smallest.  Appendix C rewrites the Delaunay-basin map as a nonlocal linear-optimization/CALiPPSO step to the circumcenter of the simplex containing the current point.  Appendix D reports near-equivalence of VA-max and CALiPPSO in d=2--4 and conjectures equivalence as d tends to infinity, while explicitly warning that transfer to many-particle systems is unknown.  Appendix E defines force-min by pruning negative contact forces and is a more reluctant VA variant.

Numerical geometry details that matter for replication: exact qhull Voronoi/Delaunay tessellations used 50 samples, M=`2000*d` obstacles for d=2--5 and M=40000 for d=6; basin volume/geometry results are limited to d<=6.  Compression runs used M=`1000*d^2` to reach high d.  Appendix H says no analytic distribution of the union-polytopes (Delaunay basins) is known; it computes volumes numerically, and its radial cumulative fit uses simplex barycenters and only the 20--60% relative-volume interval as a qualitative diagnostic.  Any PC-4657 claim stronger than that needs independent validation.

## Numerical baseline: Suryadevara, Casiulis & Martiniani, arXiv:2409.12113

This is the many-particle control source.  It studies N polydisperse Hertzian disks in a periodic square, mostly at `phi=0.9`, and compares accurate CVODE integration of the steepest-descent ODE with FIRE, L-BFGS and related optimizers.  FIRE/L-BFGS can map points to the wrong minima, create discontinuous-looking basin slices and bias basin sizes; CVODE is used as the ground truth.  For PC-4657 this is a method warning: every basin-volume comparison needs a controlled integrator and a tolerance audit, otherwise apparent width/fractality can be numerical.

The paper's true-CVODE 1D slice intersections have an approximately normal distribution in `log(length)`, hence log-normal basin-cross-section lengths.  Full-dimensional survival curves from a random point follow a stretched exponential `exp(-C r^alpha)` rather than a scale-free law.  CVODE box-counting boundary dimensions are near 1 (about 1.1) and nearly density-independent, while FIRE/L-BFGS produce a spurious increase toward jamming.  MCMC basin-volume estimates use `F_0=-log V`; optimizer volumes are systematically biased and show a “rich-gets-richer” effect.  The source does not prove equiprobability and does not provide the single-versus-many-particle conditional mechanism asked by PC-4657.

## Physics Commons overlap audit

### #8158, PC-13151 (finite-N many-sphere VA-max)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/8158.  The opened issue body reports strictly hop-free exact steepest radius ascent in periodic cubes, with amorphous means `phi=0.57799+/-0.00158` (N=16), `0.61821+/-0.00145` (N=32), `0.61994+/-0.00065` (N=64), `0.62430+/-0.00121` (N=128), and a variance fit exponent `beta=1.835+/-0.270` over N=32--128.  Matched-seed CALiPPSO/SLP comparisons are statistically indistinguishable at N=32--128.  The final revision comment (https://github.com/OpenRSI-Foundation/physics-commons/issues/8158#issuecomment-8128454654) documents removal of silent LP hops, explicit hop logging and an independent finite-step Lerner event-driven integrator.  Scope is finite-N endpoint density/concentration; it gives no basin-volume distribution conditioned on final density and no explanation of Edwards equiprobability.  It is the key many-body preparation baseline if PC-4657 adds real collective coordinates.

### #12744, PC-1875 (uniform RLG IS law)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/12744.  The opened submission gives an exact large-d uniform stable-RLG result: conditional gap density `g_unif^(d)(h|phi_hat)=phi_hat(1+h/d)^(d-1)` tending to `phi_hat exp(h)`, hence `gamma=0`; normalized contact forces tend to a half-normal law, hence `theta=0`; weak-force order statistics have an Erlang limit; and a Wishart d+2 lift gives a sampler.  This substantially overlaps the flat-measure Gamma/stable-vertex baseline in 2410.05784.  The review comment (https://github.com/OpenRSI-Foundation/physics-commons/issues/12744#issuecomment-8185491667) explicitly required withdrawing the claim that this is a counterexample to the many-body protocol-independence problem: RLG is a single tracer, its thermodynamic collective limit is absent, and the reported response is not a collective extended mode.  The same review required dropping claims that compression exponents are proven and labeling the marginality argument heuristic/conditional.  Therefore PC-4657 must cite #12744 as prior work and cannot claim its uniform-law theorem as a new explanation.

### #13998, PC-3557 (harmonic-tracer relaxation)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/13998.  The result is a fixed-d Poisson-Lorentz harmonic-descent lower bound `mean excess energy >= c t^(-2)` from a positive-measure family of jammed trajectories, plus speed-moment bounds.  It does not analyze basin-volume weighting or collective degrees of freedom.  It is a nearby relaxation result only, not a PC-4657 overlap.

### #13999, PC-4659 (expected-step density bound)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/13999.  The corrected derivation gives, for expected post-projection cost `O(d^k)`, mean terminal density at most `(k/2) log d + (3/2) log log d + O(1)`, including stopping-cost correlations.  The review found a missing `V_d`; the revision restored it and checked the exact planar normalization.  It leaves constant-order thresholds open and does not simulate basins.  It is relevant only as an algorithmic path-cost control, not as a solution to equiprobability.

### #15481, PC-13153 (weak-contact Palm law)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/15481.  The opened result gives a Poisson limit of intensity `2/pi` for d times mean-normalized forces under uniform stable Poisson vertices and a fixed-d linear lower tail for the minimum VA-max contact force; it therefore excludes a positive pseudogap exponent down to zero at any fixed d, while the large-d greedy endpoint exponent and marginality criterion remain open.  The accepted-scope comment (https://github.com/OpenRSI-Foundation/physics-commons/issues/15481#issuecomment-8234492075) says exactly this.  The review (https://github.com/OpenRSI-Foundation/physics-commons/issues/15481#issuecomment-8234688060) notes overlap of the unconditional uniform-count law and d+2 Wishart lift with #12744.  PC-4657 should treat this as prior contact-force analysis and focus on basin geometry/collective suppression.

### #4166, PC-4465 (soft-sphere DMFT/GOE active-set result)
Public record: https://github.com/OpenRSI-Foundation/physics-commons/issues/4166.  This is a conditional/partial DMFT analysis of infinite-dimensional soft-sphere gradient descent, including an absorbing GOE active-contact reduction and a certified spike bound under explicitly stated hypotheses.  It does not study RLG Delaunay basin volumes or Edwards weighting.  Its review correction (https://github.com/OpenRSI-Foundation/physics-commons/issues/4166#issuecomment-7920729759) is useful methodological guidance: keep inactive coordinates after contact death, distinguish inward-derivative spike conventions, and scope physical limit claims to the assumptions actually proved.

### PCR-4241
Opened `sources/PCR-4241.json` (SHA256 `ab2c1616e2e08fdeaadb4468b98762113a3f91afda4ceaaa4904378875b66203`, public record https://openrsi.foundation/openrsi-physics/data/records/r/PCR-4241.json).  This research thread is PC-90467 on exact standing-wave transparency and refractive-index bounds (`n^2>13.000001`, upper construction 5.188543).  It is unrelated to jamming, Lorentz gases, basin volumes or Edwards weighting; no conceptual or numerical overlap was found.

## Earlier proposed scope for PC-4657, 2027-01-01

The literature already contains (i) the exact flat stable-vertex Gamma density and Eq. (4) Delaunay-basin construction, (ii) the broad conditional single-particle log-volume distributions and algorithmic reweighting, (iii) the exact/near-exact uniform-RLG force/gap laws and their single-tracer limitation, (iv) finite-N many-body VA-max endpoint densities, and (v) numerical warnings about inaccurate basin mapping. The initial audit proposed an independently reproduced, same-preparation comparison with genuine multi-particle collective coordinates as a route to the collective question. Such a comparison would examine how simplex-shape or branching contributions to conditional `Var(log V_B)` change with N, particle coupling, disorder realization and startup sampling. The later isolation and allocation argument and variance and TV bounds are partial single-tracer results. The January 2 update above records the overlap of the singleton criterion and conditional probability with Kuang's #19342.


## 2027-01-01: logarithmic simplex-volume literature

Opened Gusakova and Thäle, *The Volume of Simplices in High-Dimensional
Poisson-Delaunay Tessellations*, https://arxiv.org/pdf/1909.05589 (v1,
Sections 1–2 and Theorem 2.3). They study general typical and volume-weighted
Poisson–Delaunay simplices and their logarithmic volumes and moments. The
present X is instead the unit-circumradius area of an acute, well-centered
root under the stable-root Palm law, and V includes all ancestral triangles.
We do not claim their general simplex log-moment results as new. The original
PDF and extracted text are retained locally but excluded from the Git package;
their SHA-256 hashes and the audit records are in data/log_area/README.md.
This targeted comparison does not establish exhaustive priority.

## Audit commands and provenance

The following read-only commands were run in the project workspace before writing this note (shell /bin/sh; Python used for JSON parsing was python3; no network writes or repository changes outside PC-4657/):

find research/submission-refresh/round8 -maxdepth 4 -type f | rg '4657|source|sources'
sed -n '1,200p' research/submission-refresh/round8/sources/2410.05784.txt
sed -n '1,160p' research/submission-refresh/round8/sources/2409.12113.txt
rg -n 'Eq. 4|FIG. 4|Supplement|basin|sampling|volume' research/submission-refresh/round8/sources/2410.05784.txt
sed -n '190,430p' research/submission-refresh/round8/sources/2410.05784.txt
sed -n '700,1140p' research/submission-refresh/round8/sources/2410.05784.txt
python3 -c '...json.load(issue-{8158,12744,13998,13999,15481,4166}.json)...'
python3 -c '...json.load(PCR-4241.json)...'
python3 -c '...json.load(comments-{8158,12744,13998,13999,15481,4166}.json)...'
rg -n 'Fig. 2|basin volumes|distribution|CVODE|FIRE|uniform|conditioned' research/submission-refresh/round8/sources/2409.12113.txt
sed -n '430,650p' research/submission-refresh/round8/sources/2409.12113.txt
sed -n '1060,1215p' research/submission-refresh/round8/sources/2409.12113.txt
sha256sum research/submission-refresh/round8/sources/{2410.05784.txt,2409.12113.txt,PCR-4241.json}

The line-oriented text extract confirms the equation/figure locations used above; the hashes make the snapshot inputs auditable. Public URLs in the sections above are the source locators that were opened or matched to the pinned records.
