# Audit of the Poisson--Voronoi and random-grain proposal

This note audits the proposed route based on a Poisson--Voronoi tessellation, an
equivariant acceptance or thinning rule, triangular-lattice points placed inside
random grains, and independent jitter. The distinction between an infinite-volume
statement and a finite diagnostic is explicit throughout. The reproducible checks
are in grain_construction_audit.py, with output in grain_construction_audit_output.json.

The route can supply a stationary, isotropic, ergodic trivalent graph with no
nonzero Bragg peaks and decaying six-fold bond order. It does not supply the
two-phase stealth gap required by PC-1335. There is an exact no-open-gap theorem
for the independent Poisson Boolean-grain analogue. A local finite-energy version
of the same obstruction applies to a Poisson--Voronoi disk-and-wall medium when
the acceptance rule leaves two shielded local configurations with positive
conditional probability. This condition covers ordinary independent thinning and
other nondegenerate local acceptance rules. It does not cover a globally
constrained process engineered to be stealthy.

## Verdict by proposed component

| component | statement that can be proved | remaining obstruction |
| --- | --- | --- |
| homogeneous Poisson nuclei | stationary, isotropic, mixing, ergodic | no exact two-phase stealth gap from the random-grain route |
| Poisson--Voronoi graph | planar and trivalent almost surely at interior vertices | bond-angle RMS and bond-length CV are strictly positive |
| Delaunay nuclei as face centers | the Delaunay graph is exactly Voronoi face adjacency | this is a progenitor convention, not a generic centroid convention |
| area or vertex-mean cell centers | equivariant factors remain stationary and mixing | their Delaunay graph can differ from the Voronoi face graph |
| independent small jitter of a triangular lattice | stationary after a uniform fundamental-cell shift | reciprocal-lattice Bragg peaks survive whenever the jitter characteristic function is nonzero |
| independent bounded Poisson grains | an exact compact-support covariance formula | its Fourier transform cannot vanish on a wave-number ball |
| globally rotated lattice | ensemble orientation can be isotropic | every realization still has Bragg peaks, so it fails the stated per-realization test |

## 1. What a Poisson--Voronoi sample does provide

Let $\Pi$ be a homogeneous Poisson process in $\mathbb R^2$ with intensity
$\lambda>0$. Almost surely there are no four cocircular nuclei and no three
collinear nuclei. The Voronoi tessellation therefore has bounded polygonal cells
and every Voronoi vertex is incident to exactly three Voronoi edges. The dual
graph is the Delaunay triangulation of $\Pi$. Scaling space changes $\lambda$
and the vertex density but leaves the dimensionless quantities $a$, $b$, and
$c$ unchanged.

The Poisson translation action is mixing. Any translation-equivariant measurable
factor of a mixing process is mixing. Hence the Voronoi graph, its vertices, the
nuclei, and any measurable cell mark obtained from a bounded-window stabilized
construction inherit stationarity, ergodicity, and mixing. In the usual
diffraction formulation this removes nonzero pure-point Bragg peaks from the
point process almost surely. The only unavoidable pure point is the trivial
zero-wave-number contribution from the mean density.

For the nuclei $X_i$, define the Delaunay bond mark

$$
\psi_i=\frac1{\deg(i)}\sum_{j\sim_D i}\exp\!\left(6\,\mathrm i\,\arg(X_j-X_i)\right).
$$

The Delaunay degree is finite almost surely. Isotropy gives
$\mathbb E\psi_i=0$. Poisson--Voronoi functionals have exponential stabilization,
so a mark at a nucleus can be approximated by a functional of points in a radius
$R$ neighborhood with an error probability bounded by $C\exp(-cR^2)$. Two such
truncated marks are independent once their neighborhoods are disjoint. Sending
$R$ to infinity gives

$$
\mathbb E^{0,r}\!\left[\psi_0\overline{\psi_r}\right]\longrightarrow 0\qquad\text{as }|r|\to\infty,
$$

for the two-point Palm version, and therefore the usual radial $g_6(r)$ tends to
zero when it is defined from these marks. The same conclusion applies to polygon
area centroids or vertex means if those marks are used with their own stabilized
neighbor rule. This gives the correct infinite-volume interpretation of the
finite far-pair values reported by the exploratory script.

The geometric tolerances are nonzero. A Poisson--Voronoi edge length has finite
moments of every fixed order and is non-degenerate, so its coefficient of
variation is strictly positive. Voronoi corner angles are non-degenerate, so the
120-degree RMS is strictly positive. Under the Palm law of a nucleus, a finite
configuration of nearby nuclei can surround the nucleus tightly and produce a
cell with area below any prescribed positive threshold. Thus the small-cell
fraction is positive for the half-mean cutoff. The exact numerical values are not
needed for the no-gap obstruction.

## 2. Stationary thinning and acceptance

Give each Poisson nucleus an iid mark and retain it when a translation-equivariant
acceptance functional returns one. The retained process is a factor of the marked
Poisson process, hence remains stationary and ergodic. If the acceptance is a
finite-range or stabilizing functional, the retained process remains mixing and
the Voronoi/Delaunay marks retain the no-Bragg and $g_6$ decay properties above.

This factor statement also gives a useful obstruction. A nonempty exact triangular
lattice with a random global shift has nontrivial pure-point dynamical spectrum and
is not mixing. A mixing Poisson factor cannot equal such a lattice almost surely.
An acceptance rule can produce a disordered subset or a random graph, but it cannot
turn a mixing Poisson input into an exact periodic triangular lattice while
preserving the factor property. Conditioning on one global periodic event is not a
local thinning and forfeits the mixing argument.

## 3. Exact no-gap theorem for independent Poisson grains

The simplest random-grain analogue already rules out the desired stealth gap. Let
$\Pi$ be Poisson with intensity $\lambda$ and let each point carry the translate
of a fixed bounded grain $G$. Write

$$
I(x)=\mathbf 1\{x\in\cup_{p\in\Pi}(p+G)\}.
$$

For $r\in\mathbb R^2$, set $G_r=G+r$ and
$A(r)=|G\cap G_r|$. The uncovered event has probability
$\exp(-\lambda|G|)$ and the joint uncovered event has probability
$\exp[-\lambda |G\cup G_r|]$. Therefore

$$
C(r)=\operatorname{Cov}(I(0),I(r))
=e^{-2\lambda|G|}\big(e^{\lambda A(r)}-1\big).
$$

This covariance is nonnegative, is positive at $r=0$, and is supported inside the
bounded difference body $G-G$. The Fourier transform of a compactly supported
$L^1$ function is real analytic on $\mathbb R^2$ and extends to an entire function
of the complex wave vector. If the spectral density vanished on an open ball
$0<|k|<K$, real analyticity would force it to vanish identically. Its inverse
Fourier transform would then give $C(0)=0$, contradicting the positive variance
of $I(0)$. Hence an independent bounded-grain Poisson union has no stealth gap
for any $K>0$.

For equal disks of radius $r_0$,

$$
A(d)=2r_0^2\arccos\!\frac d{2r_0}-\frac d2\sqrt{4r_0^2-d^2},\qquad 0\le d<2r_0,
$$

and $A(d)=0$ for $d\ge2r_0$. With $r_0=0.24$ and $\lambda=1$, the script finds
$C(0)=0.1381282844$ and $C(0.48)=0$. Numerical radial Fourier values at
$k=0,1,5,10,20,40$ are positive in the printed check. Those samples only
illustrate the analytic theorem and are not the proof.

### Local finite-energy extension to Poisson--Voronoi disk-and-wall media

The Voronoi edge-and-wall indicator is not a Boolean union of independent fixed
grains, so the preceding closed covariance formula cannot be copied verbatim. A
local resampling argument still gives a no-open-gap theorem under an explicit
finite-energy hypothesis.

Assume there is a positive-density family of disjoint boxes $Q_n$ such that, on a
shielding event depending only on nuclei in a slightly enlarged box $Q_n^+$, the
Voronoi graph inside $Q_n^+$ is independent of nuclei outside $Q_n^+$. Assume
further that, conditional on the outside and on the shielding event, two interior
configurations occur with probabilities bounded away from zero and produce two
different compactly supported phase patches. This is the ordinary Poisson
finite-energy property. A finite ring of nuclei around $Q_n^+$ supplies the
shielding, and independent thinning with nonzero acceptance probabilities leaves
both interior configurations available.

Let $D_n(x)$ be the difference of the two local phase indicators. Conditional
variance of the window Fourier transform

$$
F_R(k)=\int_{W_R}I(x)e^{-\mathrm i k\cdot x}\,dx
$$

then gives, after summing disjoint boxes,

$$
\liminf_{R\to\infty}\frac{\operatorname{Var}F_R(k)}{|W_R|}\ \ge\ c_0\,|\widehat D(k)|^2
$$

for some $c_0>0$ and one nonzero local patch difference $D$. Since $D$ is compactly
supported, $\widehat D$ is entire. It cannot vanish throughout any open wave-number
ball unless $D=0$. Therefore the phase spectral density cannot vanish on an open
ball. A finite-range or stabilizing accepted Poisson--Voronoi construction with
genuine local randomness is consequently incompatible with the PC-1335
two-phase stealth requirement.

The hypothesis is the precise boundary of this argument. A globally constrained
acceptance rule could remove the local resampling freedom, so this note does not
claim a no-gap theorem for every conceivable stationary point process. It does
show that ordinary Poisson--Voronoi sampling, iid thinning, and local acceptance
do not produce the requested positive $K$.

## 4. Independent jitter of a triangular lattice

Let $\Lambda$ be a triangular lattice of spacing $s$. Add a uniform random shift
$U$ in a fundamental cell and iid displacements $D_x$ with characteristic
function $\varphi(k)=\mathbb E e^{-\mathrm i k\cdot D_x}$. The point process
$Y=\{x+U+D_x:x\in\Lambda\}$ is stationary. Its diffraction has Bragg
intensity at every reciprocal vector $G\in\Lambda^*\setminus\{0\}$ proportional
to

$$
|\varphi(G)|^2.
$$

The diffuse part is the usual independent-displacement term
$\lambda(1-|\varphi(k)|^2)$, while the pure-point part is
$\lambda^2\sum_{G\ne0}|\varphi(G)|^2\delta_G$. A random global rotation only
rotates these peaks in each realization. It does not meet a per-realization
no-Bragg condition.

For the first triangular reciprocal magnitude

$$
G_1=\frac{4\pi}{\sqrt3\,s},
$$

any displacement supported in a disk of radius $d$ satisfies

$$
|\varphi(G_1)|\ge1-G_1d.
$$

Thus $d<\sqrt3s/(4\pi)$ forces a nonzero first Bragg peak regardless of the
displacement law. For Gaussian jitter with standard deviation $\sigma$,
$|\varphi(G_1)|=\exp(-\sigma^2G_1^2/2)>0$ for every finite $\sigma$. The script
uses $s=1$, $d=\sigma=0.05$ and obtains the rigorous lower bound
$|\varphi(G_1)|\ge0.63724$ and relative Bragg weight at least $0.40607$ for any
law supported in that disk.

Large jitter can be chosen so that one or more characteristic-function values
vanish, but then a fixed triangular edge set has no topology guarantee. Independent
displacements have positive probability of changing the order of nearby points
unless an explicit small-displacement isotopy bound is imposed. Recomputing a
Delaunay triangulation repairs planarity at the cost of changing the graph and
losing the original triangular-lattice incidence.

## 5. Center, progenitor, and Delaunay conventions

For a Poisson--Voronoi tessellation there are three distinct point sets.

1. The Poisson nuclei are progenitors and are the vertices of the Delaunay graph.
2. Voronoi graph vertices are circumcenters of Delaunay triangles and are the
   trivalent network vertices.
3. A Voronoi face centroid or vertex mean is a fourth point set derived from each
   face.

Nucleus adjacency is exactly Voronoi face adjacency. Centroid adjacency after a
new Delaunay computation is not generally the same graph. The script gives a
reproducible seed with 205 interior cells, 546 Voronoi face-adjacency edges, and
601 edges in the Delaunay triangulation recomputed from polygon centroids. Twenty
face edges are missing and 75 extra centroid edges appear. Therefore a $g_6$
statement proved for progenitor nuclei cannot be transferred to centroid centers
unless the construction explicitly retains the same incidence. Likewise, a
theorem for shared-edge neighbors does not automatically apply after recomputing
Delaunay neighbors on moved centers.

This distinction is also relevant to the source paper. Its order parameter is
defined on progenitor coordinates and their triangulation edges, while the second
optimization stage can move final network vertices. An arbitrary final network has
no canonical inverse map to the original progenitors.

## 6. What the finite Poisson--Voronoi output means

The script replays two finite samples at side length 40 and prints values near
$b=0.50$--$0.53$ radians, $a=0.63$--$0.67$, and a small-cell fraction
$c=0.158$--$0.166$. The far-pair finite-window real $g_6$ values are close to
zero. These numbers are consistent with the mixing picture and show that ordinary
Poisson--Voronoi geometry is substantially more distorted than the small-$a,b,c$
regime in the PC-1335 target. They remain finite-window diagnostics. They do not
prove the infinite-volume limits, do not prove no Bragg peaks for a particular
periodized sample, and do not prove a spectral gap.

## Failed routes and precise repair conditions

| attempted route | failure | condition required to repair it |
| --- | --- | --- |
| use a finite Poisson--Voronoi window as a construction | boundary pruning and finite FFT do not establish an infinite stationary law | prove a stationary law and analyze its diffraction and phase spectrum |
| infer a stealth gap from small finite low-$k$ FFT values | a finite periodic box has reciprocal supercell modes and nonzero spectral leakage | prove exact vanishing of the continuum spectral density on an open ball |
| use iid thinning to tune geometry while retaining a gap | local finite-energy resampling leaves positive phase variance and forbids an open gap | impose a global hyperuniform constraint, then prove it preserves trivalence and the required geometry |
| fill each random grain with a triangular lattice | grain boundaries do not supply a single edge-to-edge trivalent graph, and local lattice phases are not the Voronoi progenitor graph | specify a globally planar graph and prove its incidence after boundary matching |
| jitter a triangular lattice independently | small jitter leaves Bragg peaks, large jitter can cause flips or crossings | choose a displacement law with all reciprocal characteristic values zero and separately prove planarity and no Bragg in each realization |
| replace progenitors by centroids and retain the same $g_6$ proof | centroid Delaunay neighbors differ from face adjacency | state the center and neighbor convention, then reprove the mark bound for that graph |
| randomize a global lattice orientation | each realization still has rotated Bragg peaks | use a genuinely mixing construction with no global lattice phase |

Under the ordinary Poisson--Voronoi, local thinning, and independent-grain
assumptions, the proposed construction therefore gives a valid disordered
trivalent geometry but fails the positive two-phase stealth-gap requirement. The
remaining possibility is a globally constrained, topology-preserving hyperuniform
construction. No such construction is supplied by the suggestion, and the finite
diagnostics cannot substitute for it.


## 7. Line-by-line audit of the mosaic construction

The new construction file proposes a large-grain mosaic, saturated Poisson filling,
independent jitter, and a Voronoi graph on the resulting sites. Most of the
geometric mechanism is coherent, but several statements need explicit hypotheses
before they are theorems.

### Stationarity, mixing, and saturation

A clean input model is a marked Poisson process of grain nuclei of intensity
$L^{-2}$, iid grain orientation and phase marks, iid arrays of grid-site jitter
marks, and an independent space-time Poisson process for the filling proposals.
All of these inputs are stationary and mixing under spatial translations. If the
accepted set is defined as a measurable factor of those inputs, stationarity and
mixing pass to the accepted sites and to the Voronoi graph. Saying that the rules
commute with Euclidean motions in distribution is enough for isotropy of the law
only after the orientation and phase marks have been specified as iid uniform
marks.

The decreasing-time ancestor estimate should be stated for a proposal at a fixed
finite time $t$. The expected number of backward chains of length $n$ is bounded by
$ t^{n+1} (\pi 0.9^2)^n/(n+1)!$, which tends to zero as $n\to\infty$. A countable
union over integer time slabs then rules out an infinite ancestral chain almost
surely. The displayed estimate with an arbitrary finite horizon $T$ does not by
itself prove a statement at $T=\infty$. After this measurability step, hard-core
packing gives local finiteness. Saturation follows because an open ball that stayed
more than $0.9$ from all accepted sites would eventually receive a proposal whose
first local arrival is accepted.

The intensity estimate needs the accepted filling points included explicitly.
Every point farther than $2+1/\sqrt3<3$ from a grain boundary already lies within
$0.9$ of a retained unit triangular-grid point. Therefore accepted filling points
are confined to a fixed boundary layer. The mean area fraction of that layer is
$O(L^{-1})$ for a Poisson--Voronoi tessellation of intensity $L^{-2}$, and hard-core
packing bounds its accepted-point intensity by another $O(L^{-1})$. The grid points
lost in the two-unit boundary layer also have intensity $O(L^{-1})$. This proves
$\lambda_L=2/\sqrt3+O(L^{-1})$ after those two terms are written separately.

### Voronoi trivalence and geometry

After displacement by $\varepsilon Z$ with a continuous density, every fixed finite
set of site coordinates has probability zero of containing a collinear triple or a
cocircular quadruple. Countability of the site set gives the assertion almost
surely for the whole configuration. The separation and covering bounds make the
site set Delone, so all Voronoi cells are bounded, the edge graph is connected,
and vertex degrees and local counts are uniformly bounded. Euler's formula then
identifies site intensity $1/2$ with Voronoi-vertex intensity $1$ and edge
intensity $3/2$.

The half-mean cell-area claim is quantitatively valid. After the final scaling, a
Voronoi cell contains a disk of radius
$\tfrac12 s_L(0.9-2\varepsilon)$. Its area tends to
$\pi s_0^2(0.9)^2/4\approx1.472>1$, while the mean cell area tends to $2$. For
large $L$ and small $\varepsilon$ this gives $c=0$ exactly.

The $a,b$ estimates require an edge-incidence statement. Away from a fixed-width
grain boundary layer the unjittered points are one triangular grid, and the strict
empty-circumcircle margin of its elementary triangles gives a fixed combinatorial
neighborhood for all sufficiently small normalized jitters. The number of affected
edges, corners, and local lengths per unit area is uniformly bounded by the Delone
constants. The boundary layer has expected area fraction $O(L^{-1})$. These facts
justify expected squared-error bounds of order $O(L^{-1}+\varepsilon^2)$ after
normalizing by edge and corner intensities. The proof should state explicitly that
accepted filling points are absent in the interior region used for this comparison.

### The center convention and the single-sample $g_6$ claim

For this construction the clean center convention is the jittered sites, which are
Voronoi-cell nuclei, with Delaunay neighbors. The network vertices are the
circumcenters of Delaunay triangles. This is a progenitor convention. Replacing the
centers by polygon centroids and recomputing Delaunay neighbors changes the graph in
general, as the centroid mismatch check above demonstrates.

Mixing and isotropy imply the ensemble Palm limit
$g_6(r)\to0$ for the jittered-site marks. The proposed density argument using
$A(x)$ and $B(x)$ is valid once the bounded interaction radius supplied by the
Delone covering bound is stated. It also correctly uses the centered complex mark
$B$, whose mean is zero by isotropy.

The passage from fixed-width annulus limits to a statement for one realization
needs one extra uniformity step. Ergodicity gives convergence for each fixed
rational annulus as the observation window grows. Convergence on a countable family
of fixed annuli does not alone imply that the empirical ratio is small for all
sufficiently large radii in one sample. A valid per-realization statement needs a
uniform ergodic theorem or a mixing concentration bound with a summable tail over
annuli. If PC-1335 uses the stationary Palm pair ratio as its definition of
$g_6$, the ensemble limit is enough. If it requires the empirical single-sample
limit, this uniformity is an outstanding proof obligation.

### Centered integrated spectrum upper bound

Let $S$ be the centered spectral measure of the stationary phase indicator $X$.
If $\widehat f=1$ on $|k|\le K$ and $\widehat f$ is supported in
$|k|<K'<G_0$, then
$S(\{|k|\le K\})\le\operatorname{Var}[(f*X)(0)]$. The comparison field $Y$ is the
periodically extended honeycomb from the origin grain's grid. Its first nonzero
reciprocal vector exceeds $K'$ for large $L$, so $(f*Y)(0)$ is the deterministic
unit-cell mean. This step is a valid Fourier-series calculation for the continuous
union of disks and walls and includes overlaps.

The estimate $\mathbb E d_j^2\le C\varepsilon^2+C(1+|j|)/L$ needs the following
uniform inputs. The origin grain must contain a buffered copy of $Q_j$, accepted
filling points must be absent there, the number of local disks and wall segments
must be uniformly bounded, and the symmetric-difference area of a jittered segment
must be Lipschitz in its endpoint coordinates. Delone bounds supply the count, and
the boundary probability estimate
$\mathbb P(D\le t)\le\min(1,2\pi t/L+4\pi t^2/L^2)$ supplies the exceptional term. With
these conditions, rapid decay of $f$ makes the weighted lattice sum finite and
proves
$S(\{|k|\le K\})=O_K(\varepsilon^2+L^{-1})$. This is an integrated centered
upper bound. It gives no pointwise spectral-density estimate.

### Local lower floor and the exact-gap obstruction

The proposed testing-site argument can be made into a local lemma. Select interior
grid sites with independent priorities and keep a site when it is the smallest
priority in its radius-20 neighborhood. The selected sites are separated by more
than 20, and their intensity is bounded below uniformly in $L$ after the
$O(L^{-1})$ boundary layer is removed. Because the jitter is $\varepsilon Z$ with
$Z$ supported in a fixed unit disk, restrictions such as $|Z|<\kappa$ have
probability independent of $\varepsilon$.

On a regular triangular patch, move one generator by a vector of size $\delta$ and
keep the neighboring generator jitters within $\kappa\delta$. For each affected
Voronoi edge write $e'=e+v'-v$ and $u=e/|e|$. At every regular trivalent vertex
$\sum u=0$, so the first-order terms cancel when the affected edge lengths are
summed. The exact identity

$$
\Delta \ell=\sum_e\bigl(|e'|-u\cdot e'\bigr)
=\sum_e |e'|(1-\cos\theta_e)\ge0
$$

holds for the locally paired edges. A generator displacement along a triangular
grid vector produces a transverse component in at least one affected edge, giving
$\Delta\ell\ge c\delta^2$ at the regular patch. Uniform second-derivative bounds
make the same inequality hold when the neighboring jitters are bounded by
$\kappa\delta$, after choosing $\kappa$ small enough.

If all nonincident wall strips stay outside the endpoint disks and all affected
segments remain longer than twice the disk radius, the disk contribution to the
union area is fixed and the wall contribution changes by exactly the wall width
$0.08$ times $\Delta\ell$. The strict regular-geometry margins at edge length
$0.87738\ldots$ and disk radius $0.24$ make this condition stable for small
$\varepsilon$. Thus the local phase-patch difference at wave number zero is at
least $c\varepsilon^2$. Its support radius is uniformly bounded and its $L^1$ norm
is $O(\varepsilon)$, so
$|\widehat D(k)-\widehat D(0)|\le C|k|\varepsilon$. Consequently
$|\widehat D(k)|\ge c\varepsilon^2/2$ on $|k|<c_2\varepsilon$.

Conditional variance over the independent central jitter and the stationary
first-moment formula for the separated testing sites then give, for every Schwartz
test function $f$,

$$
\operatorname{Var}[(f*X)(0)]\ge
\frac{\lambda_{\rm test}}{(2\pi)^2}
\int |\widehat f(k)|^2\,\mathbb E_{\rm test}\operatorname{Var}_z[F_u(z,k)]\,dk.
$$

This implies the centered spectral-measure domination
$S(dk)\succeq c_1\varepsilon^4\mathbf 1_{\{|k|<c_2\varepsilon\}}dk$ once the local
patch event and the disjointness of its influence regions are proved. The
integrated lower mass in a fixed positive-radius ball is then $O(\varepsilon^6)$.
Because the lower bound is positive for every $\varepsilon>0$, it rules out an
exact stealth radius for each member of the family. This is a local conditional
variance lemma and does not rely on any finite FFT.

The lower-floor proof still has two details to record in a formal write-up. First,
“central jitter zero” must be replaced by two small balls in the normalized $Z$
variable, since a single exact displacement has probability zero. Second, the
conditional patch must include the finite set of neighboring jitter restrictions
and the event that no accepted filling site lies in the interior patch. Their
probabilities are uniform in $\varepsilon$ only after using the scaled law
$\varepsilon Z$ and the $O(L^{-1})$ boundary estimate.

### Overall status of the mosaic route

The mosaic gives a plausible and nearly complete local construction for positive
$(a,b)$ with $c=0$, vanishing integrated centered spectral mass as
$L\to\infty$, and no exact gap for each fixed positive $\varepsilon$ if the local
conditional-variance lemma is filled in. The no-Bragg claim is available from the
mixing factor and the ergodic diffraction theorem. The remaining genuine gap is the
single-realization tail statement for empirical $g_6$, together with a fully
written measurability/intensity proof for saturated acceptance and the local
wall-area lower-floor lemma. None of these can be replaced by the finite
Poisson--Voronoi diagnostics.


## Reproduction

From this directory run

    ~/.conda/envs/swift/bin/python -B grain_construction_audit.py | tee grain_construction_audit_output.json

The output includes the Boolean covariance samples, the independent-jitter Bragg
bound, the centroid/Delaunay mismatch, and two finite Poisson--Voronoi diagnostics.
Only the analytic covariance argument, the jitter diffraction formula, and the
finite-energy conditional-variance argument are infinite-volume statements.
