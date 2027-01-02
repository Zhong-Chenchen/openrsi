# PC-4657: Fixed-density basin heterogeneity in a 2-D random Lorentz gas

## Scope and claim

This is a partial result. In each fixed finite dimension d>=2, I give an argument for termination of every Poisson–Delaunay simplex chain, finite basins and explicit positive fixed-radius variance and state-versus-volume TV bounds. In the planar model the exact singleton-basin criterion and conditional probability also appear in Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342), which derives a two-term small-area tail. I give the conditional law of the number of adjacent direct predecessors. A separate six-point construction shows that the exterior environment can change basin area even with the same central geometry. The coupled two-particle LP remains a finite numerical diagnostic: continuous terminal families, near-contact nullity and singleton keys prevent identifying its key frequencies with basin volumes.

## All fixed dimensions: isolation and complete allocation

Let kappa_d be the unit-ball volume, X the unit-circumradius simplex volume under the X-weighted, origin-inside sphere-direction law, mu=E X, sigma^2=Var X>0, and M=(d+1)^((d+1)/2)/(d^(d/2)d!). With Z=rho kappa_d R^d and a_d=2^(d/2)-1, the root empty-shell event has probability exp(-a_d Z) and forces the basin to be the root simplex. For every fixed d>=2 and rho>0, and almost every R under the stable-root Palm law,

    Law(V | R) >= exp(-a_d Z) Law(R^d X),
    Var(log V | R) >= exp(-a_d Z) sigma^2/M^2,
    TV(P_R,Q_R) >= exp(-a_d Z) sigma^2/(M mu),

where Q_R is the V-size-biased version of P_R. The proof of the shape moments, the empty-shell bound, and the all-path termination and finite-basin statements is given in [general_dimensions.md](general_dimensions.md). The standard Gamma(d,1) radius law and volume-weighted spherical shape law are prior results, not claimed as new. The displayed lower bounds decay rapidly with dimension and do not establish any dimension-uniform separation or many-particle conclusion.

All forward simplex chains are almost surely finite, and every root has finitely many ancestors. Thus the basins allocate space up to null boundaries and lambda_stable E_state[V]=1. In d=2 the unconditional TV distances of the marked state laws and of their scalar basin-volume marginals are equal and strictly greater than 0.295, as certified below. This statement is distinct from the fixed-R bound above.

## Model and exact single-particle map

Let the torus be T_L^2=[0,L)^2, with a Poisson point process of obstacle centers at intensity rho. A point tracer at x has clearance

    R(x) = min_i d_T(x,p_i),       phi_hat = rho*pi*R^2/2.

For a periodic Delaunay triangle s, let c_s and R_s be its circumcenter and circumradius. It is stable exactly when c_s lies in the closed interior of s. The two-dimensional CALiPPSO map used here is

    s(x) -> c_s -> s(c_s) -> ...,

until a stable triangle is reached. The basin is the union of all Delaunay triangles whose graph path ends at the same stable triangle, which is Eq. (4) of Folena et al. in d=2. The program uses a 3 by 3 image tessellation, clips every triangle against T_L^2, and sums clipped areas; no random-start histogram is used to define the basin.

For terminal states b, the two measures are kept separate:

    mu_state(f) = (1/M) sum_b f_b,
    mu_vol(f)   = sum_b V_b f_b / sum_b V_b.

The first gives every jammed state equal weight. The second is the probability induced by a uniform initial position and deterministic ascent. They coincide only when all V_b are equal.

These are measures inside a fixed finite disorder sample. The theorem below uses the stationary infinite-plane Palm law of a typical stable state selected by intensity. That law does not in general equal first choosing disorder samples uniformly and then choosing a state uniformly in each sample.

The M=64, L=8, rho=1 reproduction uses twelve independent disorder seeds, each with 64 iid uniform obstacles, equivalently the Poisson process conditioned on that count. The clipped triangle areas sum to L^2 with maximum relative error 4.44e-16. At 100,000 independent uniform starts, the first two seeds have L1 frequency-versus-area errors 0.01785 and 0.01759, with maximum per-state absolute errors 0.00150 and 0.00141. In bands |R-sqrt(1/pi)| <= epsilon, the mean state-uniform and volume-weighted variances of log V are respectively (0.072464, 0.068478) for epsilon=0.04, (0.108817, 0.104118) for epsilon=0.08, and (0.146488, 0.134011) for epsilon=0.12. Each basin row also stores simplex count, directed depth, full-triangle shape factor q=A/(3 sqrt(3) R_s^2/4), simplex circumradius and path bottleneck. Pooled corr(log V,n_simplex) is 0.603, 0.536 and 0.519 for epsilon 0.04, 0.08 and 0.12; pooled corr(log V,mean q) is 0.211, 0.117 and 0.069, while per-disorder correlations are retained in bands.csv. These are descriptive diagnostics, not causal regressions. These values reproduce the finite two-dimensional heterogeneity mechanism and do not assert a thermodynamic limit.

## Exact singleton and adjacent-predecessor laws

Take a stable Delaunay triangle T with acute interior angles A,B,C, circumcenter O, circumradius R and unit-radius area X=2 sin A sin B sin C. For each edge, form its diameter disk and remove the root disk B(O,R); call the remaining open set a lune. Conditional on O, R and the three vertices under the stable-state Palm law, all other points outside the empty root disk are an independent Poisson process. Ignoring zero-probability equalities:

1. The basin of T is exactly T if and only if all three lunes are empty.
2. For each edge, its unique adjacent Delaunay triangle is a direct predecessor of T if and only if that edge's lune is nonempty. The three lune occupancies are independent; this assertion concerns adjacent predecessors, not all possible direct predecessors.

To prove sufficiency in (1), partition T into six triangles with vertices O, an edge midpoint M and one of that edge's endpoints p. At each vertex of such a small triangle p is among the nearest root vertices. For any other obstacle y, the difference |x-y|^2-|x-p|^2 is affine in x. It is strictly positive at O by the empty root circle, at M by the empty diameter disk, and at p because there are no coincident points; it is therefore positive throughout that small triangle. At each x in T some root vertex is strictly nearer than every outside obstacle. Thus no other Delaunay triangle can have a circumcenter in T, and there is no direct predecessor. Any longer path into T would have a last direct predecessor, so V=area(T).

For necessity and (2), consider the edge pq opposite A and its midpoint M. A point of its lune lies on the far side of pq: if its coordinate toward M is at most |OM|, membership in the diameter disk would place it inside the root disk. Along the segment O-to-M, p and q tie for the nearest root vertices. Any lune point is farther than them at O but closer than them at M. Before first contact every outside obstacle is strictly farther away than p and q. At first contact the circle is still empty in its interior, and almost surely exactly one outside point joins p and q on the circle. The third root vertex is strictly farther away on this open segment. The empty-circle criterion thus gives the unique Delaunay triangle across pq. Its circumcenter lies in T, making it a direct predecessor. Conversely, the third vertex of the adjacent triangle lies across pq and outside the empty root circle; equating its distance with that to p shows that the adjacent circumcenter lies on the pq bisector on the outward side of O. If it also lies in T, it must lie on O-to-M, and its third vertex is inside the diameter disk but outside the root disk. General position ensures strict inequalities and uniqueness almost surely. Other, nonadjacent triangles may also be direct predecessors; the proof makes no assumption excluding them.

With b=R sin A and |OM|=R cos A, the lune is a half diameter disk minus the corresponding root-circle cap. Its area is R^2 g(A), where

    g(A)=(pi/2) sin^2 A - A + sin A cos A,
    G=g(A)+g(B)+g(C)=pi cos A cos B cos C+X.

Each lune outside the root disk lies in the open angular sector spanned by its edge endpoints. These three sectors are disjoint, hence the Poisson counts in the lunes are independent. Therefore, conditional on R,A,B,C,

    P(V=area(T) | R,A,B,C) = exp(-rho R^2 G),
    E[t^N | R,A,B,C] = product_(angle=A,B,C)
       [ exp(-rho R^2 g(angle)) + (1-exp(-rho R^2 g(angle))) t ],

where N is the number of adjacent direct predecessors. This is the exact Poisson-binomial law. It does not give the number of nonadjacent direct predecessors.

The shape law before imposing the singleton event is X/I_1 on the acute domain, as derived below. Given R and the singleton event, the shape density is instead proportional to X exp(-rho R^2 G). Integrating over the Gamma(2,1) variable Z=rho*pi*R^2 yields the exact intensity-Palm singleton fraction

    P(V=area(T)) = E_shape [(1+G/pi)^(-2)] = 0.52616075435...,

where the last value is numerical angular quadrature. At Z=1, the corresponding shape-averaged probabilities for N=0,1,2,3 are approximately 0.680394, 0.278513, 0.0391994, 0.00189369. The formulas, radius conditioning and shape bias are exact; their printed decimals are numerical integrations.

The existing twelve finite periodic samples, each with exactly 64 iid obstacles, have 425 singleton basins among 777 counted states (0.54698); the equal-disorder mean is 0.54462. They are not independent infinite-Poisson observations. A singleton is detected by equality of total basin and root areas: counting clipped triangle pieces would undercount periodic roots crossing the box boundary. Independent conditional simulations at rho=R=1, 1,500 for each of two acute shapes, found zero mismatches in the lune/singleton and edge-predecessor equivalences. The same simulations found 429 nonadjacent direct predecessors, illustrating why the law above counts only adjacent predecessors. Full inputs, seed and outputs are in results/lune_singleton.json, results/lune_geometry_independent.json and results/lune_baseline_compare.json.

The empty-diameter-disk criterion is the standard Gabriel-edge/critical-edge condition. Folena et al. report single-simplex basin frequencies in Fig. 4. Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342) independently gives the exact equivalence between empty diameter disks and a singleton CALiPPSO basin, the lune area and its conditional probability. Kuang goes on to derive the small-basin tail. The bulk variance and TV bounds below use the singleton component in a different way; the source search is not an exhaustive priority proof.

## Closed-form log-area variance and improved bound

For the planar stable-state Palm law, write X=2 sin A sin B sin C and Z=rho*pi*R^2. The angle density is X/(3*pi/8), independent of Z. Put u=pi/2-A, v=pi/2-B, w=pi/2-C, so u+v+w=pi/2 and X=2 cos u cos v cos w. Direct integration gives

    E_shape[log X] = 0,
    C_log = Var_shape(log X) = pi^2/6 - 2 + 2 log 2 - 2(log 2)^2
          = 0.07032240013171420597... .

For an explicit derivation, X=sin(2u)cos^2(v)+sin(2v)cos^2(u). Let L(u)=log cos u, J(p)=integral_0^(pi/2) sin^p(t)dt and H(a,b)=integral_0^(pi/2) sin^a(t)cos^b(t)dt. All integrals below are over u,v>0, u+v<pi/2, with weight X:

    I = integral X = 3*pi/8,
    M1  = integral X L(u)      = J'(2)/2 - pi/16,
    M2  = integral X L(u)^2    = J''(2)/2 + J'(2)/2 + pi/16,
    M11 = integral X L(u)L(v)  = -J'(4) - 2 partial_a partial_b H(2,2).

The one-variable marginal weight is (pi/2-u)sin(2u)/2+cos^2(u); integration by parts gives M1 and M2. Integrating one log factor first and applying the beta integral gives M11. Substitution of the gamma-function expressions for J and H gives E log X=log 2+3M1/I=0 and the stated C_log. The beta derivatives are also checked symbolically in src/verify_log_area.py, independently of the angular quadrature.

Set mu=E X=pi/8+2/pi and b=1+pi/(6 sqrt(3)). Since cot A cot B+cot B cot C+cot C cot A=1, AM-GM gives cot A cot B cot C<=1/(3 sqrt(3)); hence G=X(1+(pi/2)cot A cot B cot C)<=bX. For almost every R, write Y=log(V/R^2), m=E[Y|R]. The root triangle belongs to its basin, so Y>=log X and m>=0. Singleton probability at fixed shape is exp(-ZG/pi)>=W=exp(-bZX/pi). W is decreasing in X; therefore E[W log X]<=E W E log X=0. Retaining the singleton contribution gives

    Var(log V | R) >= E[W (log X-m)^2] >= E[W (log X)^2].

Applying Jensen to the probability measure with density (log X)^2/C_log, and using x(log x)^2<=(x-1)^2 (put x=exp(2t) and use |sinh t|>=|t|), yields the exact all-density bound

    Var(log V | R) >= C_log exp(-a Z),
    a = b(53/48+1-2mu)/(pi C_log) = 0.26838309914458708... .

At Z=1 the right side is 0.05376954803247463... and is rigorously greater than 0.05376954. For rho=1 and radius bands centered at 1/sqrt(pi) of half-width 0.04, 0.08, 0.12, total variance and the Gamma(2,1) law give lower bounds greater than 0.05371008, 0.05353284 and 0.05324136, respectively. For a general positive-probability band, integrate C_log exp(-a z) against z exp(-z), divided by the Gamma mass of the band. The rounded enclosures are in results/log_area_certificate.json.

These variances are finite, rather than merely extended-real statements: mass transport gives E V=1/rho, so E[(log V)_+^2]<infinity; V>=R^2 X and the independent Gamma-radius and X-weighted angle laws give E[(log V)_-^2]<infinity. Thus the conditional moments are finite for almost every R by disintegration. In addition, given singleton and shape, (1+G/pi)Z is Gamma(2,1), independently of the tilted shape. Consequently

    Var(log V) >= (pi^2/6-1) E_shape[(1+G/pi)^(-2)]
               = 0.33933899512...  (numerical angular integration).

## Unconditional state versus uniform-start TV

Let P be the complete stable-state Palm law and Q the law reached by a spatially uniform starting point. Complete allocation and mass transport give dQ/dP=rho V in d=2. Since this density depends only on V, the same density holds for the scalar V marginals and the optimal TV event is {rho V<1}. Therefore

    TV(P,Q) = TV(P_V,Q_V) = E_P[(1-rho V)_+].

The argument extends to every fixed dimension with rho replaced by the stable-root intensity. In the plane, V>=R^2X, with equality on the singleton event. Integrating over Gamma(2,1) Z gives exact inequalities

    E_shape I(1+G/pi, X/pi) <= TV <= E_shape I(1, X/pi),
    I(a,h) = integral_0^(1/h) z exp(-az)(1-hz) dz
           = [1-2h/a+exp(-a/h)(1+2h/a)]/a^2.

The independently evaluated endpoints are approximately 0.297569398 and 0.432386281; they are numerical values of bounds, not certified decimal endpoints and not the exact TV. A strict lower bound above 0.295 follows by combining the retained interval certificate for the singleton-event difference with a new interval lower sum for its positive tail. Indeed, subtracting the signed singleton-event gap from the left-hand integral leaves

    E_shape[exp(-a/h)(1+2h/a)/a^2]
      >= E_shape[exp(-b-pi/X)(1+2X/(pi+bX))/(1+bX/pi)^2],
    a=1+G/pi, h=X/pi.

The prior independent midpoint/interval-derivative certificate gives the gap >0.2860959257669165. For the remaining shape expectation use t=pi-A-B, v=A-B, t=(pi/2)s, v=tw with 0<s,w<1, and X=sin(t)(cos(v)+cos(t)). The normalized measure is (2pi/3)sX ds dw. A 128-by-128 interval rectangle lower sum, taking zero on boxes touching X=0, certifies a contribution >0.0090740401484853; their sum is >0.2951699659 and hence TV>0.295. results/log_area_certificate.json encloses the lower-sum expression, not the unknown TV itself. The exact singleton event gap is numerically 0.286367165711 and remains separately useful as the older weaker certificate.

## Earlier all-density variance bound

The singleton law also strengthens the annulus bound below. Concavity of log sin and log cos on the acute domain gives both X<=3sqrt(3)/4 and cos A cos B cos C<=1/8, with equality at the equilateral shape. Thus

    G<=G_max=pi/8+3sqrt(3)/4=1.691737187...,
    Var(log V | R) >= C exp(-rho R^2 G_max),
    C=(16/27)[53/48-(pi/8+2/pi)^2]>0.02647.

The inequality holds for each rho>0 and almost every R>0 under the intensity-Palm law. Its proof must retain the shape tilt: writing L=log V and I for the singleton event,

    Var(L | R) = inf_m E[(L-m)^2 | R]
      >= inf_m E_shape[exp(-rho R^2 G) (log(R^2 X)-m)^2]
      >= exp(-rho R^2 G_max) Var_shape(log X)
      >= exp(-rho R^2 G_max) C.

For a positive-probability band B=[r_-,r_+] and z_±=rho*pi*r_±^2, total variance gives the same bound multiplied by the exact conditional Gamma average of exp[-(G_max/pi)Z]. For rho=1, bands around 1/sqrt(pi) of half-width 0.04, 0.08, 0.12 have bounds respectively above 0.01542, 0.01534, 0.01521; without a radius restriction the bound is C/(1+G_max/pi)^2 > 0.01118. These constants are outward-rounded in results/lune_singleton.json. They are lower bounds, not empirical estimates of the full variance.

## Annulus isolation: independent weaker bound and shape moments

Let the obstacles be a stationary Poisson process of intensity rho>0 in the plane. Take the Palm distribution of the point process of stable Delaunay circumcenters, i.e. a stable state chosen by spatial intensity. Write R for its empty-circle radius, T for its acute root triangle, V for its Delaunay-CALiPPSO basin area and X=area(T)/R^2. Then, for almost every R>0 under the natural regular conditional law,

    Var(log V | R) >= C exp(-rho*pi*R^2),
    C = (16/27) [53/48 - (pi/8 + 2/pi)^2]
      = 0.0264707338253596... > 0.02647.

This is a bound at exact radius, not an extrapolation from a histogram. The lower bound holds for every rho, with the usual almost-everywhere qualification for conditioning on a continuous random variable. It is restricted to the one-particle two-dimensional Delaunay map.

### Isolation lemma and conditional distribution

Let O and R be the root circumcenter and radius, and let p_i be its vertices. For x in T write x=sum_i lambda_i p_i with lambda_i>=0 and sum lambda_i=1. Since |p_i-O|=R,

    min_i |p_i-x|^2 <= sum_i lambda_i |p_i-x|^2
                       = R^2 - |x-O|^2.

If another Delaunay triangle has circumcenter x in T and circumradius s, its empty circle implies s <= min_i |p_i-x|. Each of its vertices y therefore obeys

    |y-O| <= |x-O| + sqrt(R^2-|x-O|^2) <= sqrt(2) R.

On the event I that the annulus R<|y-O|<=sqrt(2)R contains no other Poisson points, the only possible vertices of such a triangle are the three root vertices. Hence the root has no distinct direct predecessor; any path reaching it from a distinct triangle would have a last direct predecessor. Its basin is exactly T, so V=R^2 X on I. Boundary and degeneracy events have Poisson probability zero. This argument does not assume every infinite-graph path terminates.

Under the stable-state Palm law, fix O, R and the root angles. The empty root disk is already conditioned to contain no additional obstacle, while the exterior remains an independent Poisson process. Thus

    P(I | O,R,angles) = exp(-rho*pi*R^2),
    Law(V | R) >= exp(-rho*pi*R^2) Law(R^2 X | R)

as a subprobability-measure inequality. The isolation event is independent of the root angles given R. This also exposes a whole positive component of the basin-area distribution, not merely two selected volume values.

For the ordered Poisson triple, the change of variables p_i=O+R(cos theta_i,sin theta_i) has Jacobian 2 X R^3, as derived below and checked in results/angle_density.json. Slivnyak's formula and the empty disk give shape density proportional to X on the acute-angle domain, independently of R. If A,B,C are the triangle interior angles, then

    A,B,C in (0,pi/2),  A+B+C=pi,
    X=2 sin A sin B sin C,  0<X<=3 sqrt(3)/4,
    density(A,B) = X/I_1,
    D={(A,B): 0<A,B<pi/2, A+B>pi/2}.

The permutation and rotation factors in the triple count are constant and cancel in this normalized shape law. In addition Z=rho*pi*R^2 has Gamma(2,1) density z exp(-z), z>0.

### Exact shape constant

For k=1,2,3 set I_k=integral_D X^k dA dB. Substitute t=pi-(A+B), v=A-B and use symmetry in v. Because X=sin t (cos v+cos t) and dA dB=(1/2)dt dv,

    I_k = integral_0^(pi/2) sin(t)^k
          [integral_0^t (cos(v)+cos(t))^k dv] dt,
    I_1=3*pi/8,  I_2=3*pi^2/64+3/4,  I_3=53*pi/128.

For example, the three inner integrals are respectively t cos t+sin t; t cos^2 t+t/2+(5/2)sin t cos t; and t cos^3 t+(3/2)t cos t+(9/2)sin t cos^2 t-sin^3 t/3+sin t. Elementary integration gives the displayed values. Under the X-weighted shape law,

    E X=I_2/I_1=pi/8+2/pi,     E X^2=I_3/I_1=53/48.

For independent copies X,X', the mean value theorem gives |log X-log X'| >= |X-X'|/X_max. Therefore Var(log X) >= Var(X)/X_max^2=C. Conditioning on I and applying the conditional-variance inequality yields

    Var(log V | R) >= P(I | R) Var(log V | R,I)
                   = exp(-rho*pi*R^2) Var(log X)
                   >= exp(-rho*pi*R^2) C.

The analytic moment identities and decimals are checked using 60-digit outward-rounded arithmetic in src/shape_isolation.py. Independently, src/verify_shape_isolation.py directly integrates over (A,B) with SciPy and performs a seeded angular-rejection/Poisson-annulus simulation. The exact C_log above strengthens the earlier numerical estimate and the weaker C used here.

The moments needed for these variance identities are finite for almost every R. Indeed, the basins of distinct stable roots are disjoint even if some infinite paths do not terminate. Stationarity and mass transport imply that the Palm expected basin area is at most the reciprocal of the finite positive stable-root intensity. Since (log v)_+^2 <= v for v>0, the positive log part is square-integrable. Also V>=R^2 X, and the negative log of R^2 X has a finite second moment under the Gamma radius law and bounded X-weighted acute angle density. Disintegration gives the conditional statement almost everywhere.

### Finite bands and sampling measures

For any radius band B=[r_-,r_+] with positive Palm probability, the law of total variance gives

    Var(log V | R in B) >= C *
      [integral_(z_-)^(z_+) z exp(-2z) dz] /
      [integral_(z_-)^(z_+) z exp(-z) dz],
    z_-=rho*pi*r_-^2,  z_+=rho*pi*r_+^2.

For rho=1, evaluating the bound function at R=1/sqrt(pi), corresponding to the mode of Z rather than the mode of R, gives C/e > 0.00973. The radius-density mode is sqrt(3/(2*pi)) and has bound about 0.0059064. For bands around 1/sqrt(pi) with half-widths 0.04, 0.08, 0.12, the respective rigorous lower bounds exceed 0.00972, 0.00967, 0.00958. Unconditionally E exp(-Z)=1/4, giving Var(log V)>=C/4>0.00661. Interval-enclosed constants and band values are in results/shape_isolation.json; direct quadrature and seed 46570101 are in results/shape_isolation_independent.json.

These results count typical states by stationary intensity. The baseline table instead averages within each finite disorder sample. Uniform initial positions weight each finite-sample state by V; in the stationary allocated ensemble, conditioning on termination likewise gives the V-size-biased Palm law when normalized. The explicit nonzero variance shows that state counting and volume weighting cannot agree at the conditioned radius. It does not prove a many-body equiprobability statement.

### Exact singleton fraction for uniform initial positions

The stable-root intensity is lambda=rho. One direct normalization uses the ordered-triple Jacobian above: with I1=3pi/8, fixing one polar angle, choosing the cyclic ordering of the other two and changing to A,B gives

    integral_(acute ordered theta cube) X dtheta_1 dtheta_2 dtheta_3
       = (2pi)*2*4*I1 = 6pi^2,
    lambda = (rho^3/6) (2)(6pi^2)
             integral_0^infinity R^3 exp(-rho*pi*R^2) dR = rho.

This is the known critical-triangle intensity; it is included to fix the sampling normalization. By mass transport, singleton basins are disjoint and occupy the following fraction of the whole plane:

    P_uniform start(reaches a singleton basin)
      = lambda E_state[R^2 X exp(-rho R^2 G)]
      = (2/pi) E_shape[X (1+G/pi)^(-3)]
      = 0.239793588639...  (numerical angular quadrature).

The equality integrates Z=rho*pi*R^2 with Gamma(2,1) density z exp(-z), for which E[Z exp(-sZ)]=2/(1+s)^3. Its denominator is all space and the identity does not require a prior termination assumption; the all-dimensional proof in general_dimensions.md now establishes complete allocation. By contrast, a state-intensity Palm draw has singleton probability 0.52616075435.... Their difference bounds TV on the complete marked state space, but does not itself give the fixed-R TV bound below.

For the twelve recorded fixed-count periodic samples, summing the clipped areas of singleton basins and dividing by L^2=64 gives an equal-disorder mean uniform-start fraction 0.24574748. The equal-disorder mean state fraction is 0.54462301; pooling states instead gives 425/777=0.54697555. The per-sample values are in results/sampling_laws.json. Finite obstacle count, periodic boundaries and within-sample dependence prevent treating those 777 states as independent infinite-Poisson draws.

### A quantitative fixed-radius distinction between the two measures

For almost every R, let P_R be the state-Palm law of V and let Q_R be its V-size-biased law, representing a uniform start conditioned on reaching a root at radius R. The latter conditioning is on the terminating part only; the whole-space singleton probability above has no such denominator. Define

    mu=E_shape X=pi/8+2/pi,   Var_shape X=53/48-mu^2,
    M=3sqrt(3)/4,   K=(53/48-mu^2)/(M mu)=0.0334070359... > 0.03340.

Since E_state[V | R]>=R^2 mu, choose D={V<R^2 mu}. On D the integrand 1-V/E_state[V | R] is nonnegative. Retaining only singleton configurations with X<mu gives

    ||P_R-Q_R||_TV >= P_R(D)-Q_R(D)
      >= exp(-rho R^2 G_max) E_shape[(1-X/mu)_+]
      >= K exp(-rho R^2 G_max).

For the last inequality set h=E[(mu-X)_+]=E[(X-mu)_+]. Since X lies in [0,M], Var(X)<=mu h+(M-mu)h=M h. The displayed TV convention is the supremum over measurable events, not twice that quantity. In particular the lune-based bound function at rho*pi*R^2=1 is above 0.01949. Direct quadrature estimates the still stronger shape factor E[(1-X/mu)_+] as 0.0789911, but only the closed-form K is used as a rigorous numerical bound. The earlier weaker K>0.02108 remains recorded in results/sampling_laws.json; the strengthened interval calculation is in results/dimensions.json.

The prior work of Folena et al. already gives the Delaunay-basin representation, the stable-radius Gamma law, one-simplex examples and the numerical conditional-volume distribution. The increment here is the isolation lemma combined with the explicit all-density, exact-radius log-variance lower bound and its submeasure; it is not a new claim to the radius law or the empirical broadening in Fig. 4.

## A fixed-density geometric separation

Take a central equilateral triangle with

    P_0=(0,sqrt(3)a),  P_1=(-a,0),  P_2=(a,0),
    O=(0,a/sqrt(3)),  R_*=2a/sqrt(3),  A_0=sqrt(3)a^2.

Across its three edges place points at outward normal distance h. In particular, the point across the base is Q_0=(0,-h); the right and left points are

    Q_+=(a/2+sqrt(3)h/2, sqrt(3)a/2+h/2),
    Q_-=(-a/2-sqrt(3)h/2, sqrt(3)a/2+h/2).

For Q_0, the adjacent triangle has area A_q=a h and circumcenter c_q=(0,(a^2-h^2)/(2h)). For the open interval a/sqrt(3)<h<a, it is obtuse at Q_0, so its circumcenter is outside that triangle but inside the central triangle. The same holds for Q_+ and Q_-. At h=0.8a the six-point Delaunay enumeration gives exactly four empty circumcircles with centers in the central triangle: the central triangle and the three direct predecessors. The three predecessors all map to the central stable triangle, hence

    V_B >= A_0 + 3 a h,
    V_B/V_A >= 1 + sqrt(3) h/a = 2.385640646055102,
    log(V_B/V_A) >= 0.869467702967992.

At h=1.2a, the three neighboring triangles are acute and stable. The same enumeration gives exactly one empty circumcircle with center in the central triangle, the root itself, so the ideal six-point basin is V_A=A_0.

The finite enumeration is exhaustive under a local Poisson guard, rather than relying on the stability of the nearest neighbors alone. If an arbitrary Delaunay triangle has circumcenter x inside the central triangle, its circumradius r_s equals the distance from x to the nearest obstacle. The nearest central obstacle is at distance at most R_*. Writing x=sum_i lambda_i P_i with lambda_i>=0 and sum_i lambda_i=1 gives

    sum_i lambda_i |P_i-x|^2 = R_*^2 - |x-O|^2 <= R_*^2.

Therefore r_s <= R_* and every vertex y of that Delaunay triangle satisfies |y-O| <= |y-x|+|x-O| <= 2R_*. Clearing the disk B(O,2R_*) of all additional Poisson points, while retaining the six prescribed points, leaves only the six-point triples to check. I enumerate all 20 triples and require empty circumdisks for the root and all neighboring candidate triangles; a guard rectangle containing this finite union is used in the probability bound. The h=1.2 enumeration has one admissible center-in-root triple and the h=0.8 enumeration has four, exactly as above. For h=0.8, possible additional predecessors can only enlarge V_B, so the lower bound remains valid.

All inequalities used here are strict away from the reference boundaries (acute versus obtuse, empty-circle inequalities, and point-in-triangle tests). Let D_1,...,D_6 be disjoint placement discs of area A_D around the six reference points and let U be a guard rectangle containing B(O,2R_*) and all candidate circumdisks. The Poisson event with exactly one point in every D_i and no other point in U has probability

    P(E) = exp(-rho |U|) (rho A_D)^6 > 0.

For a=rho=1 and delta=1e-5, `src/interval_geometry.py` uses 50-digit outward-rounded interval arithmetic. It encloses each placement disc by a coordinate square, checks empty-circle and root-barycentric signs for every triple, verifies the guard, and bounds the two root areas and the three B predecessor areas. Both root radii lie in [1.15460947,1.15479162], and the interval lower bound for V_B/V_A exceeds 2.38; the proof uses the wider band |R-R_*|<0.001. The 500+500 eta=0.001 draws in data/motif_geom_corrected are empirical stress tests, not the interval proof.

The fixed-window probability p0=exp(-36)(pi delta^2)^6 is about 2.23e-73; it is not the conditional probability q_A or q_B of a Palm state. Tiling by 6-by-6 guards, the intensity of either marked event state is at least p0/36. From the triple Jacobian and A_unit<=2, the intensity of all Delaunay triangles is at most 8pi/3 at rho=1: indeed (1/6) integral rho^3 exp(-rho pi R^2) 2 A_unit R^3 dR dtheta is at most (rho^3/6) * (16pi^3) / (pi rho)^2. Thus the stable-state intensity in the band is at most 8pi/3, so q_A,q_B >= p0/(96pi), giving Var(log V | band)>3.9e-151. This is an intentionally conservative state-intensity bound; it is not a fixed-sample estimate.

## Exact-radius conditioning and the variance bound

The reference construction can be transferred from a finite radius band to a regular conditional statement. Parameterize an ordered obstacle triple on an empty circle by its center O, radius R and three ordered angles theta_1,theta_2,theta_3:

    p_i = O + R (cos(theta_i), sin(theta_i)).

The six-dimensional Jacobian is

    |J| = 2 A_unit(theta_1,theta_2,theta_3) R^3,

where A_unit is the area of the triangle formed by the three unit vectors. To see this directly, differentiate each p_i with respect to O_x, O_y, R and theta_i: its 2-by-6 block has an identity matrix in the first two columns, (cos theta_i,sin theta_i) in the R column, and R(-sin theta_i,cos theta_i) in its own angular column. Factoring R from each angular column and subtracting the first position block from the other two gives determinant magnitude R^3 times the oriented unit-triangle cross product, 2 A_unit R^3. A finite-difference audit in results/angle_density.json agrees to relative error 3.2e-10. Slivnyak's formula and the empty-disk probability give the stable Delaunay-triple intensity, up to the constant for ordering,

    rho^3 exp(-rho*pi R^2) 2 A_unit(theta) R^3
    times dO dR dtheta_1 dtheta_2 dtheta_3.

The stable (acute) condition is that all three cyclic angular gaps are less than pi. Consequently, at fixed R and center, the labelled angle density for an intensity-typical stable state is proportional to A_unit(theta) on that acute domain. The R marginal is proportional to R^3 exp(-rho*pi R^2), which is the d=2 Gamma law written in the R coordinate. The Poisson process outside the empty disk remains independent.

For the explicit exact-R bound, fix |R-R_*|<=delta/4 and take each of three labelled angles within t=delta/4 of the corresponding equilateral angle. Every root vertex then moves less than delta/4+(R_*+delta/4)t<delta, so the interval certificate applies. A_unit>=1 in this angular box: moving three unit vectors by at most t changes the equilateral area by at most 2sqrt(3)t+2t^2. Since A_unit<=1.3 on the entire angle cube, the conditional angular probability is at least (t/pi)^3/1.3 > 3.87e-19. The interval check confirms the three neighbor placement discs of radius delta lie outside the root empty circle; independently placing one point in each and clearing the rest of the exterior guard has probability at least exp(-36)(pi delta^2)^3 > 7.19e-45. Therefore q_A(R),q_B(R)>2.7e-63 uniformly in the window, for almost every R in the natural regular conditional distribution, and the independent-copy bound with log(2.38)>0.86 gives Var(log V | R)>5.3e-126. These conservative inequalities, including the correct Palm normalization, are checked in results/interval_geometry.json.

For a finite band B_epsilon, let q_A=P(E_A | B_epsilon) and q_B=P(E_B | B_epsilon). After shrinking the placement discs and h intervals, the basin intervals obey

    sup_{E_A cap B_epsilon} log V < inf_{E_B cap B_epsilon} log V,
    Delta_epsilon = inf_{E_B cap B_epsilon} log V
                    - sup_{E_A cap B_epsilon} log V > 0.

For two independent copies X and X' of log V conditioned on the band,

    Var(X) = (1/2) E[(X-X')^2] >= q_A q_B Delta_epsilon^2.

This is the correct lower bound. If one further conditions on E_A union E_B and writes p=q_B/(q_A+q_B), it becomes p(1-p) Delta_epsilon^2; for the full band the factor is q_A q_B, not p(1-p) by itself. The angle density above makes q_A and q_B strictly positive under exact-R conditioning as well as under any sufficiently small nonzero band.

The distinction between state-uniform and volume-weighted sampling is essential here. The geometric result proves unequal basin volumes among equally dense stable states. Uniform starts then reweight those states by V_b, while a uniformly counted Edwards-style state measure does not.

## Finite-n collective extension

The separate note [finite_n_extension.md](finite_n_extension.md) records an exact finite-n baseline. For a deliberately decoupled no-pair preparation map, the ordered basin is the Cartesian product of the single-particle basins and its volume is the product of their volumes. Conditional on one obstacle realization, the variance of the ordered n-particle log-volume under uniform state counting is therefore n times the single-particle variance, while the full ordered state-label total-variation discrepancy is at least the one-particle discrepancy. This rules out an explanation based on configuration-space dimension alone.

For the exact common-radius LP, use fixed lexicographic tie-breaking or another selector that retains its choice whenever that optimum remains feasible after adding constraints. If every selected no-pair update satisfies all mobile-mobile constraints, including periodic images, the coupled and no-pair trajectories coincide. A product basin contributes its product volume only under the additional hypothesis that the no-pair terminal map agrees there with the coordinatewise map. These conditions remain to be checked for the numerical diagnostic.

## Coupled collective comparison

For n mobile particles with common radius r, I used the same obstacle realization, starts, trust region and deterministic LP tolerances in two protocols. The coupled protocol includes both obstacle constraints |x_a-p_i|>=r and pair constraints |x_a-x_b|>=2r. At each step it solves the joint linear program in all 2n displacement coordinates and dr, using the tangent inequalities

    -n_ai dot dx_a + dr <= gap_ai,
    -n_ab dot (dx_a-dx_b) + 2 dr <= gap_ab,

and checks the exact periodic minimum gap after each update. The no-pair control removes only the second line. Active-contact singular values give the Gram-rank and nullity diagnostics.

The 12,000-start replay stores original full-precision terminals and separates feasibility within tolerance, stop reason, retries and the bounded-LP tolerance pass. An independently assembled nine-image HiGHS dual-simplex recheck found raw LP infeasibility for 3 and 8 no-pair terminals in the two samples; the other 11,989 raw LPs solved. Replacing negative constraint gaps by zero within the declared 5e-8 tolerance made all 12,000 LPs solvable with maximum increment 6.873e-14; 8,357 terminals had at least one clipped negative gap, and the preparation had 28+2 no-pair retries. This is a numerical test of a trust-bounded tangent LP, not an exact feasibility or mechanical-jamming certificate; the independent matrix assembly uses the same SciPy/HiGHS solver family.

Near-contact normal rank uses a 2e-5 gap and 1e-6 singular-value threshold. Nonzero nullity can include rattlers and continuous terminal families; four-decimal coordinate/contact hashes can split those families. Consequently the reported log-key-frequency variances (and 80--90% singleton rates) are not established basin-volume variances. Per-sample and per-protocol all-start, raw-pass, paired-pass, retry-free and full-rank sensitivity tables are in data/independent_lp_recheck_v1/key_frequency_sensitivity.csv; full-rank filtering changes the population and is not a bias correction. The earlier apparent broadening is not used to claim an effect of collective degrees of freedom on basin volumes.

A larger M=16 test with n=4 was deliberately retained as a failure of resolution: almost every discovered state occurred once, so its apparent zero variance is a sampling artifact. The analytic claims are the fixed-dimensional single-tracer isolation and allocation argument and the stated variance and TV bounds. The planar singleton law is also established in #19342. The collective question remains open beyond this finite diagnostic.

## Reproduction and files

From the PC-4657 directory, choose a Python executable through `PYTHON` or `PYTHON3`, or use `python3` from `PATH`. The package does not require a particular machine path:

    PYTHON=python3
    PYTHONPATH=src "$PYTHON" src/dimensions.py --out results/replay_dimensions.json
    PYTHONPATH=src "$PYTHON" src/verify_dimensions.py --reference results/replay_dimensions.json --out results/replay_dimensions_independent.json
    PYTHONPATH=src "$PYTHON" src/certify_marked_tv_taylor.py --out results/replay_marked_tv.json
    PYTHONPATH=src "$PYTHON" src/certify_log_area.py --gap results/replay_marked_tv.json --out results/replay_log_area_certificate.json
    PYTHONPATH=src "$PYTHON" src/verify_log_area.py --out results/replay_log_area_independent.json
    PYTHONPATH=src "$PYTHON" src/lune_singleton.py --out results/replay_lune.json
    PYTHONPATH=src "$PYTHON" src/verify_lune_geometry.py --trials 1500 --seed 46570202 --out results/replay_lune_geometry.json
    PYTHONPATH=src "$PYTHON" src/compare_lune_baseline.py --prediction results/replay_lune.json --out results/replay_lune_baseline.json
    PYTHONPATH=src "$PYTHON" src/compare_sampling_laws.py --out results/replay_sampling_laws.json
    PYTHONPATH=src "$PYTHON" src/verify_sampling_laws.py --reference results/replay_sampling_laws.json --out results/replay_sampling_independent.json
    PYTHONPATH=src "$PYTHON" src/shape_isolation.py --out results/replay_shape_isolation.json
    PYTHONPATH=src "$PYTHON" src/verify_shape_isolation.py --out results/replay_shape_independent.json
    PYTHONPATH=src "$PYTHON" src/run_baseline.py --M 64 --samples 12 --starts 100000 --validation-samples 2 --out data/replay_baseline
    PYTHONPATH=src "$PYTHON" src/interval_geometry.py --out results/replay_interval.json
    PYTHONPATH=src "$PYTHON" src/geometric_family.py --trials 500 --eta 0.001 --delta 1e-5 --out data/replay_motif
    PYTHONPATH=src "$PYTHON" src/run_multibody.py --M 9 --samples 2 --starts 3000 --n 2 --out data/replay_lp
    PYTHONPATH=src "$PYTHON" src/independent_lp_recheck.py --terminals data/replay_lp/terminal_records.npz --runs data/replay_lp/runs.csv --out data/replay_lp_recheck
    PYTHONPATH=src "$PYTHON" src/independent_verify.py --out results/independent_verify.json
    PYTHONPATH=src "$PYTHON" src/angle_density.py --out results/angle_density.json

The exact source audit and overlap boundary are in notes_literature.md and notes_official.md. Raw outputs, failures, seeds, parameters and metadata are under data/ and results/. The result tables are in results/results_tables.md. No checker exists for this expert-reviewed founding problem; check_output.txt is therefore a reproducibility harness transcript rather than an official verdict.

## Sources opened

- Folena et al., The geometry of jamming algorithms in the random Lorentz gas, arXiv:2410.05784, https://arxiv.org/abs/2410.05784; published full text https://pmc.ncbi.nlm.nih.gov/articles/PMC12625824/; DOI 10.1073/pnas.2422096122.
- Edelsbrunner, Nikitenko and Reitzner, Expected Sizes of Poisson–Delaunay Mosaics and Their Discrete Morse Functions, arXiv:1607.05915, https://arxiv.org/pdf/1607.05915.
- Gusakova and Thäle, The Volume of Simplices in High-Dimensional Poisson-Delaunay Tessellations, https://arxiv.org/pdf/1909.05589. This studies logarithmic volumes of typical and volume-weighted Delaunay simplices, not the basin of an acute stable root; no claim to its general simplex log-moment results is made.
- Suryadevara, Casiulis & Martiniani, The Basins of Attraction of Soft Sphere Packings Are Not Fractal, arXiv:2409.12113, https://arxiv.org/abs/2409.12113.
- David Aldous, Spatial Networks (2013), Gabriel graph and empty diameter disks, https://www.stat.berkeley.edu/~aldous/206-SNET/p1-73.pdf.
- Ondrej Draganov, Herbert Edelsbrunner, Sophie Rosenmeier and Morteza Saghafian, Expected length of the Euclidean minimum spanning tree and 1-norms of chromatic persistence diagrams in the plane, Section 1, https://pub.ista.ac.at/~edels/Papers/2026-06-EMSTlength.pdf.
- Physics Commons problem page, https://openrsi.foundation/openrsi-physics/commons/p/PC-004657/.
- Related opened records: #8158, https://github.com/OpenRSI-Foundation/physics-commons/issues/8158; #12744, https://github.com/OpenRSI-Foundation/physics-commons/issues/12744; #13998, https://github.com/OpenRSI-Foundation/physics-commons/issues/13998; #13999, https://github.com/OpenRSI-Foundation/physics-commons/issues/13999; #15481, https://github.com/OpenRSI-Foundation/physics-commons/issues/15481; #4166, https://github.com/OpenRSI-Foundation/physics-commons/issues/4166. These are cited only for overlap boundaries, not as PC-4657 solutions.

