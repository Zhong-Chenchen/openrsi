# Geometric certificate: independent correction

This note supersedes the earlier explicit numbers in this file and in the first
version of the new JSON certificate. The reference six-point geometry is sound,
but the first attempt at a numerical variance lower bound contained two errors:
the bound on perturbations of a triangle area missed a factor of two, and a
probability for a fixed spatial window was used as though it were already a Palm
probability for a uniformly counted stable state. The claimed constants 93 and
200 for a Lipschitz estimate were also not supported by a complete derivation.
Do not use those constants or the old values 3.759e-146 and 3.734e-98.

## Corrected area bounds

For reference edges u=p1-p0 and v=p2-p0 and independent vertex displacements
of norm at most delta, the changes in both edges have norm at most 2 delta. Thus

    |A'-A| <= delta*(|u|+|v|) + 2*delta^2.

At a=1, h_B=4/5, delta=1e-5, this gives

    A_root in [1.7320108073688771, 1.7320908077688773],
    A_predecessor >= 0.7999671935515251,
    V_B/V_A >= 2.3855056383249376,
    Delta_log >= 0.8694111095532635.

For the radius, use R=abc/(4A) and side lengths in [2-2delta,2+2delta]. This
proves R in [1.1546392323253192,1.1547618479577055]. The band about R*=2/sqrt(3)
with epsilon=6.131057845384977e-5 contains both events. The nominal ratio
2.385640646055102 and delta-log 0.8694677029679917 concern the reference
configurations only. The lower bounds above apply to the whole perturbation set,
provided the geometric classification certified next is used.

## Explicit interval classification

The following 40-decimal interval computation is an independent check using
mpmath 1.3.0 interval operations, not Qhull or random perturbations. It encloses
an entire Cartesian box of half-width 1e-5 around each of the 12 point
coordinates; that box contains the six Euclidean placement discs. It evaluates
all 20 triples for both h=4/5 and h=6/5. For each triple it computes the
circumcenter, the barycentric coordinates relative to the perturbed root, and
for each other point the signed power |p-c|^2-r^2. A strictly negative power
certifies a nonempty circumdisk; strictly positive power for all three other
points certifies an empty one. A strictly negative root barycentric coordinate
certifies that the center is outside the root; three positive coordinates certify
it is inside.

    from itertools import combinations
    from mpmath import iv
    iv.dps=40
    s=iv.sqrt(iv.mpf(3)); z=iv.mpf(0); one=iv.mpf(1)
    d=iv.mpf(['-0.00001','0.00001']); half=one/2
    cross=lambda u,v:u[0]*v[1]-u[1]*v[0]
    sub=lambda a,b:(a[0]-b[0],a[1]-b[1])
    dot=lambda u,v:u[0]*v[0]+u[1]*v[1]
    def center(p):
        u=sub(p[1],p[0]); v=sub(p[2],p[0])
        D=2*cross(u,v); q=dot(u,u); r=dot(v,v)
        return (p[0][0]+(q*v[1]-r*u[1])/D,
                p[0][1]+(u[0]*r-v[0]*q)/D)
    def bary(c,p):
        D=cross(sub(p[1],p[0]),sub(p[2],p[0]))
        return [cross(sub(p[1],c),sub(p[2],c))/D,
                cross(sub(p[2],c),sub(p[0],c))/D,
                cross(sub(p[0],c),sub(p[1],c))/D]
    for hs in ['0.8','1.2']:
        h=iv.mpf(hs)
        refs=[(z,s),(-one,z),(one,z),(z,-h),
              (half+s*h*half,s*half+h*half),
              (-half-s*h*half,s*half+h*half)]
        p=[(x+d,y+d) for x,y in refs]
        candidates=[]; nonempty=0; ambiguous=0
        for t in combinations(range(6),3):
            pp=[p[i] for i in t]; c=center(pp)
            r2=dot(sub(c,pp[0]),sub(c,pp[0]))
            b=bary(c,p[:3])
            power=[dot(sub(p[j],c),sub(p[j],c))-r2
                   for j in range(6) if j not in t]
            empty=all(q>0 for q in power)
            nonempty_t=any(q<0 for q in power)
            inside=all(q>0 for q in b)
            outside=any(q<0 for q in b)
            if not (empty or nonempty_t) or not (inside or outside):
                ambiguous+=1
            if nonempty_t: nonempty+=1
            if empty and inside: candidates.append(t)
        assert ambiguous==0 and nonempty==16
        assert candidates==([(0,1,2),(0,1,5),(0,2,4),(1,2,3)]
                            if hs=='0.8' else [(0,1,2)])
        for t in candidates:
            pp=[p[i] for i in t]; c=center(pp)
            r=iv.sqrt(dot(sub(c,pp[0]),sub(c,pp[0])))
            assert c[0]-r>-3 and c[0]+r<3
            assert c[1]-r>-2.5 and c[1]+r<3.5
            if hs=='0.8' and t!=(0,1,2):
                assert bary(c,pp)[2]<0
        pp=p[:3]; c=center(pp)
        r=iv.sqrt(dot(sub(c,pp[0]),sub(c,pp[0])))
        assert all(q>0 for q in bary(c,pp))
        assert c[0]-2*r>-3 and c[0]+2*r<3
        assert c[1]-2*r>-2.5 and c[1]+2*r<3.5
        print(hs, candidates, 'nonempty',nonempty,'ambiguous',ambiguous)

Actual output:

    0.8 [(0, 1, 2), (0, 1, 5), (0, 2, 4), (1, 2, 3)] nonempty 16 ambiguous 0
    1.2 [(0, 1, 2)] nonempty 16 ambiguous 0

For the B neighbors, the largest upper endpoint of their third barycentric
coordinate relative to the neighbor triangle is -0.280994; for the root all
three barycentric coordinates exceed 0.33322. All four relevant circumdisks and
the entire perturbed B(O,2R) disk lie strictly inside [-3,3] x [-2.5,3.5].
The argument using barycentric weighted squared distances then excludes every
possible direct predecessor with a vertex outside B(O,2R); hence the interval
classification is exhaustive, including distant obstacles. Note that this
certificate is only for a=1 and delta=1e-5. The motif and guard scale with a;
the independent scale audit covers a=0.5, 1 and 2. The interval certificate
remains restricted to a=1 rather than being claimed for every scale.

## Finite-band Palm normalization

Let E_A and E_B be the two six-disc events in the area-36 guard U. For rho=1,

    p0 = exp(-36)*(pi*delta^2)^6 = 2.22996418324737e-73.

This is the probability for a fixed spatial guard, not the conditional
probability of a typical stable state. Translate U by the 6-by-6 lattice. Each
E_A (respectively E_B) cell contains at least one distinct stable root with
its radius in the band and with log V in the low (respectively high) interval.
The mean number per unit area is therefore at least p0/36 for each class.

For a plane homogeneous PPP, Mecke's three-point formula and the transformation
p_i=O+R u(theta_i) bound the intensity of ALL Delaunay triangles by

    rho^3/6 * integral_0^infinity 2 R^3 exp(-rho*pi*R^2) dR
      * integral_[0,2pi)^3 A_unit(theta) dtheta
      <= pi*sqrt(3)*rho.

This uses A_unit <= 3 sqrt(3)/4. It is intentionally looser than the exact
Delaunay intensity 2 rho. The intensity of stable states in any radius band is
no larger, hence under the uniformly counted typical stable-state law

    q_A,q_B >= p0/(36*pi*sqrt(3)*rho) >= 1.13e-75  (rho=1).

The independent-copy identity gives the conservative valid finite-band bound

    Var_state(log V | band) >= q_A*q_B*Delta_log^2 >= 9.6e-151.

If the conditional variance is infinite the lower bound is interpreted in the
extended sense; a first-moment mass-transport argument gives finite basin area
for the typical stable state almost surely. No direct identification q_A=p0 is
made. Volume-weighted sampling requires its own normalizer and is not this Palm
law.

## Explicit exact-radius Palm bound

The same construction gives a uniform positive bound for the natural regular
conditional typical-state law for almost every R in [R*-2e-6,R*+2e-6]. Set
gamma=1e-6 and take each ordered central angle in a gamma interval around
(pi/2, 7pi/6, 11pi/6), relative to the fixed circumcenter O. Each central vertex
then differs from its reference location by less than

    2e-6 + (R*+2e-6)*gamma < delta.

The acute condition holds throughout. The angle density is proportional to
A_unit, and its normalizer is at most (2pi)^3*(3sqrt(3)/4). The entire angle box
has area factor at least 3sqrt(3)/4 - 2sqrt(3)gamma - 2gamma^2, giving

    P(angle box | R, stable) >=
       [1-(2sqrt(3)gamma+2gamma^2)/(3sqrt(3)/4)]*(gamma/pi)^3
       >= 3.22e-20.

The three prescribed neighbor discs of radius delta/2 lie outside the empty
central disk for every R and theta in this box. Under the conditional exterior
PPP, asking for one point in each neighbor disc and no additional points in
U outside the central disk has probability at least

    exp(-36*rho)*(rho*pi*(delta/2)^2)^3 >= 1.12e-46  (rho=1).

Both A and B therefore have conditional probabilities at least 3.60e-66, and
with Delta_log>=0.869 one obtains

    Var_state(log V | R) >= 9.7e-132

for the natural conditional version and almost every R in that interval. The
bound is deliberately tiny, uniform on this interval, and specific to the
uniformly counted Poisson stable state at rho=1. The root triangle angles and
outside PPP are conditional variables, so no fixed-window probability is
silently identified with a Palm probability.

The first erroneous source certificate has now been replaced by the independently
implemented src/interval_geometry.py. The motif(a,h) centroid correction and
scale audit are valid. The older eta=1e-3 Monte Carlo perturbations remain
empirical checks, not the interval certificate.


## Independent audit of the second exact-R certificate

The second implementation uses the stronger but still conservative choices
gamma=delta/4=2.5e-6 and |R-R*|<=delta/4. The root-vertex displacement from
reference is at most delta/4+(R*+delta/4)*gamma < 0.539 delta. The angular
box has A_unit>1; using the normalizer upper bound 1.3*(2pi)^3 gives

    P(angle box | stable,R) >= (gamma/pi)^3 / 1.3
                              = 3.87638635014417e-19.

The three prescribed neighbor discs may each have radius delta: each disc is
contained in the coordinate square certified above and remains strictly outside
the central empty disk. The conditional exterior Poisson probability is at least

    exp(-36)*(pi*delta^2)^3 = 7.19197666408042e-45.

Thus q_A,q_B >= 2.78788801711967e-63, and the outward-rounded conservative
claims q_A,q_B>2.7e-63 and Var_state(log V | R)>5.3e-126 follow from the
certified ratio V_B/V_A>2.38. This holds for the natural regular conditional
state-uniform Poisson law at rho=1 for almost every R in the stated interval.
The interval routine also uses the safe global intensity upper bound 8pi/3 for
its finite-band Palm normalization. Both improvements are independent of the
fixed-window-versus-Palm error in the earlier attempt.

## Later all-density isolation improvement

The all-radius theorem in submission/solution.md supersedes these very small
variance bounds as the main result, while the six-point certificates still
isolate the effect of changing the surroundings at nearly fixed root shape.
The key new geometric inequality bounds every possible predecessor vertex by
sqrt(2)R rather than 2R. An empty annulus is then sufficient for a single-root
basin, with exact conditional probability exp(-rho*pi*R^2). On that event the
Palm angular density is proportional to root area; its first three area moments
give the explicit constant C>0.02647. Results and independent checks are in
results/shape_isolation.json and results/shape_isolation_independent.json.
