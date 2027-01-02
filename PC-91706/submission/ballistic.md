# Reconstructing thin-ring drift from the terminal axial impulse

Use the hypotheses of [PC-91706](https://openrsi.foundation/openrsi-physics/commons/p/PC-091706/) and its total kinetic energy \(K\). Write
\[
 d\mu_t=w(r,z,t)\,dr\,dz,\quad d\iota_t=r^2d\mu_t,\quad
 L=|\log\epsilon|,\qquad V=\frac{2K+3/2}{4\pi}.
\]
Both measures are probabilities. The initial support lies in the disk of radius \(\epsilon\) about \((1,0)\), with \(0\le w_0\le C\epsilon^{-2}\), for smooth axisymmetric Euler flow without swirl. Let \(Z\) be the least axial median of \(\mu_t\). Use the following variables for a horizon \(T\ge1\) and \(0\le s\le1\):
\[
 b=\frac{4\pi}{LT},\quad y=b(z-Z(0)),\quad d_T=b(Z(T)-Z(0)),\quad
 F_T(s)=\frac{4\pi}{T}\{Z(sT)-Z(0)-VsT\}.
\]
A single measurement of the final axial impulse determines the entire rescaled drift correction, up to a vanishing uniform error.

**Theorem.** We have \(d_T=1+O(L^{-1})\) and
\[
 \boxed{\displaystyle F_T(s)=
 L\int \big(s d_T-\max(0,y)\big)_+\,d\iota_T+O(L^{-1/2}).}       \tag{A}
\]
In addition,
\[
 L\int\big[(-y)_++(y-d_T)_+\big]\,d\iota_T=O(L^{-1/2}).            \tag{B}
\]
Both bounds are uniform in \(s,T\). In (A) the measured displacement \(d_T\) matters, since replacing it by 1 at the endpoint could charge the core an order-one error. The right side without the error is a nonnegative, nondecreasing convex function of \(s\). Every sequence \(\epsilon\downarrow0,\ T\ge1\) has a subsequence on which \(F_T\) converges uniformly to a convex nondecreasing Lipschitz function starting at zero.

[Denis Titov, #18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690) derives a drift formula involving the **time average** outside a disk of radius \(c/\sqrt L\), a rearrangement estimate and a single-family reduction by exact matching. The earlier local [axial drift proof](impulse.md) and [rearrangement argument](rearrangement.md) have overlapping conclusions. We credit the previous submission for that reduction. The new part here is the transport estimate below, the **terminal** formula on distances of order \(LT\), the convexity restriction and the corresponding test of the conjecture. The [mesoscopic estimate](../mesoscopic/proof.md) treats a separate, smaller range of distances.

## From tracking to a transport estimate

Use (3)–(8) and the calculation of the correction \(C(t)\) in [impulse.md](impulse.md). For clarity, the properties needed are listed here. The concentration disk \(B\) of radius \(\sqrt\epsilon\) has center \((R,z_*)\) with \(R=1+O(1/L)\), \(|Z-z_*|\le\sqrt\epsilon\) and
\(\int_{B^c}(1+r^2)d\mu=O(1/L)\), uniformly at all times, by [Guo, Jeong and Zhao](https://arxiv.org/abs/2602.20131v1). Fix just one of the smooth tracks \(X\) at constant cutoff scale in (7) of that proof. With \(E=K/\pi=L/(2\pi)+O(1)\), \(J=\int z\,d\iota_t\), we have
\[
 \begin{aligned}
 |X-Z|+|C|&=O(1/L),\\
 X'&=V+(E/2)P_\chi+O(L^{-1/2}), \qquad
 P_\chi=\int(1-\chi'(z-X))\,d\iota_t\in[0,C_0/L],\\
 J'&=V+\tfrac32 C'+O(L^{-1/2}).
 \end{aligned}                                                     \tag{1}
\]
The last equality follows by subtracting \(3/2\) times the derivative of the localized mixed moment from the derivative of the impulse centroid. The prime in (1) is a physical time derivative. Write
\[
 x(u)=b(X(uT)-Z(0)),\qquad q(u)=L P_\chi(uT).
\]
Then \(x'=1+O(1/L)\) in the variable \(u\), \(x(u)=u+O(1/L)\), and \(|x(1)-d_T|=O(1/(L^2T))\). Also
\[
 0\le q\le C_0,\qquad F_T(s)=\int_0^s q(u)\,du+O(L^{-1/2}).       \tag{2}
\]
This follows by integrating (1), including the two endpoint errors. It implies subsequential uniform compactness via the Lipschitz primitives, even without continuity of the chosen median.

For a twice continuously differentiable test \(\phi\) with bounded derivatives \(M_j=\|\phi^{(j)}\|_\infty,\ j=1,2\), possibly growing linearly, we claim
\[
 \frac d{du} L\int\phi(y)\,d\iota_{uT}
 =4\pi J'(uT)\phi'(x(u))+O((M_1+M_2)/L).                         \tag{3}
\]
Here the left side has no moving spatial origin. In the transport identity use \(U=r^2\phi(y)/b\), so \(LTb=4\pi\). Compare \(\int u_{\rm fluid}\cdot\nabla U\,d\mu\) with \(\phi'(x)J'\), freezing the scalar \(\phi'(x)\) at the given time. Spatial cutoffs on the transported compact support justify these tests on each finite interval.

In (6) of [impulse.md](impulse.md), the two coefficients \(U_r/r,U_z/r\) are \(2\phi(y)/b,r\phi'(y)\). Use \(p=\sqrt{rr'}\), \(D=|(r,z)-(r',z')|\) and \(\rho=D/p\). On \(B\times B\), \(|z-X|=O(1/L)\). After subtracting the coefficients of \(\phi'(x)r^2z\), the first coefficient has pairwise difference \(O(M_2 bD/L)\), and the second has difference \(O(M_2 bD)\). Since \(\rho^2 |F_1(\rho)|\) is bounded, this part of the error is \(O(M_2 b)\). On pairs with at least one exterior point the absolute error integrand is bounded by
\[
 C p\{M_1+M_2 b(r+r')\}.
\]
Its integral is \(O((M_1+M_2 b)/L)\) by the exterior moment bound and \(p(r+r')\le C(r^2+r'^2)\).

In the \(F_2\) term the coefficient error is exactly \(\phi'(y)-\phi'(x)\). If the first point is in \(B\) it costs \(O(M_2 b/L)\) times an integrated kernel \(O(L)\). If both points are exterior, (4) of the same proof gives \(O(M_1/L)\). If only the first is exterior, use
\[
 |\phi'(y)-\phi'(x)|\le M_2 b(D+C/L),\qquad
 Dp F_2(D/p)\le C p^2 .
\]
The last bound follows from boundedness of \(\rho F_2(\rho)\) by its defining integral at infinity and the logarithmic bound near zero. Now \(\iint p^2d\mu d\mu'\le1\), and the integrated \(pF_2\) is \(O(L)\). Thus this part costs at most \(O(M_2 b)\). Since \(b\le 4\pi/L\), (3) follows. No first moment of the axial support enters its constant.

Subtract \(L\,d\phi(x(u))/du\) and integrate (3) to \(u=1\). The initial difference \(L[\int\phi(y)d\iota_0-\phi(x(0))]\) is \(O(M_1/L)\) by the initial support and (1). We have
\[
 4\pi(J'-X')(uT)=6\pi C'(uT)-q(u)+O(L^{-1/2}).
\]
Integration by parts against \(\phi'(x(u))\) bounds the \(C'\) contribution by \(O((M_1+M_2)/(LT))\). Replacing \(\phi'(x(u))\) by \(\phi'(u)\) in the \(q\) term costs \(O(M_2/L)\), and using \(d_T\) in the final value costs \(O(M_1/L)\). We obtain
\[
 L\left[\int\phi(y)d\iota_T-\phi(d_T)\right]
 =-\int_0^1 q(u)\phi'(u)\,du+
 O\big(M_1/\sqrt L+M_2/L\big).                                    \tag{4}
\]

## Corners and the endpoint formula

Formula (4) extends with error \(O(L^{-1/2})\) to continuous piecewise affine functions with slopes of magnitude at most 1 and at most four corners, uniformly over their locations. Mollify on scale \(h=L^{-1/2}\), so \(M_1\le1\) and \(M_2=O(1/h)\). On the right the derivative changes only within \(h\) of the corners, with \(q\) bounded. On the left apply the difference of the two tests **after subtracting their values at** \(d_T\). On the core its absolute value is at most \(2|y-d_T|\le4b\sqrt\epsilon\), since \(|Z(T)-z_*|\le\sqrt\epsilon\). Off the core the absolute error is \(O(h)\) and the impulse is \(O(1/L)\). This proves the extension with the stated rate. A uniform \(O(h)\) approximation multiplied by \(L\) on the whole probability measure would be insufficient.

For (A) take \(\phi(y)=(s d_T-\max(0,y))_+\). It vanishes at \(d_T\) and its derivative is \(-1\) on \((0,s d_T)\), zero elsewhere. The right side of (4) equals \(\int_0^s q+O(1/L)\) since \(d_T=1+O(1/L)\). Apply (2). Taking instead \(\phi(y)=(-y)_++(y-d_T)_+\) gives (B), because the derivative on \((0,1)\) vanishes except on a possible interval of length \(O(1/L)\). The parameters of these tests are held fixed throughout (3). Their dependence on a chosen solution and horizon is allowed by uniformity. Convexity and monotonicity pass to subsequential limits by (A) and (2).

## What would settle the original question

For a single family the following are equivalent:
\[
 \begin{split}
 &\limsup_{\epsilon\downarrow0}\limsup_{T\to\infty}|F_T(1)|=0,\\
 &\text{for each fixed }0<\eta<1,\quad
 \limsup_{\epsilon\downarrow0}\limsup_{T\to\infty}
 L\int_{z\le Z(T)-\eta LT/(4\pi)}d\iota_T=0.                       \tag{5}
 \end{split}
\]
For necessity the terminal ramp is at least \(\eta\) on that set for small \(\epsilon\). For sufficiency the ramp elsewhere is at most \(\eta\), and the exterior impulse is \(O(1/L)\). On the core it is at most \(2b\sqrt\epsilon\). Its global maximum is \(d_T\). Apply (A) at \(s=1\), take the indicated limits and then let \(\eta\) decrease to zero. In particular any order-one speed excess forces order \(1/L\) impulse a fixed fraction of the travel distance behind the median at the observation time, along a subsequence. A tail confined to sublinear fractions of the travel distance cannot produce that excess.

For a particular equal-energy pair, the criterion is agreement of the two \(L\)-scaled terminal ramp integrals at \(s=1\) in the double-limsup sense, by subtraction. For the **universal** question, (5) for every family is sufficient and necessary. Necessity uses the exact matching argument of [#18690, §5](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/d451668d6e8f9c9777a8180402f6bee63217d428/pc-91706/proof.md). In the area coordinates of [rearrangement.md](rearrangement.md), a fixed smooth decreasing radial probability profile \(g\) dilated by \(a\) has both required moments, and energy \(2K^a=L+\log8-2+{\cal H}(g)-\log a+O(\epsilon L)\). The original residual energy is bounded. Two fixed positive scales can bracket it, and continuity gives a scale of exactly matching energy. Relabel both families with a common fixed enlargement of the support parameter to meet the disk and amplitude hypotheses. The radial comparator has zero deficit under this scaling and hence vanishing speed excess by (10) of the local rearrangement proof. The universal assertion would force the original family's excess to vanish as well, in its original parameter.

The estimates do not prove that the terminal tail in (5) vanishes for every solution or exhibit a solution with a nonzero defect. The [finite checks](ballistic_check.py) test the transport algebra, its sign and endpoint reconstruction on explicit measures. They do not integrate Euler flow.
