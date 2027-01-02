# PC-4657: fixed-dimensional Poisson Delaunay basins

This note proves a partial result for one tracer in every fixed finite
dimension d>=2. It complements the planar exact lune calculation in
solution.md. It does not prove anything about the collective many-particle
limit, or a lower bound uniform as d tends to infinity.

## Model, typical state, and theorem

Let Pi be a stationary Poisson point process of intensity rho>0 in R^d and
let kappa_d be the volume of the d-dimensional unit ball. The Delaunay
simplex map sends a point in a simplex to its circumcenter, then repeats in
the simplex containing that center. A stable root is a simplex whose
circumcenter is in its interior. For a root, let R be its empty-circle radius
and V its basin's d-volume. The state law P_R means the intensity-Palm law of
stable roots, regularly conditioned on R. Let Q_R be the V-size-biased law of
the same volume under this conditioning. The total-variation convention is
supremum over events.

For independent uniform directions U_0,...,U_d on the unit sphere, set
X=Vol_d(conv(U_0,...,U_d)), condition 0 to lie inside their simplex, and
weight the conditional law by X. Write mu_d=E[X], sigma_d^2=Var(X), and

    M_d = (d+1)^((d+1)/2)/(d^(d/2) d!),
    Z = rho kappa_d R^d,    a_d=2^(d/2)-1.

For every rho>0 and fixed finite d>=2, almost surely every forward simplex
chain terminates at a stable root and each basin has finitely many simplices.
For almost every R>0 in the natural Palm disintegration,

    Law(V | R) >= exp(-a_d Z) Law(R^d X)  [subprobability measures],
    Var(log V | R) >= exp(-a_d Z) sigma_d^2/M_d^2,
    TV(P_R,Q_R) >= exp(-a_d Z) sigma_d^2/(M_d mu_d).

The shape variance is strictly positive. The standard Palm radius and shape
factorization below is prior work, as are the spherical cone-moment identities;
the contribution asserted here is the basin isolation and resulting bounds,
and the complete-allocation argument. The numerical constants are consequences
of those known shape formulas. The bounds are for a single tracer and remain
partial for PC-4657.

## Palm normalization and a protected simplex

By Mecke's formula and the spherical Blaschke–Petkantschin change of
variables, the intensity of ordered obstacle (d+1)-tuples with circumcenter in
dO, radius in dR and vertex directions in du is proportional to

    rho^(d+1) exp(-rho kappa_d R^d) R^(d^2-1)
      * d! X(u) * indicator(0 in interior conv(u)) dO dR d sigma(u).

The 1/(d+1)! factor removes vertex labels. Consequently the radius separates
from the shape and Z has Gamma(d,1) density z^(d-1)e^(-z)/Gamma(d). The
exterior of the empty circumball is an independent Poisson process under the
conditional law. These are standard Poisson–Delaunay results; see
Edelsbrunner, Nikitenko and Reitzner, Theorem 1 and Eqs. (33)–(34),
https://arxiv.org/pdf/1607.05915, and the scope of issue #12744.

Let a root's vertices be p_i=O+Ru_i. For any x in its simplex, write
x=sum lambda_i p_i with lambda_i>=0 and sum lambda_i=1. Then

    min_i |p_i-x|^2 <= sum_i lambda_i |p_i-x|^2
                       = R^2-|x-O|^2.

If a Delaunay simplex has circumcenter x in the root, its circumball is
empty, its radius is at most the left-hand side's square root, and each of
its vertices y satisfies

    |y-O| <= |x-O|+sqrt(R^2-|x-O|^2) <= sqrt(2) R.

The entire candidate empty ball also lies inside B(O,sqrt(2)R). If the shell
R<|y-O|<=sqrt(2)R has no extra Poisson points, the only possible vertices of
an incoming simplex are the root vertices, so there is no distinct direct
predecessor. A path from any other simplex into the root would have a last
direct predecessor. Hence the basin is exactly the root simplex on this event.
The shell has volume kappa_d R^d(2^(d/2)-1), so the probability is exp(-a_d Z),
independent of the root shape. This proves the stated submeasure. Boundaries
and degeneracies are null events for the Poisson process.

## Variance, size bias, and shape constants

On the shell event log V=d log R+log X. By conditional variance, or by
minimizing the squared deviation over the full common submeasure,

    Var(log V | R) >= exp(-a_d Z) Var(log X)
                    >= exp(-a_d Z) Var(X)/M_d^2.

The second inequality follows from two independent copies and
|log x-log y|>=|x-y|/M_d. For the volume law, let m_R=E[V | R]>=R^d mu_d and
D={V<R^d mu_d}. Then 1-V/m_R is nonnegative on D, so retaining just isolated
simplexes gives

    TV(P_R,Q_R) >= exp(-a_d Z) E[(1-X/mu_d)_+].

Put h=E[(mu_d-X)_+]=E[(X-mu_d)_+]. Since X is in [0,M_d],

    Var(X) <= mu_d h+(M_d-mu_d)h=M_d h,

which proves the claimed TV coefficient. A regular simplex attains M_d: put
the unit vertices into columns of an augmented matrix with last row 1/sqrt(d).
Each column has norm sqrt((d+1)/d), while the determinant is d!X/sqrt(d).
Hadamard's inequality gives M_d; equality holds for regular vertices. A small
generic perturbation of one vertex remains well centered but changes the
volume, so the X-weighted stable shape law has sigma_d^2>0.

All needed log variances are finite for almost every R. After the allocation
proof below, mass transport gives E_state[V]=1/lambda_stable<infinity, and
(log V)_+^2<=V. Also V>=R^d X. Gamma(d,1) has a finite squared log moment,
and under X-weighted spherical shape measure X(log X)^2 is bounded near zero;
therefore the negative log part has a finite second moment. Disintegration
gives the almost-everywhere conditional statements.

At the mode Z=d-1, the lower-bound functions equal the corresponding shape
coefficient times exp[-a_d(d-1)]. The unconditional log-variance bound is
(sigma_d^2/M_d^2) 2^(-d^2/2), using E exp(-a_d Z)=(1+a_d)^(-d). These
explicit lower bounds shrink rapidly with d; they imply neither a
dimension-uniform separation nor a claim that the actual variance shrinks.

## Reproducible determinant moments

Let n=d+1, D_i=|det(U_0,...,omit U_i,...,U_d)| and S=sum_i D_i for iid
uniform sphere directions. The unique linear dependence has no zero
coefficient almost surely. Exactly two of the 2^n independent sign choices
put 0 inside the simplex, and then its volume is S/d!. Thus for j=1,2,

    E_state[X^j] = E[S^(j+1)] / ((d!)^j E[S]).

This sign-orbit reduction is also discussed in the opened literature; it is
not asserted as new. Define the projected-length moments and Gram products

    H(m,p)=Gamma((m+p)/2) Gamma(d/2)
            / [Gamma(m/2) Gamma((d+p)/2)],
    P(k,p)=product_(m=d-k+1)^d H(m,p),     P(0,p)=1.

Gram–Schmidt and the independence of orthogonal projection lengths give

    e_p=E[D_0^p]=P(d,p),                     p=1,2,3,
    e_11=E[D_0 D_1]=P(d-1,2) H(1,1)^2,
    e_21=E[D_0^2 D_1]=P(d-1,3) H(1,2) H(1,1),
    e_111=E[D_0 D_1 D_2]=P(d-2,3) H(2,2)^3 * 3/(4pi).

For e_111 the d-2 shared columns leave a two-dimensional orthogonal
complement. The three projected lengths appear squared and the independent
uniform directions contribute

    E|sin(alpha) sin(beta) sin(alpha-beta)|
      = (2/pi^2) integral_0^pi integral_0^alpha
           sin(alpha) sin(beta) sin(alpha-beta) d beta d alpha = 3/(4pi).

This agrees with Eqs. (62)–(67) of the cited paper: its 2-D cone areas
each include an extra factor 1/2. With s_k=E[S^k],

    s1=n e1,
    s2=n e2+n(n-1)e_11,
    s3=n e3+3n(n-1)e_21+n(n-1)(n-2)e_111,
    mu_d=s2/(d! s1),   E[X^2]=s3/((d!)^2 s1).

The stable-root intensity, obtained from the same Mecke normalization, is

    lambda_stable/rho = d^(d-1) kappa_d s1/[2^d(d+1)].

For d=2,3,4 this is respectively 1, 3pi^2/16, 128/27, agreeing with the
published critical-simplex intensities, including Eqs. (53) and (81) of
arXiv:1607.05915. The factors sigma_d^2/M_d^2 for d=2,3,4,5 are respectively
0.0264707338, 0.0341067996, 0.0285255816, 0.0195074739. The corresponding
sigma_d^2/(M_d mu_d) factors are 0.0334070359, 0.0571042075, 0.0657697848,
0.0636307087. All printed factors are numerical summaries of outward-rounded
72-digit intervals in results/dimensions.json.

The independently supplied 524,288-sample-per-dimension calculation is in
data/dimensions/parent_verify4657_dimension.py. Its original output and a
byte-identical replay were recorded in the research archive.
A separate seed and direct determinant/barycentric sampling in
src/verify_dimensions.py checks s1,s2,s3, all mixed moments, shape weighting,
the two geometric inequalities and the angular/Gamma integrals. Its largest
deviation is 2.124 block-jackknife standard errors. Simulations check the
formulas and finite geometric inequalities; they do not prove termination.

## Every forward chain terminates

Work on the probability-one general-position event. Choose any current
circumcenter x with radius r_x and let y be the circumcenter of the Delaunay
simplex containing x. If p_i are its vertices and x=sum lambda_i p_i, then

    r_x^2 <= sum lambda_i |p_i-x|^2 = r_y^2-|y-x|^2.

Thus r_y^2>=r_x^2+|y-x|^2; a nontrivial step strictly increases the radius.
For any obstacle p and 0<=t<=1, squared-distance interpolation gives

    |p-[(1-t)x+t y]|^2
      =(1-t)|p-x|^2+t|p-y|^2-t(1-t)|y-x|^2
      >=r_x^2+t^2|y-x|^2 >= r_x^2.

Hence the entire segment from x to y has clearance at least r_x.

First exclude a chain with unbounded radii. Choose L so that
q=exp(-rho L^d)<1/(3^d-1), and tile space by independent Poisson cubes of
side L. Once r_x>sqrt(d)L, every cube touched by the polygonal path contains
no obstacle: any two of its points are at distance at most sqrt(d)L. The
unbounded continuous tail therefore gives an unbounded connected component
of empty cubes under 3^d-1 adjacency. The number of length-n self-avoiding
paths from any fixed cube is at most (3^d-1)^n, and the probability of a
given such empty path is q^(n+1). The resulting geometric bound, followed by
a countable union over starting cubes, excludes all such components. Radii
unbounded force the centers spatially unbounded because their distance to
any fixed obstacle is at least the clearance.

Now fix an integer M and exclude an infinite chain with every radius <=M.
The sum of squared steps is at most M^2, so step lengths tend to zero. Tile
space into unit cubes. Mark a cube C if its coordinatewise enlargement by 1
contains two distinct Delaunay circumcenters of radii <=M and separation
<=delta. There are almost surely finitely many such centers in any bounded
region: their defining vertices all lie in its M-enlargement, which contains
finitely many Poisson points. Thus the mark probability p_M(delta) tends to
zero as delta decreases to zero. The event is determined by Poisson points
in a further M-enlargement, since every candidate circumball is contained
there; marks therefore have a fixed finite dependence range for each M.

Color unit cubes by coordinates modulo a sufficiently large fixed integer q
so that the determining regions of cubes of the same color are disjoint.
Every self-avoiding path of n marked cubes contains at least n/q^d cubes of
one color, whose marks are independent. Its probability is at most
p_M(delta)^(n/q^d). Choose delta<1 so small that

    (3^d-1) p_M(delta)^(1/q^d) < 1.

The same path count excludes every infinite marked component. An infinite
radius-bounded chain has distinct centers, is spatially unbounded by the
local finiteness just proved, and eventually has steps <=delta. Its successive
unit cubes are adjacent and marked, giving the excluded component. A
countable union over M excludes every bounded-radius infinite chain. The two
cases prove that all forward center chains terminate simultaneously; a
boundary starting point may use any adjacent simplex, and its resulting
center chain also terminates.

## Every reverse basin is finite and allocation is complete

For any target simplex T, not necessarily stable, the same barycentric
argument as in the isolation proof bounds every vertex of every direct
predecessor by sqrt(2)R_T from its circumcenter. This ball contains finitely
many Poisson points, so each simplex has finitely many direct predecessors.
If a root had infinitely many ancestors, König's lemma would give an
infinite reverse chain. Forward radii increase strictly toward the root, so
the reverse chain's radii are bounded by the root radius; the squared steps
sum to at most its radius squared. The bounded-chain marking argument above
then rules out this reverse chain. Hence every basin has finitely many
simplices.

The simplices cover R^d except for their boundaries, so their terminating
basins allocate Lebesgue-almost every point to exactly one stable root.
Stationary mass transport yields

    lambda_stable E_state[V] = 1.

In d=2 the singleton event is measurable on the full marked root/basin
space. The state-Palm and the uniform-start marked laws assign it probabilities
0.526160754350... and 0.239793588639... respectively, so their unconditional
marked-law total variation is at least their difference, approximately
0.286367165711. An independent outward-rounded midpoint/second-derivative
interval certificate gives the strict numerical lower bound >0.28609; see
results/marked_tv_taylor.json. Because dQ/dP=lambda_stable V, the marked-law
TV equals the scalar V marginal TV. The stronger planar certificate >0.295
and the conditional fixed-R bounds are explained separately in solution.md.

For a fully checkable expression for that event gap, put
G=pi cos A cos B cos C+X and average under the planar X-weighted shape law:

    Delta = E_shape[(1+G/pi)^(-2) - (2X/pi)(1+G/pi)^(-3)].

Set t=pi s/2 and v=t w for s,w in [0,1]. The symmetric half of the acute
angle domain has dA dB=dt dv, X=sin t (cos v+cos t), and
G=(pi/2) cos t (cos v-cos t)+X. Consequently

    Delta = (2/3) integral_[0,1]^2
      s X (pi+G-2X)/(1+G/pi)^3 ds dw.

The certificate partitions this square into 32^2 dyadic rectangles, evaluates
midpoints and pure second derivatives using 50-digit outward interval
arithmetic, and sums the bound

    |integral_box f - h^2 f(mid)|
      <= h^4 [sup_box |f_ss|+sup_box |f_ww|]/24.

Applying the one-dimensional midpoint remainder successively in each
coordinate proves the bound without needing a mixed-derivative term. The
stored enclosure [0.2860959257,0.2866819349] is deliberately rounded outwards;
the direct numerical quadrature is not used to establish its lower endpoint.
Independent high-precision point differentiation checks the implementation of
the interval derivatives in results/marked_tv_derivatives.json; the point
checks complement, and do not replace, the interval proof.

## Prior work and scope

Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342) establishes the planar singleton criterion and conditional law used in the companion note, and derives a small-basin expansion. Qian's [#18681](https://github.com/OpenRSI-Foundation/physics-commons/issues/18681) gives a product-basin collective-ascent counterexample and a count–geometry variance decomposition.

Folena et al., arXiv:2410.05784, Eq. (4), Fig. 4 and Appendices C/H, supply
the Delaunay/CALiPPSO map and the numerical basin geometry; #13999 studies a
different VA-edge cost-versus-density upper bound. Edelsbrunner, Nikitenko and
Reitzner, arXiv:1607.05915, Theorem 1, Eqs. (33), (34), (53), (62)–(67) and
(81), give standard Palm intensities and cone moments. #12744 discusses the
stable uniform-state shape law and sign flips. The present claims are limited
to the isolation consequences, explicit fixed-d variance/TV implications and
the all-path allocation argument. The companion note also derives the
adjacent-predecessor distribution using the planar singleton criterion and
conditional law that Kuang established in #19342.
The source audit is not an exhaustive priority search.
