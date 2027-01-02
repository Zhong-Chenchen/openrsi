# Initial data that force equal long-time median speeds

This strengthens the [drift law](impulse.md) by controlling its exterior impulse using only the initial profile. In particular it gives a positive answer to PC-91706 for a class of energy-matched pairs with distinct smooth core shapes. No support-confinement or symmetry assumption at positive times enters this result.

## Criterion

Use the coordinates and density
\[
 u=\frac{r^2-1}{2\epsilon},\quad v=\frac{z}{\epsilon},\quad
 f_t(u,v)=\frac{\epsilon^2 w(r,z,t)}r,\quad d\mu=f_t\,du\,dv ,
\]
extending by zero off the coordinate half-plane. Define
\[
 {\cal H}(f)=\iint \log\frac1{|U-U'|}\,f(U)f(U')\,dU\,dU',\qquad
 {\cal D}_\epsilon={\cal H}(f_0^*)-{\cal H}(f_0),
\]
where the star is symmetric decreasing rearrangement about the origin in the plane. The deficit is nonnegative and uniformly bounded for the initial data in the question.

**Theorem.** For any fixed \(a>0\), uniformly over all times,
\[
 \frac{L}{2}\int_{|z-Z(t)|>a}(r^2+3)\,d\mu
       \le {\cal D}_\epsilon+O_a(1/L).                              \tag{9}
\]
Consequently the long-time median drift of a single ring satisfies, uniformly for \(T\ge1\),
\[
 -O_a(L^{-1/2})\le
 \frac{Z(T)-Z(0)}T-\frac K{2\pi}-\frac{3}{8\pi}
 \le \frac{{\cal D}_\epsilon}{2\pi}+O_a(L^{-1/2}).                 \tag{10}
\]
In particular two families of equal energy satisfy the double-limsup conclusion in the question if **both initial deficits tend to zero**. For arbitrary pairs their double limsup is bounded by \(\limsup_{\epsilon\downarrow0}\max_i{\cal D}^{(i)}_\epsilon/(2\pi)\). This estimate leaves open the case of general nonvanishing deficits.

## Proof

The continuity equation and three-dimensional incompressibility transport \(w/r\) and preserve \(r\,dr\,dz\). Indeed \(\partial_r(ru_r)+\partial_z(ru_z)=0\). Since \(du\,dv=r\,dr\,dz/\epsilon^2\), all \(f_t\) are equimeasurable, have mass one and are uniformly bounded. The initial disk maps into \(|U|\le2\). The same support-radius bound holds for \(f_0^*\). The logarithmic singularity is locally integrable. Applying the Riesz rearrangement inequality with \(k(U)=[\log(5/|U|)]_+\) gives
\[
 \iint k(U-U')f_t(U)f_t(U')\,dU\,dU'
 \le {\cal H}(f_0^*)+\log 5 .                                    \tag{11}
\]
The kernel is nonnegative, radial decreasing and integrable. For \(t=0\) its truncation is inactive on all pairs of points in the initial support. Subtracting \(\log5\) proves the asserted sign of \({\cal D}_\epsilon\). Uniform boundedness of both energies follows from the support, mass and density bounds. For the precise rearrangement theorem see Almut Burchard, [A short course on rearrangement inequalities](https://www.math.toronto.edu/almut/rearrange.pdf), Theorem 2.10.

Set \(c=\log 8-2\). By Lemma 2.1 of [Guo, Jeong and Zhao](https://arxiv.org/abs/2602.20131v1), \(F(s^2)=\log(1/s)+c+O(s^2(1+|\log s|))\) at zero. Within the initial support \(p=1+O(\epsilon)\) and
\[
 |U-U'|^2=\epsilon^{-2}\left[\frac{(r+r')^2}{4}d_r^2+d_z^2\right].
\]
The error in replacing \(\log(\epsilon/|d|)\) by \(\log(1/|U-U'|)\) is therefore \(O(\epsilon)\), even at arbitrarily small nonzero separations. The initial energy is
\[
 2\pi E=L+c+{\cal H}(f_0)+O(\epsilon L).                            \tag{12}
\]

Use the notation \(B,T_0,R,p,d,d\nu\) and estimates (3)–(4) of [the drift proof](impulse.md). At time \(t\), extract the leading term globally,
\[
 2\pi E=(L+c)m^2+\iint p[F(s^2)-L-c]\,d\nu,\qquad
 m=\int\sqrt r\,d\mu.                                              \tag{13}
\]
Bound the residual as follows.

* On \(B\times B\), \(p=R+O(\sqrt\epsilon)\) and the bracket equals \(\log(1/|U-U'|)+O(1/L)\), uniformly off the diagonal. Replacing \(p\) by \(R\) in the integral costs \(O(\sqrt\epsilon(1+L))\). In fact the positive part of the logarithm has bounded integral by the density bound, and the negative part on this ball is \(O(1+L)\). For the signed logarithm on the core use the upper bound \(k-\log5\), apply (11) to the nonnegative kernel on the full plane, and use \(\mu(B)=1-O(1/L)\). Thus the entire core residual is at most \({\cal H}(f_0^*)+O(1/L)\). In this last upper estimate \(R=1+O(1/L)\) multiplies a uniformly bounded upper bound.
* On pairs with at least one exterior point in \(T_0\), the **positive part** of the residual has integral \(O(1/L)\). Indeed
\[
 [F(s^2)-L-c]_+\le C+\log_+p+\log_+(\epsilon/|d|).
\]
  After multiplication by \(p\) the integrals are bounded using (3) and the local density estimate in (4), putting the exterior point first by symmetry.
* Write \(F_a=\{|z-Z(t)|>a\}\subseteq T_0\). On \(F_a\times B\) the distance is at least \(a/2\) for small \(\epsilon\). There \(F(s^2)\le C_a+\log_+p\), so the full residual on these pairs and their reverses is at most
\[
 -2L\int_{F_a}\sqrt r\,d\mu+O_a(1/L).
\]
  Here \(\int_B\sqrt r\,d\mu=1+O(1/L)\), and \(\int_{F_a}\sqrt r\,d\mu=O(1/L)\). Use the preceding positive-part bound on all remaining pairs outside the core.

It remains to recover the impulse cost at large radii. The two conserved moments give the exact identity
\[
 4(1-m)=\int(r^2+3-4\sqrt r)\,d\mu,\qquad
 r^2+3-4\sqrt r=(\sqrt r-1)^2(r+2\sqrt r+3)\ge0 .
\]
By (3), \(m=1+O(1/L)\). Therefore
\[
 (L+c)(1-m^2)=\frac L2\int(r^2+3-4\sqrt r)\,d\mu+O(1/L).
\]
Restrict this nonnegative integrand to \(F_a\) and add the far-pair loss \(2L\int_{F_a}\sqrt r\,d\mu\). Subtracting (12) from the resulting upper bound on (13) proves (9). Now combine \(P_a\le 2{\cal D}_\epsilon/L+O_a(L^{-2})\) with (1) and \(E=L/(2\pi)+O(1)\) to obtain (10). For two solutions the two defects are nonnegative up to the vanishing errors, so taking the maximum suffices.

## Admissible pairs beyond translations

Take any two smooth nonnegative radial nonincreasing unit-mass functions supported on the unit disk, positive in its interior, whose shapes are different even after dilation. For example take normalized \(\exp[-j/(1-|U|^2)]\) in the disk for \(j=1,2\), extended by zero. Let \(f_{j,b}(U)=b^{-2}f_j(U/b)\) with \(0<b<1/2\) and prescribe \(w(r,z,0)=r f_{j,b}(u,v)/\epsilon^2\). Then \(M_0=1\) and \(M_2=1+2\epsilon\int u f_{j,b}=1\) exactly. For sufficiently small \(\epsilon\), the physical supports lie inside the required disk since the inverse coordinate change is \(\epsilon(1+O(\epsilon))\)-Lipschitz there. For \(b\) in a fixed compact subinterval of \((0,1/2)\) the density constant is uniform. Each deficit is exactly zero.

For fixed \(j\) the initial energy is continuous in \(b\), by dominated convergence after substituting \(U=bY\) and using an integrable logarithmic majorant on any such subinterval. Formula (12) is uniform on it, with \({\cal H}(f_{j,b})={\cal H}(f_j)-\log b\). Choose a fixed \(H_0>\max_j{\cal H}(f_j)+\log 4\). The radii \(b_j^0=\exp({\cal H}(f_j)-H_0)\) lie in \((0,1/4)\). At \(b_j^0/2\) and \(2b_j^0\) the limiting residuals bracket \(H_0\) by a margin \(\log 2\). For each sufficiently small \(\epsilon\) there are therefore radii in these same intervals with
\[
 2\pi E_1=2\pi E_2=L+c+H_0
\]
**exactly**, by the intermediate value theorem. The two profiles are distinct and are not related by axial translation. The conclusion is a same-speed theorem for actual initial data, even when the evolving cores are not assumed to be steady states.

The argument also permits initial densities converging in \(L^1\) to a fixed radial nonincreasing shape, with the same support and uniform amplitude bounds. Rearrangement contracts \(L^1\) distance by the layer-cake formula and nesting of centered balls. The logarithmic energy is continuous under this convergence since convolution with the absolute logarithm on bounded sets is bounded uniformly for these densities. For two such densities \(f,g\), the logarithmic potential is uniformly bounded on the common support, so \(|{\cal H}(f)-{\cal H}(g)|\le C\|f-g\|_1\), and the same estimate applies to their rearrangements. Thus the deficit tends to zero in that case as well.
