# Independent audit of the white-forcing budgets and strengthened bounds

This note checks [the stationary white-noise calculation](white.md) for uniform drag, positive ordinary viscosity and the stated homogeneous additive noise. It derives a quantitative obstruction in the interior regime $0<\liminf r\le\limsup r<1$. In that regime, when the noise is asymptotically retained, bounded flatness alone forces a positive lower bound on $\max(\Pi_{S_G},-\Pi_{B_H})/(6qM)$. The derivation uses the actual filter widths $G=H^2$.

## 1. Conventions and direct budget checks

Use $E$ for the stationary ensemble and normalized spatial average and $E_h$ for the additional independent displacement average. Let $q_p=q_{-p}\ge0$ be the noise variance per unit time, $m_p=\mathbb E|\widehat\omega_p|^2$, $q=\sum q_p>0$, $M=\sum m_p$, $A=6qM$, $q_H=\sum H_pq_p$, $M_H=\sum H_pm_p$. The multiplier $H$ is real and even with $H_0=1$. Assume the differentiations, finite moments and interchanges of integration and summation below are justified. Write $z=H\omega$, $C_H=Ez^4$, $B_H=E[(H(\omega^2))^2]$, $S_H=E[z\omega^3]$. The nonlinear export is the negative directional derivative in the nonlinear drift. Write $L_A=-D_A$ for the negative of the signed damping derivative. At stationarity $L_A=I_A-\Pi_A$.

**Itô terms.** The local bracket of $H W$ is $q_{H^2}\,dt$ and the cross bracket of $H W$ with $W$ is $q_H\,dt$. Thus the Hessian of $z^4$ gives $6q_{H^2}M_{H^2}$, and the two contributions for $z\omega^3$ are $3q_H M$ and $3q M_H$. In $d(\omega^2)$ the stochastic drift is $q\,dt$ and the martingale term is $2\omega\,dW$. Applying $H$ preserves the constant drift. The resulting forcing of $B_H$ has the mean drift term $2qM$ and the squared noise term $4\sum_{p,k} q_p m_k H_{p+k}^2$. The latter uses the diagonal covariance of the forcing Fourier coefficients. No factorization of fourth-order vorticity statistics is involved.

**Fourth-order damping derivatives.** Uniform drag contributes $-4\alpha$ times each functional by homogeneity. With the directional increment $\nu\Delta\omega$, integration by parts gives

$$
\begin{aligned}
D_C^{\nu}&=4\nu E[z^3\Delta z]=-12\nu E[z^2|\nabla z|^2]=-3\nu E|\nabla(z^2)|^2,\\
D_B^{\nu}&=4\nu E[(H^2(\omega^2))\,\omega\Delta\omega]\\
&=-2\nu E|\nabla H(\omega^2)|^2-4\nu E[(H^2(\omega^2))|\nabla\omega|^2],\\
D_S^{\nu}&=\nu E[\omega^3\Delta z+3z\omega^2\Delta\omega]\\
&=2\nu E[\omega^3\Delta z]-6\nu E[z\omega |\nabla\omega|^2].
\end{aligned}
$$

The $B$ line uses $2\omega\Delta\omega=\Delta(\omega^2)-2|\nabla\omega|^2$, and the $S$ line uses $3\omega^2\Delta\omega=\Delta(\omega^3)-6\omega|\nabla\omega|^2$. At the identity filter the three pumps equal $A$, and the three losses equal

$$
D_0=4\alpha E\omega^4+3\nu E|\nabla(\omega^2)|^2.
$$

Full incompressible advection gives zero integrated nonlinear derivative at each time. Thus $D_0=A$ for the stationary unprojected problem. The half-quadratic enstrophy identity is $q/2=\alpha M+\nu E|\nabla\omega|^2$.

For a stationary orthogonal Galerkin system, use its actual noise spectrum $q_p^{\rm sol}=\mathbf 1_{|p|\le\Lambda}q_p$ when the input is also projected. This agrees with the prescribed spectrum when the solver retains the forced band. Use $P_{\rm sol}N$ in every nonlinear export, and use the retained covariance in every Itô contraction. Then $D_0=6q^{\rm sol} M-\Pi_{\rm full}$ with $\Pi_{\rm full}=-4E[\omega^3 P_{\rm sol}N]$. The nonzero global correction can have either sign. The normalized unprojected inequalities below use $D_0=A$ explicitly.

## 2. The pair inequality, centered version and positivity requirement

Let $G=H^2$ be an even, nonnegative convolution probability measure in physical space. Its Fourier coefficients are in $[0,1]$, using both the square and probability properties. Use this measure for $h$. From now on $B=B_H$ and $S=S_G$, with these filters also used on the exports, injections and losses. Put

$$
X=\omega(x),\quad Y=\omega(x+h),\quad P=X^2,\quad R=Y^2,\quad U=XY,\quad V=P+R,\quad J=(X-Y)^2.
$$

All gradients differentiate a common translation of both points at fixed displacement. Define

$$
\mathcal D(F_1,F_2)=4\alpha E_h[F_1F_2]+3\nu E_h[\nabla F_1\cdot\nabla F_2],\qquad
R_0=4\alpha B+3\nu E|\nabla H(\omega^2)|^2.
$$

This form is positive semidefinite. Its diagonal entries on $P,R$ equal $D_0$ and the cross entry equals $R_0$ by convolution. The negative damping derivative of $E_h[(X+tY)^4]$ is $\mathcal D(P+2tU+t^2R,P+2tU+t^2R)$. The coefficients of $t,t^2,t^3$ on the functional side are $4L_S,6L_B,4L_S$. Equating terms gives

$$
\mathcal D(P,U)=\mathcal D(R,U)=L_S,\qquad 2\mathcal D(U,U)=3L_B-R_0.
$$

Cauchy–Schwarz for $V,U$ gives the unnormalized inequality directly,

$$
\boxed{4L_S^2\le(D_0+R_0)(3L_B-R_0).}\tag{A1}
$$

This is algebraically equivalent to Eq. (4) of the main note. It is valid for a single field if the losses are evaluated from the damping derivatives. Replacing losses by mean pump minus mean export requires stationarity and the appropriate nonlinear drift. There is also an exact decomposition

$$
\mathcal D(J,J)=2(D_0-4L_S+3L_B).\tag{A2}
$$

A stronger version uses the second-order correlation $m(h)=E[XY]=\sum_k m_k e^{ik\cdot h}$ at fixed $h$. Set

$$
r=M_G/M,\qquad \rho_2=E_h[m(h)^2]/M^2=\sum_{k,l}m_km_lG_{k+l}/M^2\ge r^2.
$$

The conditional means of $V,U$ are $2M,m(h)$, independent of the common translation. Subtracting them leaves the gradient terms unchanged. Applying Cauchy–Schwarz to these centered fields yields

$$
\boxed{4(L_S-4\alpha r M^2)^2\le
(D_0+R_0-8\alpha M^2)(3L_B-R_0-8\alpha M^2\rho_2).}\tag{A3}
$$

Both factors on the right are nonnegative. Adding the positive semidefinite Gram matrix of the removed conditional means recovers (A1). This refinement distinguishes displacement-dependent correlations without a fourth-order closure model.

### A sharp counterexample for the instantaneous inequality

Nonnegative spectral weights alone do not guarantee a probability kernel. On the square torus, choose a continuous radial symbol equal to one on $[0,1]$ that decreases to zero before $\sqrt2$. Its lattice action is exactly $G=H=P_1$. Its kernel $1+2\cos x+2\cos y$ takes the value $-3$ at $(\pi,\pi)$.

With $\alpha=0$, $\nu=1$, choose a real zero-mean vorticity depending on $x$ alone,

$$
a(x)=\sum_{j=1}^4\cos(jx),\qquad
w(x)=a(x)+\tfrac14 a(x+\pi)\cos(Nx),\qquad N\ge10\text{ an integer}.
$$

The modes up to one of $a^2$ are $2+3\cos x$ and those of $(a')^2$ are $15+20\cos x$. Translation by $\pi$ negates each cosine coefficient. Products mixing the original packet with the shifted carrier have frequencies above one because $N-8\ge2$. Consequently

$$
P_1 w^2=\frac{33}{16}+\frac{93}{32}\cos x,\qquad
P_1(w')^2=\frac{495+2N^2}{32}+\frac{620-3N^2}{32}\cos x.
$$

The derivatives give

$$
R_0=\frac{25947}{2048},\qquad
L_B=2E|\nabla P_1(w^2)|^2+4E[(P_1w^2)(w')^2]
=\frac{509298-60N^2}{2048}.
$$

For $N=100$ the latter equals $-45351/1024$. The right side of (A1) is strictly negative. This disproves the instantaneous extension to general sharp or monotone spectral symbols. Whether an additional statistical restriction rules such fields out of a particular stationary white-noise law is a separate question.

## 3. Exact normalization and finite signed lower bounds

Return to a stationary unprojected solution. Define

$$
\begin{aligned}
c&=q_G/q, & d&=\sum_{p,k}q_pm_kG_{p+k}/(qM), &\lambda&=R_0/A,\\
b&=\Pi_B/(2qM), &s&=\Pi_S/(3qM), &e_*&=2(1-c-r+d),\\
\mathscr D&=e_*+2s-b, & \eta&=1-r, & a_*&=1-2r+\rho_2\ge\eta^2.
\end{aligned}
$$

Here $0\le\lambda\le1$ follows by Parseval and $D_0=A$. Substitution of $L_S/A=(c+r-s)/2$ and $3L_B/A=1+2d-b$ in (A1), and of both in (A2), gives

$$
\begin{aligned}
(c+r-s)^2&\le(1+\lambda)(1+2d-b-\lambda),\\
(1+\lambda-c-r+s)^2&\le(1+\lambda)\mathscr D,\\
2A\mathscr D&=\mathcal D(J,J).
\end{aligned}\tag{A4}
$$

The two inequalities are equivalent. The increment pump equals $24qM(1-c-r+d)=2Ae_*$. With $Q(h)$ the spatial noise covariance, $e_*/2$ is the displacement mean of $(1-Q(h)/q)(1-m(h)/M)$. Each factor is in $[0,2]$. Hence $0\le e_*\le4\min(1-c,1-r)$ and $|d-r|\le1-c$. In the Gaussian case the even forcing spectrum gives

$$
d=\sum_{p,k}\frac{q_p m_k}{qM}\,G_pG_k\cosh(2p\cdot k/K^2)\ge cr,
$$

so $e_*\ge2(1-c)(1-r)$ as well.

For $\rho=c+r$, $L=1+\lambda$, $g=\rho^2-L(1+2d-\lambda)$, expansion of (A4) gives the signed inequality

$$
4\rho\Pi_S-3L\Pi_B\ge A g+4\Pi_S^2/A.\tag{A5}
$$

In particular $g=(r-\lambda)^2+O(1-c)$ uniformly for the admitted parameters. Put $m_+=\max(0,\Pi_S/A,-\Pi_B/A)$. Then $(\rho-2m_+)_+^2\le L(1+2d-\lambda+3m_+)$. If $c\to1$ and $\lambda=o(1)$, the smaller root, or the immediate bound $m_+\ge\rho/2$ when the positive part vanishes, gives

$$
m_+\ge\frac{2r^2}{7+4r+\sqrt{49+56r}}-o(1).
$$

The directional limits in the main note follow from the first line of (A4). For $b\ge-o(1)$ one gets $s\ge1+r-\sqrt{1+2r}-o(1)$, while $s=o(1)$ gives $b\le-r^2+o(1)$. Its bound (6) follows from $|r-\lambda|\le1-c+|s|+\sqrt{2\mathscr D}$ and the upper bound on $e_*$. None of these steps needs a sign assumption on $S$ or its loss.

## 4. Lower bound on increment dissipation

A second estimate on $\mathscr D$ uses the sign of the vorticity increment. For any displacement the field $f=X-Y$ has zero spatial mean. Write $J=f^2$, and put

$$
T=\sum_{k\ne0}\frac{(1-G_k)m_k}{|k|^2}.
$$

The displacement mean of the squared homogeneous $H^{-1}$ norm of $f$ is $2T$ by Parseval. The signed square $f|f|$ obeys $|\nabla(f|f|)|=|\nabla J|$ almost everywhere. Integration by parts, followed by Cauchy–Schwarz over space, ensemble and displacement, gives

$$
\begin{aligned}
(2M\eta)^{3/2}
&=(E_h f^2)^{3/2}\le E_h|f|^3\\
&=E_h[\nabla(f|f|)\cdot\nabla(-\Delta)^{-1}f]
\le (E_h|\nabla J|^2)^{1/2}(2T)^{1/2}.
\end{aligned}
$$

Thus $E_h|\nabla J|^2\ge4M^3\eta^3/T$. For $T=0$ the increment vanishes in mean square and the lower term is taken as zero. Jensen conditional on $h$ also gives $E_h J^2\ge 4M^2 a_*$. With (A4) these bounds imply

$$
\boxed{\mathscr D\ge \frac{4\alpha M}{3q}a_*+\frac{\nu M^2}{qT}\eta^3.}\tag{A6}
$$

For $H=H_K=\exp(-|k|^2/(2K^2))$, $G=H_K^2=\exp(-|k|^2/K^2)$ and $0<r<1$, the logarithmic mean sharpens $T\le M/K^2$. Since $z\mapsto z^t$ is concave for $0\le t\le1$,

$$
\frac{K^2 T}{M}\le\int_0^1\sum_k\frac{m_k}{M}G_k^t\,dt
\le\int_0^1r^t\,dt=\frac{1-r}{\log(1/r)}.
$$

The first inequality is equality when the zero vorticity mode vanishes. Define

$$
x=\alpha M/q,\qquad y=\nu K^2 M/q,\qquad \xi=(1-r)^2\log(1/r).
$$

Then the Gaussian bound becomes

$$
\boxed{\mathscr D\ge\tfrac43 a_* x+\xi y.}\tag{A7}
$$

This uses the simultaneous-translation gradient, which is essential to both the signed-square identity and the inverse Laplacian. No assumption on small viscosity relative to $K$ has entered.

## 5. Flatness bounds and growth rates

Use $B_K=B_{H_K}$ and let

$$
F=E\omega^4/M^2,\qquad F_B=B_{\sqrt2 K}/M^2.
$$

The second statistic concerns the squared vorticity smoothed at a neighboring width. Parseval gives $1\le F_B\le F$. The zero Fourier coefficient of $\omega^2$ contributes $\mathbb E\langle\omega^2\rangle_x^2\ge M^2$. Removing that mode from the gradient sum, $t e^{-t}\le1/\mathrm e$ and $t e^{-t}\le(2/\mathrm e)e^{-t/2}$ give two separate upper bounds,

$$
\begin{aligned}
E|\nabla H_K(\omega^2)|^2&\le(K^2/\mathrm e) M^2(F-1),\\
E|\nabla H_K(\omega^2)|^2&\le(2K^2/\mathrm e) M^2(F_B-1).
\end{aligned}
$$

Here $\mathrm e=\exp(1)$. Since $R_0=4\alpha B_K+3\nu E|\nabla H_K(\omega^2)|^2$ and $A=6qM$,

$$
\lambda\le\tfrac23 x F+\frac{y}{2\mathrm e}(F-1),\qquad
\lambda\le\tfrac23 x F_B+\frac{y}{\mathrm e}(F_B-1).\tag{A8}
$$

Set $w_*=\min(a_*,\mathrm e\xi)$ and $w_B=\min(2a_*,\mathrm e\xi)$. The coefficient of $x$ in $2w_*\cdot(2x/3)$ is at most $4a_*/3$ and the coefficient of $y$ in $2w_*\cdot y/(2\mathrm e)$ is at most $\xi$. For the second upper bound the respective multipliers are $w_B\cdot2/3\le4a_*/3$ and $w_B/\mathrm e\le\xi$. Hence (A7) and (A8) imply **simultaneously**

$$
\boxed{F\mathscr D\ge 2w_*\left(\lambda+\frac{y}{2\mathrm e}\right),\qquad
F_B\mathscr D\ge w_B\left(\lambda+\frac{y}{\mathrm e}\right).}\tag{A9}
$$

Using $a_*\ge(1-r)^2$ gives a slightly weaker version with only $r$ in the weights. One can omit the positive $y$ corrections if the zero-mode contribution is not separately measured.

### Consequences in the interior regime

Suppose $c\to1$ and the retained fraction $r$ stays in a fixed compact subinterval of $(0,1)$. Both weights then have strictly positive lower bounds. If both exports are $o(qM)$, then $\mathscr D=o(1)$ and $\lambda=r+o(1)$ by (A4). Equation (A7) forces $x+y\to0$ and (A9) forces both flatness statistics to diverge. If $qM\to\infty$ and the exports stay bounded in fixed units, then

$$
\mathscr D\le4(1-c)+\frac{4|\Pi_S|+3|\Pi_B|}{6qM}.
$$

It follows that $F$ and $F_B$ are each $\Omega([1-c+(qM)^{-1}]^{-1})$ in those units. When all forced modes lie below $k_f$, $1-c\le k_f^2/K^2$ gives $\Omega(\min\{K^2/k_f^2,qM\})$. The sharper expression in terms of $1-c$ also covers broader force spectra. The endpoint $r\to1$ needs separate hypotheses because the weights vanish there. The main note's alternative that assumes small $(\alpha+\nu K^2)FM/q$ continues to apply at that endpoint.

For a one-sided finite version set $z_*=4(1-c)+7m_+$ and $H_*=F/(2w_*)+2/7$, with $m_+$ as in §3. We have $\mathscr D\le z_*$, $s\le2m_+$, and $1-c+2m_+\le2z_*/7$. Combining (A4) and (A9) gives

$$
r\le\lambda+1-c+s+\sqrt{2\mathscr D}\le H_* z_*+\sqrt{2z_*},\qquad
z_*\ge\left[\frac{2r}{\sqrt{2+4H_*r}+\sqrt2}\right]^2.
$$

The same formula holds with $H_*=F_B/w_B+2/7$. With $c\to1$ and $r$ interior, a bounded $F_B$ therefore forces $\max(\Pi_S,-\Pi_B)=\Omega(qM)$. This conclusion needs neither a rate assumption on $x+y$ nor a pre-existing bound on the normalized exports.

## 6. The C comparison and filter conventions

For the Gaussian filter, a standard normal vector $Z$ gives $z=H_K\omega(x)=\mathbb E_Z\omega(x+Z/K)$ on the torus. Gaussian integration by parts yields $\nabla z=K\mathbb E_Z[Z\omega(x+Z/K)]$. The functions $1,Z_1,Z_2$ are orthonormal in the Gaussian probability space. Bessel's inequality implies

$$
|\nabla z|^2\le K^2(H_K(\omega^2)-z^2),\qquad
E|\nabla(z^2)|^2\le4K^2(\sqrt{C_H B_H}-C_H)\le K^2 B_H.
$$

The last step is $4t(1-t)\le1$ at $t=\sqrt{C_H/B_H}$, with $C_H\le B_H$ by conditional Jensen. Consequently $0\le I_C-\Pi_C\le(4\alpha+3\nu K^2)B_H$, with $I_C=Acr$. Put $\delta=\lambda+(1-c)(1-r)-(I_C-\Pi_C)/A$. In the second line of (A4), $1+\lambda-c-r+s=(2\Pi_S-\Pi_C)/A+\delta$. This gives

$$
4\Pi_S-3\Pi_B\ge
\frac{(|\Pi_C-2\Pi_S|-A|\delta|)_+^2}{A(1+\lambda)}-A e_*.
$$

When $c\to1$ and $(\alpha+\nu K^2)F M/q\to0$, the main note's Eq. (8) follows with bounded $s$ alone. Even without bounded $s$, the right side is bounded below by $(1-o(1))(\Pi_C-2\Pi_S)^2/A-o(A)$ using Young's inequality. The preceding bounds also allow the smallness assumption with $F_B$ in place of $F$.

For sharp $P_K$, $z^2$ has radius at most $2K$ and its constant coefficient has mean square at least $M(K)^2$. Thus the upper bound for $I_C-\Pi_C$ tightens to $4\alpha C_{P_K}+12\nu K^2(C_{P_K}-M(K)^2)$. The original conditional relative-growth inference follows by division by $6qM(K)$ above the forced band. The logarithmic ratio requires the stated common asymptotic for $M(K)$ at both radii. Below the forced band the C injection vanishes and the signed export is nonpositive. The separate inverse-limit example uses physical $K\to0$ and a changing torus. None of these scale hypotheses follows from stationarity alone.

Finally, $G=H_K^2$ has Gaussian width $K/\sqrt2$ in the convention $H_K(k)=\exp(-|k|^2/(2K^2))$. The linearity of S in $G$ and B in the **squared** multiplier gives the same sharp-radius weight $(2a/K^2)e^{-a^2/K^2}\,da$ for both budgets. Absolute integrability suffices for interchanging averages. Arbitrary monotone radial symbols have the corresponding cutoff-mixture identity, but application of (A1)–(A7) to the mixture needs the additional nonnegative physical-kernel condition. The sharp example in §2 shows why it matters. Boundedness on a finite window alone leaves the tails of this weighted average uncontrolled.
