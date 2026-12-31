# Defect proportion audit for positive b

This audit checks the proposed integer inequality

\[
\frac{(N-6)^2}{N}\geq \frac{6|N-6|-(N-6)}{35},
\qquad N\in\{3,4,\ldots\},
\]

and follows its consequences through the face and corner counting identities. It then uses the three-sector angle sum at every trivalent vertex to obtain a further, still elementary, improvement. The calculations use cyclic sector angles in radians. If b is instead computed from the smaller pairwise bond angles at a vertex that has a reflex sector, the conversion recorded in bpositive_notes.md is needed before applying this audit.

The reproducible exact-arithmetic script is [defect_bound_audit.py](defect_bound_audit.py). Its generated report is [defect_bound_audit_output.txt](defect_bound_audit_output.txt).

## Face and corner identities

Let N_F be the number of sides of a typical face and write d_F=N_F-6. For a stationary trivalent planar edge-to-edge tessellation with vertex intensity rho, the face intensity is rho/2, so a count-typical face has

\[
\mathbb E_{\rm face}N_F=6.
\]

At a corner of a face, let

\[
\delta=\alpha-\frac{2\pi}{3}
\]

be the cyclic sector-angle deviation. The corner RMS convention is

\[
\mathbb E_{\rm corner}\delta^2=b^2.
\]

There are six corners per face on average, hence

\[
\mathbb E_{\rm face}\sum_{j=1}^{N_F}\delta_{Fj}^2=6b^2.
\]

The simple-polygon angle sum gives the exact face charge

\[
\sum_{j=1}^{N_F}\delta_{Fj}=\frac{\pi}{3}(N_F-6)=\frac{\pi}{3}d_F.
\]

Cauchy--Schwarz on each face therefore gives

\[
6b^2\geq \frac{\pi^2}{9}\mathbb E_{\rm face}\frac{d_F^2}{N_F},
\qquad
\mathbb E_{\rm face}\frac{d_F^2}{N_F}\leq \frac{54b^2}{\pi^2}.
\tag{1}
\]

These identities use count-typical faces. Choosing the cell containing a uniformly sampled location would introduce area bias and is a different quantity.

## The proposed integer inequality

Put d=N-6.

For d=-k with k=1,2,3, the difference between the two sides is

\[
\frac{k^2}{6-k}-\frac{k}{5}
=\frac{6k(k-1)}{5(6-k)}\geq0.
\]

For d=0, both sides vanish. For d=k>=1, the difference is

\[
\frac{k^2}{6+k}-\frac{k}{7}
=\frac{6k(k-1)}{7(6+k)}\geq0.
\]

Thus the proposed inequality is true for every integer N>=3. Equality occurs exactly at N=5,6,7.

The script checks the exact fractions for N=3,...,10000 and reports no negative case.

Taking expectations and using E_face d_F=E_face N_F-6=0 gives

\[
\mathbb E_{\rm face}\frac{d_F^2}{N_F}
\geq \frac{6\mathbb E_{\rm face}|d_F|}{35}.
\tag{2}
\]

Since |d_F|>=1 on a nonhexagonal face, if

\[
p_{\ne6}=\mathbb P_{\rm face}(N_F\ne6),
\]

then (1) and (2) give

\[
p_{\ne6}\leq \mathbb E_{\rm face}|d_F|
\leq \frac{315}{\pi^2}b^2.
\tag{3}
\]

The earlier pointwise estimate d^2/N >= (1/7) 1_{d!=0} gives 378 b^2/pi^2. The proposed inequality improves that constant from 378 to 315, a factor 5/6. Numerically, the coefficients are

\[
\frac{378}{\pi^2}=38.2994074168,\qquad
\frac{315}{\pi^2}=31.9161728473.
\]

The corresponding values of b where these upper bounds first reach one are 0.1615860902 and 0.1770086932 radians.

The factor 6/35 in (2) cannot be increased using only the integer support and E d=0. A zero-mean defect-conditioned law supported on d=-1,+1 has equal weights and

\[
\frac12\left(\frac{1}{5}+\frac{1}{7}\right)=\frac{6}{35}.
\]

Equivalently, any affine pointwise lower bound d^2/N >= A|d|+Bd must satisfy A-B<=1/5 and A+B<=1/7, so A<=6/35. This rules out a stronger constant from E_face N=6 alone.

## Using the three-sector sum at a trivalent vertex

The local identity

\[
\delta_{v,1}+\delta_{v,2}+\delta_{v,3}=0
\tag{4}
\]

contains more information than the global relation E_face d=0. It can be used without assuming that all angles on a face are equal.

For face F, define

\[
s_F=\frac{d_F}{N_F},
\qquad
\bar\delta_F=\frac{\pi}{3}s_F,
\qquad
r_{Fv}=\delta_{Fv}-\bar\delta_F.
\]

The face charge fixes sum_{v in F} r_{Fv}=0. At a vertex with incident face sizes (N_1,N_2,N_3), put

\[
q=s_{N_1}+s_{N_2}+s_{N_3}.
\]

Equation (4) gives sum_i r_i=-(pi/3)q. Cauchy--Schwarz at this one vertex yields

\[
\sum_{i=1}^3r_i^2\geq\frac{\pi^2}{27}q^2.
\]

Summing the face decomposition and then converting intensities gives

\[
\frac{b^2}{\pi^2}
\geq \mathbb E_{\rm vertex}A,
\qquad
A=\sum_{i=1}^3\frac{s_{N_i}^2}{27}+\frac{q^2}{81}.
\tag{5}
\]

The same face-to-vertex counting identity gives

\[
p_{\ne6}=\mathbb E_{\rm vertex}P,
\qquad
P=2\sum_{i=1}^3\frac{\mathbf 1_{N_i\ne6}}{N_i}.
\tag{6}
\]

Finally,

\[
\mathbb E_{\rm vertex}q
=\frac12\mathbb E_{\rm face}d_F=0.
\tag{7}
\]

### Exact certificate

For every integer triple N_i>=3, the following rational inequality holds:

\[
A-\frac{43}{13230}P+\frac{17}{19845}q\geq0.
\tag{8}
\]

Taking expectations and using (7) in (5)--(6) gives the improved defect bound

\[
\boxed{
p_{\ne6}\leq \frac{13230}{43\pi^2}b^2
}
\tag{9}
\]

with

\[
\frac{13230}{43}=307.674418604651\ldots,
\qquad
\frac{13230}{43\pi^2}=31.1739362695\ldots.
\]

The value of b where (9) reaches one is 0.1791035435 radians.

Here is a short exact proof of (8). Define

\[
g(N)=\frac{s_N^2}{27}-\frac{43}{6615}\frac{\mathbf 1_{N\ne6}}{N}
      +\frac{17}{19845}s_N.
\]

Then the left side of (8) is

\[
\frac{q^2}{81}+g(N_1)+g(N_2)+g(N_3).
\]

For N!=6, direct simplification gives

\[
g(N)=\frac{752N^2-9051N+26460}{19845N^2}
=\frac{752(N-5)^2-1531(N-5)+5}{19845N^2}.
\tag{10}
\]

The numerator in (10) is positive for integer N<=5 and for N>=8. At the exceptional values,

\[
g(5)=\frac1{99225},\qquad g(6)=0,
\qquad g(7)=-\frac1{19845}.
\]

If no N_i equals seven, every g(N_i) is nonnegative. If exactly one equals seven, the only cases that can avoid a positive g(N_i) larger than 1/19845 reduce to (5,5,7), (5,6,7), and (6,6,7), whose exact certificate slacks are respectively 26/33075, 0, and 4/19845.

If exactly two equal seven, the only potentially tight cases are (5,7,7) and (6,7,7), with slacks 0 and 2/2205. For (7,7,7) the slack is 2/945. The remaining cases have a positive g(N_i) larger than the total possible negative contribution from the seven entries. This proves (8) for all integer triples.

The script independently checks (8) for every sorted triple with 3<=N_i<=80, and the sign argument above handles the unbounded tail.

The certificate has zero slack for (5,6,7), (5,7,7), and (6,6,6). In the relaxed distribution of local vertex types, weights 3/5 on (5,6,7) and 2/5 on (5,7,7) make E q=0 and attain the ratio 43/13230. This shows that the certificate is tight for the local integer relaxation. It does not assert that the extremal mixture is realized by a globally embedded tessellation. A stronger theorem would need additional global incidence, edge-length, or embedding information.

## Failed and limited routes

* Replacing d^2/N by a constant times the defect indicator gives at most 1/7, because N=7 has d^2/N=1/7. This is the old 378/pi^2 constant.
* Using E_face N=6 without the sign-aware affine term cannot distinguish the cheaper N=7 positive defect from the N=5 negative defect. The equal N=5,N=7 law saturates 6/35, so the proposed 315/pi^2 constant is the best result from that information alone.
* A naive use of (4) that claims a strictly positive residual for every nonhexagonal pattern is false. The regular trivalent tilings with vertex configurations (4,8,8) and (3,12,12) have exact regular-face means, satisfy the three-sector sum at every vertex, and attain zero residual in the face-mean decomposition. Their face defect fractions are one, with b^2/pi^2=1/72 and 1/18, respectively.
* The term q^2 by itself does not yield a defect-only bound because different incident face sizes can cancel q. The signed certificate (8) is needed to combine the cancellation with the nonnegative one-coordinate terms.
* No attempt here turns the defect fraction into a positive lower bound for the long-range g6 correlation. Sparse nonhexagonal faces can still carry phase changes over large distances, and the PC-1335 disorder condition contains a thermodynamic-limit requirement beyond this local counting result.

The final result is therefore a local geometric improvement for positive b under the cyclic sector-angle convention:

\[
p_{\ne6}\leq \frac{13230}{43\pi^2}b^2
<\frac{315}{\pi^2}b^2
<\frac{378}{\pi^2}b^2.
\]

It does not claim optimality over all planar incidence constraints or provide a PC-1335 construction.
