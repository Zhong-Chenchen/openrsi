# A uniform drift law and an exterior-impulse criterion for thin Euler rings

Write \(d\mu=w(r,z,t)\,dr\,dz\), \(L=|\log\epsilon|\), \(E=K/\pi\), and \(V=E/2+3/(8\pi)\). Here \(K\) is **total kinetic energy** in the question. All assertions below use its normalization \(M_0=M_2=1\) and its initial support and density hypotheses. Put
\[
 J(t)=\int r^2z\,d\mu,\qquad
 P_a(t)=\int_{|z-Z(t)|>a}r^2\,d\mu,\qquad
 \overline P_a(T)=T^{-1}\int_0^T P_a(t)\,dt .
\]
Thus \(J\) is the axial centroid of the probability measure \(r^2d\mu\). \(Z\) denotes the specified lower median of \(d\mu\).

**Theorem.** For each fixed \(a>0\), uniformly for \(T\ge1\) and sufficiently small \(\epsilon\),
\[
 \frac{J(T)-J(0)}T=V+O_a(L^{-1/2}),\qquad
 \frac{Z(T)-Z(0)}T=V+\frac E2\,\overline P_a(T)+O_a(L^{-1/2}).       \tag{1}
\]
Constants may depend on the common initial upper bound. In particular the impulse centroids of any energy-matched pair have vanishing double-limsup speed difference. The median has a universal one-sided lower bound \(V-o(1)\) for its long-time drift. The matching upper bound holds if the exterior impulse is \(o(1/L)\) in long-time average. No convergence of either drift is assumed.

For an energy-matched pair the double limsup in PC-91706 equals
\[
 \frac1{4\pi}\limsup_{\epsilon\downarrow0}
 L\,\limsup_{T\to\infty}|\overline P_a^{(1)}(T)-\overline P_a^{(2)}(T)|.        \tag{2}
\]
In particular the vanishing of this last quantity is **necessary and sufficient**. The available \(O(1/L)\) tail bound does not suffice. The theorem does not assert that the two exterior impulses match to that accuracy. The centroid is a different observable from the median. The proof of the second formula of (1) is independent of the centroid formula.

## Input and kernel conventions

Use Guo, Jeong and Zhao, [Global dynamics of a single vortex ring](https://arxiv.org/abs/2602.20131v1), (1.3), (1.4), Theorem 1.1, (2.1)–(2.2), Lemma 2.1 and Section 4, Problem 1. For clarity the kernel signs below follow directly by taking the cross product of the source azimuthal unit vector with the displacement to a target of azimuth zero. This avoids any ambiguity in conventions for perpendicular vectors or scaled distances. Set \(x=(r,z)\), \(y=(r',z')\), \(p=\sqrt{rr'}\), \(d=x-y=(d_r,d_z)\), \(s=|d|/p\). With \(b=1-\cos\alpha\), integrate over \(0\le\alpha\le\pi\):
\[
 F(s^2)=\int\frac{\cos\alpha\,d\alpha}{\sqrt{s^2+2b}},\quad
 F_1(s)=\int\frac{\cos\alpha\,d\alpha}{(s^2+2b)^{3/2}},\quad
 F_2(s)=\int\frac{b\,d\alpha}{(s^2+2b)^{3/2}}.
\]
The three-dimensional angular integral for the velocity has numerators \(r'd_z\cos\alpha\) and \(r'(r'-r\cos\alpha)\), and denominator \((|d|^2+2rr'b)^{3/2}\). Thus
\[
 u(x)=\frac1{2\pi}\int\left[\frac{F_1(s)}{rp}(d_z,-d_r)
                 +\frac{p}{r^2}F_2(s)(0,1)\right]d\mu(y).
\]
For the Newtonian vector potential of the vorticity the azimuthal component at \(x\) is \(\int r' F(s^2)/(2\pi p)\,d\mu(y)\). Integrating its dot product with vorticity and dividing by two gives
\[
 K=\pi E,\qquad E=\frac1{2\pi}\iint p F(s^2)\,d\mu(x)d\mu(y).
\]
The factor of \(1/2\) in the speed \(E/2\) is essential.

Here are the kernel estimates used below, with some details for the constants. Integration by parts gives
\[
 F(s^2)=\int\frac{\sin^2\alpha\,d\alpha}{(s^2+2b)^{3/2}},
 \qquad 2F_2(s)-F(s^2)=\int\frac{b^2\,d\alpha}{(s^2+2b)^{3/2}} .
\]
The last integral is between zero and its value 1 at \(s=0\), and differs from 1 by \(O(s^2(1+|\log s|))\) for \(0<s<1\). Indeed \(b\asymp\alpha^2\), so the difference is bounded by a constant times the integral of \(\alpha\min(1,s^2/\alpha^2)\). Also \(|s^2 F_1|\le C\) and \(s^2F_1=1+O(s^2(1+|\log s|))\) at zero, by Lemma 2.1 or comparison with \(\int_0^\infty s^2(s^2+\alpha^2)^{-3/2}d\alpha=1\). Finally \(F(s^2)=\log(1/s)+O(1)\) at zero and \(0\le F(s^2)\le C(1+\log_+(1/s))\) globally.

At time zero \(r=1+O(\epsilon)\), the pair distances are at most \(2\epsilon\), and the integral of \(\log_+(\epsilon/|x-y|)\) against \(d\mu(y)\) is bounded uniformly by the density bound. Hence \(E=L/(2\pi)+O(1)\). The transported quantity \(w/r\) is bounded by \(C\epsilon^{-2}\) for all times. All hypotheses of GJZ Theorem 1.1 hold, including the initial axial moment bound. For each time choose its concentration center \((R,b_0)\) and call the ball of radius \(\sqrt\epsilon\) there \(B\), with complement \(T_0\). We have uniformly in time
\[
 R=1+O(L^{-1}),\qquad \int_{T_0}(1+r^2)d\mu=O(L^{-1}),\qquad
 |Z-b_0|\le\sqrt\epsilon.                                           \tag{3}
\]
The mass in B exceeds one half for sufficiently small epsilon. Therefore every median, including both endpoints of any median interval, lies in the axial projection of B. No differentiability or tracking of this center will be used. For each finite time interval, the continuous flow map sends the initial compact support to a compact set, so spatial cutoffs can justify the moment differentiations below.

## Three estimates for the logarithmic kernel

Use \(d\nu=d\mu(x)d\mu(y)\), \(W=p(1+\log_+(p/|d|))\), and \(\delta=L^{-1/2}\). Then
\[
 \int_{T_0\times H} W\,d\nu=O(1),\quad
 \int_{T_0\times T_0} W\,d\nu=O(L^{-1}),\quad
 \int_{T_0\times B,\ |d|>\delta/4} W\,d\nu=O((1+\log L)/L).          \tag{4}
\]
For the first two use
\(\log_+(p/|d|)\le L+\log_+ p+\log_+(\epsilon/|d|)\).
The first two terms after multiplication by \(p\) are bounded by \(Lp+Cp^2\). For the last term the transported bound gives, for fixed \(x\),
\[
 \int_{|d|<\epsilon}p\log(\epsilon/|d|)\,d\mu(y)
 \le C\epsilon^{-2}\sqrt r(r+\epsilon)^{3/2}
     \int_{|h|<\epsilon}\log(\epsilon/|h|)\,dh\le C(1+r^2).
\]
For the third estimate use \(1+\log_+(4p/\delta)\le C(1+\log L+\log_+p)\). Now apply (3) and the two unit moments. This proves (4).

In particular, suppose \(h\) is uniformly bounded, \(h=h_*+O(\sqrt\epsilon)\) on \(B\), and \(h=h_*+O(\delta)\) within distance \(\delta/4\) of \(B\). Splitting the integral by (4), including \(B\times H\) where \(\iint W=O(L)\), gives
\[
 \frac1{2\pi}\iint h(x)p F_2(s)\,d\nu
   =h_*\left(\frac E2+\frac1{4\pi}\right)+O(\delta).               \tag{5}
\]
Indeed on \(B\times B\), \(p=1+O(1/L)\) and \(2F_2-F=1+O(\epsilon L)\). On its complement \(2F_2-F\) is bounded and the integral of \(p\) is \(O(1/L)\). Formula (5) also holds for \(h\equiv 1\). To spell out the error, split the ordered pairs into four regions: \(B\times B\), \(B\times T_0\), \((T_0\times B)\cap\{|d|\le\delta/4\}\), and the remaining part of \(T_0\times H\). The error from replacing \(h\) by \(h_*\) is respectively \(O(\sqrt\epsilon L)\), \(O(\sqrt\epsilon)\), \(O(\delta)\), and \(O((1+\log L)/L+1/L)\). The last region includes \(T_0\times T_0\), controlled by the second estimate in (4). For the unweighted kernel, replacing \(2F_2-F\) by 1 costs \(O(\epsilon L+1/L)\). Every term is \(O(\delta)\); the constants depend on the fixed profile and initial bounds, never on time.

## Smooth tracking and the positive drift defect

Fix an odd bounded smooth \(\chi\), equal to the identity near zero, with \(0\le\chi'\le1\) and \(\chi'\) compactly supported. Its scale will be chosen twice at the end. Let \(0\le\psi\le1\) be smooth, identically 1 on \([-1,1]\) and zero outside \([-2,2]\). Set
\[
 g(r)=r^2+(\sqrt r-r^2)\psi((r-1)/\delta),\quad
 f(r,z;X)=g(r)\chi(z-X),\quad \int f(r,z;X(t))\,d\mu=0.
\]
At \(X=b_0\) the integral is \(O(1/L)\) by (3). Its negative \(X\)-derivative \(D=\int g\chi'(z-X)\,d\mu\) is bounded below by a positive constant throughout a fixed neighborhood of \(b_0\), by the mass in \(B\). Monotonicity outside gives a unique root, \(X=b_0+O(1/L)\), and the implicit function theorem gives a smooth track. In particular \(|Z-X|=O(1/L)\).

Differentiating the defining integral via the transport equation gives \(DX'=\int\nabla f\cdot u\,d\mu\). Write \(a=f_r/r,\ b_1=f_z/r\). Symmetrizing the \(F_1\) contribution gives the functional
\[
 {\cal S}(f)=\frac1{4\pi}\iint\frac{F_1(s)}p
   [(a(x)-a(y))d_z-(b_1(x)-b_1(y))d_r]\,d\nu .                     \tag{6}
\]
The \(F_2\) contribution is (5) with \(h=f_z/r^2,\ h_*=R^{-3/2}\). Near the core \(\chi'=1\), \(g=\sqrt r\), and \(r=1+O(\delta)\). This verifies both local conditions in (5).

For (6), outside the thin transition annulus \(g=r^2\) or \(\sqrt r\), and inside it \(g-r^2=O(\delta),\ g'=O(1),\ g''=O(\delta^{-1})\). Thus the differences of \(a,b_1\) are bounded by \(C(\delta^{-1}+r+r')|d|\), including near the axis where \(g=r^2\). The integrand in absolute value is at most \(Cp(\delta^{-1}+r+r')\). Its integral over pairs with at least one point in \(T_0\) is \(O(1/(L\delta))\) by (3), since \(p(r+r')\le C(r^2+r'^2)\). In \(B\times B\),
\[
 a=(z-X)/(2r^{3/2}),\quad b_1=r^{-1/2},\quad
 a(x)-a(y)=d_z/2+O(|d|/L),\quad b_1(x)-b_1(y)=-d_r/2+O(|d|/L).
\]
Consequently (6) is \(1/(8\pi)+O(\delta)\). Combining terms gives
\[
 DX'=R^{-3/2}E/2+3/(8\pi)+O(\delta).
\]
Let \(P_\chi=\int(1-\chi'(z-X))r^2\,d\mu=O(1/L)\). By (3),
\[
 D=1-P_\chi+\sqrt R-R^2+O(\delta/L+\sqrt\epsilon).
\]
Since \(\sqrt R-R^2=-(3/2)(R-1)+O(L^{-2})\), the radial displacement cancels with the expansion of \(R^{-3/2}\). Dividing by \(D\) proves
\[
 X'=V+(E/2)P_\chi+O(\delta).                                       \tag{7}
\]
All the errors are uniform in time. In particular \(X'=E/2+O(1)\).

For a prescribed \(a>0\), use first a \(\chi'\) equal to 1 on \(|s|\le 3a/2\) and zero on \(|s|\ge 2a\), and then one equal to 1 on \(|s|\le a/3\) and zero on \(|s|\ge 2a/3\). Their respective tracks both differ from \(Z\) by \(O_a(1/L)\). Thus the first \(P_\chi\) is at most \(P_a\) and the second at least \(P_a\), at every time for small \(\epsilon\). Integrating (7) for both tracks and replacing their end points by \(Z\) proves the median formula of (1). The lower median is measurable, for example by its definition from the distribution function. Equation (2) now follows from \(E=L/(2\pi)+O(1)\), \(P_a=O_a(1/L)\) and the uniform error in (1).

## A separate unconditional law for the impulse centroid

Set \(A(t)=\iint d_r^2/|d|^2\,d\nu\), with any convention on the null diagonal. In (6) use \(f=r^2 z\), so \(a=2z\), \(b_1=r\). This calculation is legitimate on every finite time interval for smooth compactly supported data, or by cutting off beyond the transported support on that interval. The \(F_1\) term is \((2-3A)/(4\pi)+O(1/L)\) using (3), and (5) with \(h=1\) supplies the other term. Hence
\[
 J'=E/2+(3-3A)/(4\pi)+O(\delta).                                   \tag{8}
\]

To average \(A\), use any one of the bounded tracks from (7), meaning a track defined by the bounded function \(\chi\). Define
\[
 q=(r-1)(z-X)\psi((r-1)/\delta)\psi((z-X)/\delta),\qquad
 C(t)=\int q\,d\mu.
\]
Here \(|C|\le4\delta^2\), \(|\nabla q|=O(\delta)\), and all second spatial derivatives are \(O(1)\). On \(B\) the two cutoffs equal 1. The product measure of pairs outside \(B\times B\) is \(O(1/L)\), so replacing the core pair average of \(d_r^2/|d|^2\) by the global \(A\) costs \(O(1/L)\). The diagonal is null for the smooth density. In (6) the derivatives \(q_r/r=(z-X)/r,\ q_z/r=(r-1)/r\) there give \((1-2A)/(4\pi)+O(1/L)\), including the bounded tail estimate. In (5), \(h=q_z/r^2,\ h_*=(R-1)/R^2\) meet the stated conditions. Also
\(\int q_z\,d\mu=R-1+O(\delta/L+\sqrt\epsilon)\).
The time derivative of the test therefore cancels the leading logarithmic contribution, since
\[
 \frac{R-1}{R^2}\frac E2-X'(R-1)=O(1/L)
\]
by (3) and (7). It follows that \(C'=(1-2A)/(4\pi)+O(\delta)\), hence
\[
 T^{-1}\int_0^T A(t)\,dt=1/2+O(\delta+\delta^2/T).
\]
Substitution in (8) proves the first part of (1).

## Scope and cross-checks

The proof uses the published uniform concentration estimate. It allows unbounded growth of the axial support over long times. It yields the stated uniform formulas, the one-sided bound and the reduction to the time-averaged impulse outside a fixed axial window. Determining if two equal-energy families necessarily agree in this tail at order \(1/L\) remains open. As a consistency check, for a uniform circular core at unit radius \(E=(\log(8/\epsilon)-7/4)/(2\pi)+o(1)\), giving \(V=(\log(8/\epsilon)-1/4)/(4\pi)+o(1)\), the classical thin-ring expression. The disk check concerns the normalization, not the hypotheses on smoothness. See the included independent confined-core computation and the kernel tests for additional checks.
