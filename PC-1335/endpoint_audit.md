# Equality-endpoint audit for the shared-edge bound

This note independently checks the endpoint paragraph in
research/verification/PC-1335/geometry.md. The audit is restricted to the
shared-edge mark with vertex-mean or area-centroid cell centers. It does not
silently extend the endpoint argument to arbitrary assigned progenitor points.
One sign statement in that extension is checked explicitly below.

## Verdict

The endpoint exclusion is valid under the hypotheses stated in geometry.md.
At

\[
a^2=\frac{192456}{802009},\qquad
w=\frac{11}{2},\qquad L=\frac{1+w}{4}=\frac{13}{8},
\]

the rational lower bound is exactly zero, but equality would force an
impossible six-side fraction. Therefore

\[
\mathbb E_{\rm face}\operatorname{Re}(\overline U\psi_F)>0
\]

also at the endpoint. The strictness is a count-Palm statement for typical
faces. It uses that the centers are strictly inside each convex cell, so the
normal separation across a shared edge is H>0.

The independent replay is in endpoint_audit_check.py, with output in
endpoint_audit_output.txt.

## Exact endpoint arithmetic

Writing

\[
q(a)=1-\frac{BL a^2}{1+La^2}
     =\frac{1-L(B-1)a^2}{1+La^2},
\qquad B=\frac{85750}{24057},
\]

gives

\[
L(B-1)=\frac{802009}{192456},
\qquad
a^2=\frac{1}{L(B-1)}=\frac{192456}{802009}.
\]

The numerator of q is zero and its denominator is positive. The script
reproduces

    threshold=0.489864656728951
    q_at_threshold=0

This establishes only a nonnegative lower bound. Strict positivity comes from
the equality conditions below.

## Equality conditions in the bound

Let Q=H^2+w X^2, y=X^2/(H^2+X^2), and let M denote the projected mean
E_face Re(conj(U) psi_F). The proof has the chain

\[
M\ge 1-B+B\,\mathbb E\!\left[\frac{H^2}{Q}\right]
\ge 1-B+\frac{B}{1+La^2}=q(a).
\]

If M=0 at the endpoint, every nonnegative gap in this chain has zero
expectation.

1. The moment step is

   \[
   \mathbb E[m^2+L(V+t^2)]
   =\mu^2+\mathbb E[(m-\mu)^2]+L\mathbb E[V+t^2]
   \le \mu^2+L\mathbb E[(m-\mu)^2+V+t^2]
   \le \mu^2(1+La^2).
   \]

   Since L>1, equality forces m=mu for a typical face, together with
   saturation of the side-length variance bound. This is the only part of the
   equality argument that uses the coefficient increase from 1 to L.

2. The two-incidence square inequality has the exact gap

   \[
   2\bigl(|A_F|^2+|A_G|^2\bigr)-|A_F+A_G|^2=|A_F-A_G|^2,
   \quad
   A_F=(h_F,\sqrt w\,x_F),\; A_G=(h_G,\sqrt w\,x_G).
   \]

   Equality therefore gives h_F=h_G and x_F=x_G for incidence-almost every
   shared edge. The endpoint proof only needs the first equality.

   With m=mu, the local identity 〈h〉=sqrt(3) m/2 gives, for a typical
   face,

   \[
   \frac16\sum_{j=1}^6 H_j
   =2\langle h\rangle=\sqrt3\,\mu.
   \]

3. Cauchy-Schwarz equality gives one global constant k>0 with Q=kH. Since
   H>0, this is a genuine pointwise relation. The angular residual in the
   proof is

   \[
   R(y)=wB-2(3-4y)^2(1+(w-1)y)
       =\frac{(29-27y)(108y-11)^2}{2187}.
   \]

   The angular inequality has an additional factor y, so equality occurs only
   at y=0 or y=11/108 on [0,1]. The root 29/27 is outside the interval.

   Solving Q=kH for the normal separation gives

   \[
   H=k\frac{1-y}{1+(w-1)y}.
   \]

   Thus the two allowed levels are k at y=0 and

   \[
   H=k\frac{1-11/108}{1+(9/2)(11/108)}=k\frac{194}{315}
   \]

   at y=11/108.

4. At the second root,

   \[
   \cos(6\theta)=1-2y(3-4y)^2=-\frac{7267}{19683}.
   \]

   If p_0 is the fraction of the six sides of a face having y=0, zero
   projected mean would require

   \[
   p_0+(1-p_0)\left(-\frac{7267}{19683}\right)=0,
   \qquad
   p_0=\frac{7267}{26950}.
   \]

   The fixed within-face mean of H, the global constant k, and the two
   possible H levels force the same p_0 in every typical face. A six-sided
   face has p_0=n_0/6 with integer n_0. The exact value

   \[
   \frac{7267}{26950},\qquad 6p_0=\frac{21801}{13475},
   \]

   is not any n_0/6. The script enumerates all seven six-side counts and finds
   no zero face mean. Hence the assumption M=0 is impossible.

The phrase “typical face” here is important. It means the face-count Palm law
used throughout the proof. The contradiction does not rely on area-weighting a
cell containing a uniformly sampled location.

### Sign wording for assigned progenitor points

There is one wording defect immediately after the assigned-progenitor
subsection in geometry.md. The sentence “H>0 since the assigned points are
distinct” is false for arbitrary assigned points. Distinct points need not lie
inside their cells. For example, with opposite inward normals

\[
n_F=(0,1),\quad n_G=(0,-1),\quad C_F=(0,-1),\quad C_G=(0,2),
\]

the points are distinct but h_F=-1, h_G=-2, and H=-3.

This does not create an endpoint counterexample under the rest of the equality
chain. Distinctness gives Q>0. Cauchy-Schwarz equality, together with
E[H]=sqrt(3) mu>0, gives

\[
H=\frac{\mathbb E[H]}{\mathbb E[Q]}Q=kQ>0.
\]

The six-side contradiction can therefore be repaired for the assigned-point
extension by replacing the quoted sentence with this implication. Without that
repair, the stated reason for H>0 is unsupported. The independent script
records the signed example and the Cauchy repair.

## Face/edge counting and the pairing factor

With vertex intensity one and three faces at each vertex, six-sided face
counting gives

\[
6\lambda_f=3\lambda_v=3,
\qquad \lambda_f=\frac12.
\]

The edge intensity is lambda_e=3/2, and each edge contributes two face-side
incidences, so

\[
6\lambda_f=2\lambda_e=3.
\]

For every integrable edge mark z_e,

\[
\frac{\text{sum over all face-side incidences of }z_e}{6\lambda_f}
=\frac{2\,\text{sum over edges of }z_e}{2\lambda_e}
=\frac{\text{sum over edges of }z_e}{\lambda_e}.
\]

Thus a uniformly selected side of a count-typical face has the ordinary
typical-edge mark law. Selecting an oriented adjacent pair gives two
orientations per edge, and the opposite face-side involution gives the same
marginal law for F and G. Consequently the factor four in

\[
\mathbb E|A_F+A_G|^2\le 2\mathbb E(|A_F|^2+|A_G|^2)=4\mathbb E|A_F|^2
\]

is the correct ordinary counting factor. The finite counting replay in the
script gives 6 face sides = 2 edge sides and identical edge, face-side, and
ordered-pair averages for both a length mark and its square.

## Global random rotations

Under a global rotation by phi,

\[
U\mapsto e^{6i\phi}U,\qquad
\psi_F\mapsto e^{6i\phi}\psi_F.
\]

Therefore conj(U) psi_F is unchanged. The pair mark
psi_x conj(psi_y) is also unchanged. A uniform global rotation can make the
unprojected mean E psi_F vanish, but it cannot change the projected mean used
in the endpoint proof or the pair correlation used in the radial obstruction.
The replay uses twelve equally spaced rotation phases and reports a vanishing
raw mean, invariant projected mark, and invariant pair product.

## Scope boundary

The strict endpoint argument applies directly to the shared-edge neighbor rule
with vertex means or area centroids under the planar, convex, six-sided
hypotheses in geometry.md. The assigned-progenitor extension permits signed
normal components, so its endpoint paragraph needs the Cauchy repair above
before it can invoke the same six-side contradiction. The argument also remains
conditional on the stated center and neighbor convention for the problem.
