# Independent audit and extensions of the sharp-window theorem

This note uses the [sharp-window definitions](sharp.md) and the [paired white-noise budgets](white_audit.md). The domain is the $2\pi$ square with normalized spatial mean. The vorticity has zero spatial mean on each realization, as follows for the curl of a periodic velocity. The velocity in the energy calculation is its mean-free part. The forcing covariance is homogeneous, with $q_0=0$, $q_k=q_{-k}\ge0$ and $q=\sum q_k>0$. All balances below are stationary, with uniform drag $\alpha\ge0$ and ordinary viscosity $\nu>0$. On a different square use dimensionless wavenumbers in units of its fundamental $\kappa_1$ and replace $\nu$ by $\nu\kappa_1^2$.

The finite bounds (12)–(15) of the main note hold as stated. The extensions below give an explicit tapered replacement for the low-radius error, an energy-based alternative to (12), and a sufficient fixed-force-band condition involving only second-order information on the solution.

## 1. Checks on the low-radius bounds

Write $W=\langle\omega^2\rangle_x$, $P=\langle|\nabla\omega|^2\rangle_x$, $U=\langle\omega^4\rangle_x$, $J=\langle\omega^2|\nabla\omega|^2\rangle_x$ for instantaneous spatial quantities. Set $M=\mathbb EW$, $A=6qM$, $F=\mathbb EU/M^2$. The martingale in $dW$ is $2\langle\omega,dW_{\rm noise}\rangle_x$. Its bracket per unit time is $4\sum q_k|\widehat\omega_k|^2$. The drift is $q-2\alpha W-2\nu P$. The drift of $W^2$ therefore gives

$$
\alpha\mathbb E W^2+\nu\mathbb E WP=\frac{qM}{2}+\sum_k q_k m_k\le qM.
$$

There is no extra factor of two from combining signed modes. Each nonzero mode has a distinct negative partner, giving $\max q_k\le q/2$. Independently $4\alpha\mathbb E U+12\nu\mathbb E J=A$. These are the square-of-mean and mean-of-square identities used in Eq. (13).

For a sharp projector $P_j$ with $j\le L$, put $n=n(L)$, $z=P_j\omega$. The bounds $\|P_j\omega^2\|_\infty\le nW$, $\|z\|_\infty\le\sqrt{nW}$ and $\|\nabla z\|_\infty\le\sqrt{nP}$ follow by Fourier inversion. In the $B$ loss the drag and filtered gradient terms have sum in $[0,A]$ by Parseval. Its pump also belongs to $[0,A]$, so their **difference** has absolute value at most $A$. Since $I_B\ge A/3$, putting $d_\nu=\nu\mathbb E[WP]/(qM)\le1$ gives

$$
|\Pi_{B_{P_j}}|/A\le1+\tfrac23 n d_\nu,\qquad
-\Pi_{B_{P_j}}/A\le\tfrac23+\tfrac23 n d_\nu.
$$

For $S$ the positive-loss convention gives

$$
L_S=4\alpha E[z\omega^3]+6\nu E[\omega^2\nabla z\cdot\nabla\omega+z\omega|\nabla\omega|^2].
$$

The first viscous term is bounded spatially by $\|\nabla z\|_\infty\sqrt{WJ}$, and the second by $\|z\|_\infty\sqrt{PJ}$. The drag term uses $\langle|\omega|^3\rangle_x\le\sqrt{WU}$. Cauchy–Schwarz gives

$$
|L_S|\le\sqrt{n\,\mathbb E[4\alpha W^2+12\nu WP]\;A}\le\sqrt{2n}\,A.
$$

Another bound uses $\langle z^4\rangle_x\le nW^2$ for the drag separately, yielding $|L_S|/A\le n^{1/4}+\sqrt{2n d_\nu}$. Thus $|\Pi_{S_{P_j}}|/A$ is at most one plus the smaller of these two normalized loss bounds. In particular $1+\sqrt{2n}\le2+2n/3$, as used in the original estimate.

An optional direct improvement when a second palinstrophy moment is available is to replace $n d_\nu$ by

$$
\min\{n d_\nu,\ \sqrt{n F_{B,K}}\, Z_\nu\},\qquad
Z_\nu=\nu\sqrt{\mathbb EP^2}/q,\qquad F_{B,K}=B_{P_K}/M^2.
$$

Indeed the supremum of $P_j\omega^2$ is at most $\sqrt n\|P_K\omega^2\|_2$. Apply Cauchy–Schwarz to its product with $P$. Uniform bounds on $F_{B,K},Z_\nu$ then permit $L^3/K^2\to0$ for growing $L$. Sections 4–5 give a separate route avoiding $Z_\nu$.

## 2. Positive kernel, support and constants in (12) and (15)

Let $\chi(v)=(1-4|v|^2)_+$ and $g$ be its normalized plane autocorrelation. Layering $\chi$ by its centered-disk level sets proves radial monotonicity of $g$ by one-dimensional slices of the disk intersections. The integral is zero already at $|t|=1$ because the two closed supports touch on a set of area zero. In Fourier convention $\widehat\chi(\xi)=\int e^{-i\xi\cdot v}\chi(v)\,dv$, the measure $|\widehat\chi(\xi)|^2d\xi/[(2\pi)^2\|\chi\|_2^2]$ is a probability with characteristic function $g$. Reducing $\xi/K$ modulo the torus gives a nonnegative probability kernel for $G_k=g(k/K)$. This positivity applies to $G$. The paired filter $H=\sqrt G$ only needs to be a real even spectral multiplier.

Polar integration gives $\|\chi\|_2^2=\pi/12$ and $\|\partial_e\chi\|_2^2=64\int_{|v|\le1/2}(e\cdot v)^2\,dv=\pi$ for a unit direction $e$. Translation in $H^1$ yields $1-g(t)\le6|t|^2$. Also $g\in C^2$: each second derivative is a correlation of two $L^2$ weak first derivatives with a minus sign. Every directional second derivative is bounded in magnitude by 12. In particular $g'(0)=0$, $|g'(s)|\le12s$ on the radial half-line. These constants will also control a smooth low-radius taper.

Write $c=q_G/q$, $r=M_G/M$, $a=1-r$, $x=\alpha M/q$, $y=\nu K^2M/q$ and $T=\sum_{k\ne0}(1-G_k)m_k/|k|^2$. Then $T\le6M/K^2$. For the paired $B_H,S_G$ define $s=\Pi_{S_G}/(3qM)$, $b=\Pi_{B_H}/(2qM)$, $d=\sum_{p,k}q_pm_kG_{p+k}/(qM)$, $e_*=2(1-c-r+d)$ and $\mathscr D=e_*+2s-b$. The signed-square lower bound in [Eq. (A6)](white_audit.md) and the spectral support bound give

$$
\mathscr D\ge\tfrac43 x a^2+\tfrac16 y a^3,\qquad
\lambda=\frac{4\alpha B_H+3\nu E|\nabla H(\omega^2)|^2}{A}
\le\tfrac23 x F_{B,K}+\tfrac12 y(F_{B,K}-1).
\tag{B1}
$$

The $-1$ in the gradient term comes from removing the Fourier zero mode of $\omega^2$, whose mean square is at least $M^2$. Dropping this improvement gives the estimate of the main note. For $0<a\le1$ the coefficients in (B1) imply $F_{B,K}\mathscr D\ge a^3\lambda/3$.

For any valid low-radius upper error $\tau$ on both signed quantities, set $p=p_{L,K}$ and $z_*=4(1-c)+7(p+\tau)$. Since $e_*\le4(1-c)$ and $s\le2(p+\tau)$, $-b\le3(p+\tau)$,

$$
0\le\mathscr D\le z_*,\qquad
r\le\lambda+1-c+s+\sqrt{2\mathscr D}\le\lambda+2z_*/7+\sqrt{2z_*}.
$$

Here $1-c+2(p+\tau)\le2z_*/7$ gives the $2/7$. Substitution of $\lambda\le3 F_{B,K}z_*/a^3$ and the smaller nonnegative root in $\sqrt{z_*}$ give Eq. (12). When deriving a necessary lower bound on $F_{B,K}$ by dividing by $z_*$, note that $r>0$ rules out $z_*=0$ for $a>0$. Keeping (B1) in its original form also yields Eq. (15), with the optional subtraction $y/2$. A sufficient condition at $r\to1$ is a fixed positive gap between $r$ and the upper bound on $\lambda$, together with $1-c+\tau\to0$. An interior upper bound on $r$ is needed for a uniform use of (12), since its coefficient contains $a^{-3}$.

## 3. The energy branch

Put

$$
\ell_f^2=\sum_{k\ne0}\frac{q_k}{q|k|^2},\qquad
R_m=\sum_{k\ne0}\frac{m_k}{M|k|^2},\qquad
Z_m=\sum_k\frac{|k|^2m_k}{M},\qquad v=\nu M/q=y/K^2.
$$

Energy and enstrophy in the half-quadratic convention obey

$$
\ell_f^2/2=xR_m+v,\qquad 1/2=x+v Z_m.
$$

Constant velocity, if present, only translates the mean-free field. Since $R_m\le1$ and $R_m Z_m\ge1$, these identities imply

$$
x+v\ge\ell_f^2/2,\quad
\ell_f^2=2xR_m+(1-2x)/Z_m\le R_m,\quad
r\ge\ell_f^2-6/K^2.
\tag{B2}
$$

The last inequality follows from $R_m-r\le T/M$ since $|k|^2\ge1$ on the nonzero lattice. Also $a\le6Z_m/K^2\le3/y$. Hence, for $a>0$,

$$
x\ge\ell_f^2/2-3/(aK^2).
\tag{B3}
$$

For pure viscosity $x=0$ we have $v=\ell_f^2/2$, so $a\le6/(\ell_f^2K^2)$. If the forcing support lies below $k_f$, then $\ell_f^2\ge k_f^{-2}$. For $k_f/K\to0$ this pure-viscosity case necessarily approaches $r=1$.

Combining the first inequality in (B1) with (B2) gives a finite bound independent of any fourth moment,

$$
\boxed{p_{L,K}\ge
\frac{\ell_f^2}{14}\min\{\tfrac43 a^2,\tfrac16 K^2a^3\}
-\frac47(1-c)-\tau.}\tag{B4}
$$

If $K^2 a\ge8$ the first term is $2\ell_f^2 a^2/21$. Thus the energy branch only requires a lower bound on $a$ and on the inverse-square input scale, along with small forcing and low-window errors. It supplies no positive limiting constant when $a\to0$ or $\ell_f^2\to0$ without further information. In a moving forcing band the projected-pair condition (12) can be stronger.

### An independent full-flatness bound

For real zero-spatial-mean $f$, denote the common mean of its positive and negative parts by $m$. For a nonzero field form probabilities $d\mu_+(u)=u\,d\Pr(f=u)/m$, $d\mu_-(v)=v\,d\Pr(-f=v)/m$ on strictly positive amplitudes. These formulas use the pushforward of normalized area. Integrate against the product of these two probabilities. The elementary identity

$$
(u^3+v^3)(1/u+1/v)-9(u-v)^2=\frac{(u^2-4uv+v^2)^2}{uv}
$$

gives, by Cauchy–Schwarz,

$$
9\langle f|f|\rangle_x^2\le\langle f^4\rangle_x\Pr(f\ne0)\le\langle f^4\rangle_x.
$$

Indeed $m$ times the product-measure means of $u-v$, $u^3+v^3$ and $1/u+1/v$ are $\langle f|f|\rangle_x$, $\langle f^4\rangle_x$ and $\Pr(f\ne0)$ respectively. The zero field is immediate. The gradients of $f|f|$ and $f^2$ have equal magnitude. Poincaré on the unit-wavenumber torus therefore yields

$$
\langle |\nabla(f^2)|^2\rangle_x\ge\tfrac89\langle f^4\rangle_x.
$$

Applying this to vorticity in the global fourth-order balance and using (B2) gives

$$
\boxed{F_{B,K}\le F\le\frac{6}{4x+(8/3)v}\le\frac{9}{2\ell_f^2}.}\tag{B5}
$$

For a fixed bounded forcing band this holds uniformly in viscosity and drag. The zero-mean requirement is essential to the signed-power step.

## 4. Stationary bounds for $W\|\omega\|_p^2$

Take an even integer $p\ge4$ and write $U_p=\langle|\omega|^p\rangle_x$, $Y_p=U_p^{2/p}$ and $J_p=\langle|\omega|^{p-2}|\nabla\omega|^2\rangle_x$. For $u\ge v>0$,

$$
(u^{p/2-1}-v^{p/2-1})^2\le u^{p-2}
\le\tfrac12(u^{p-1}+v^{p-1})(1/u+1/v).
$$

Interchange $u,v$ in the other order. The same signed-amplitude argument shows that the variance of $\operatorname{sgn}(\omega)|\omega|^{p/2}$ is at least $U_p/2$. Thus $J_p\ge2U_p/p^2$ by Poincaré. For the noise write

$$
R_p^{\rm noise}=\sum_k q_k\left|\widehat{|\omega|^{p-2}\omega}_k\right|^2.
$$

Advection integrates to zero in $dU_p$. Its drift and bracket rate are

$$
-p\alpha U_p-p(p-1)\nu J_p+\tfrac12p(p-1)q U_{p-2},\qquad p^2 R_p^{\rm noise}.
$$

These identities can first be applied to $R(1-\exp(-U_p/R))$. The second derivative is nonpositive, the input term is bounded in expectation by $p(p-1)q\mathbb E U_{p-2}/2$, and the cutoff martingale has bounded bracket for each $R$ because $R_p^{\rm noise}\le q U_p^{2-2/p}$. Stationarity and monotone convergence for the loss terms, followed by $J_p\ge2U_p/p^2$, give finiteness of $\mathbb E U_p$ by induction over even $p$ from $M<\infty$. This argument uses smooth stationary solutions for each finite positive viscosity. It introduces no viscosity-uniform higher moment assumption.

Itô's formula for $Y_p$ gives the upper drift

$$
-2\alpha Y_p-2(p-1)\nu U_p^{2/p-1}J_p+(p-1)q
-(p-2)U_p^{2/p-2}R_p^{\rm noise},
$$

using $U_{p-2}\le U_p^{1-2/p}$. One may use $(U_p+\varepsilon)^{2/p}$ first and let $\varepsilon$ decrease to zero, retaining negative terms by Fatou. The moment induction justifies the product martingales by localization. Consequently

$$
\boxed{\frac{\mathbb EY_p}{M}\le
\frac{p-1}{2x+4(p-1)v/p^2}\le\frac{p^2}{2\ell_f^2}.}\tag{B6}
$$

For $x>0$ one also has the simpler $(p-1)/(2x)$. For the product $WY_p$, use the bracket of $W$ from §1. The cross variation rate is at most

$$
4 U_p^{2/p-1}\sqrt{qW R_p^{\rm noise}/2}.
$$

Combining it with $-(p-2)W U_p^{2/p-2}R_p^{\rm noise}$ by completing the square gives an upper bound $2qY_p/(p-2)$. The same computation holds with $U_p+\varepsilon$ in those powers. Retaining the loss $2\nu P Y_p$, dropping the other nonpositive terms and taking stationary means gives

$$
\boxed{R_p^*:=\frac{\nu\mathbb E[P Y_p]}{qM}
\le\frac{p-1}{2}+\frac{p}{2(p-2)}\frac{\mathbb E Y_p}{M}.}\tag{B7}
$$

For $p=4$ an alternative direct bracket estimate is $4qW$. Indeed $\langle |\omega|^3\rangle_x\le\sqrt{WU}$, $\langle |\omega|\rangle_x\le\sqrt W$ and the covariance kernel is bounded by $q$. Hence $R_4^*\le(\sqrt F+7)/2$ as well.

## 5. A tapered low-radius contribution with explicit constants

For $1\le L\le K/2$ put $\varepsilon=L/K$ and let $\phi(s)=1$ for $0\le s\le1$, $\phi(s)=2-s$ for $1<s<2$, and zero beyond. The positive sharp-mixture probability $\mu_K$ has survival $g(j/K)$. Split the weights by $\phi(j/L)$ and $1-\phi(j/L)$. The second measure is supported on the observed interval $[L,K]$ and has mass at most one. The omitted measure has multiplier

$$
W_k^{\rm lo}=\varepsilon^2 h_\varepsilon(k/L),\qquad
h_\varepsilon(v)=\varepsilon^{-2}\int_{|v|}^2\phi(s)[-\varepsilon g'(\varepsilon s)]\,ds
\quad (|v|\le2),
$$

extended by zero. This multiplier acts on $\omega$ for S and on $\omega^2$ for B because the sharp multipliers square to themselves. All the averaged low pumps and losses use the same omitted weights. No positivity of the physical kernel for this separate piece is needed.

The radial derivative bounds from §2 give

$$
|h_\varepsilon|\le12\int_0^2 s\phi(s)\,ds=14,\qquad
|h_\varepsilon'(s)/s|\le12,\qquad |h_\varepsilon''(s)|\le24.
$$

For the last estimate use $12(\phi+s|\phi'|)\le24$. The first derivative is continuous across both joins and zero at the origin, so these are weak second-derivative bounds without surface terms. In particular $|\Delta h_\varepsilon|\le36$. For the plane inverse Fourier transform in the convention of §2,

$$
\|\check h_\varepsilon\|_1\le
\|(1+|x|^2)^{-1}\|_2\,\|(1+|x|^2)\check h_\varepsilon\|_2
=\frac{\sqrt\pi}{2\pi}\|h_\varepsilon-\Delta h_\varepsilon\|_2\le50.
$$

The last step uses the disk of radius two. Periodization of the dilated inverse transform gives the kernel $\mathcal K$ of $W^{\rm lo}$ in normalized torus measure, with $\|\mathcal K\|_1\le50\varepsilon^2$. The finite series gives $\|\mathcal K\|_\infty\le14(4L+1)^2\varepsilon^2\le350 L^2\varepsilon^2$. Consequently

$$
\|\mathcal K\|_t\le50\varepsilon^2(7L^2)^{1-1/t},\qquad 1\le t\le\infty.
$$

For the omitted B component its pump and the first two terms of its loss are each in $[0,14\varepsilon^2 A]$. The remaining term has magnitude bounded by $4\nu\|\mathcal K\|_{p/(p-2)}\mathbb E[P Y_p]$. For the omitted S component put $z=\mathcal K*\omega$. Its pump is bounded by $14\varepsilon^2 A$ and its drag by $50\varepsilon^2 A$ using the $L^1$ kernel bound. Young's inequality gives

$$
\|z\|_\infty\le\|\mathcal K\|_{p/(p-1)}\sqrt{Y_p},\qquad
\|\nabla z\|_{2p/(p-2)}\le\|\mathcal K\|_{p/(p-1)}\sqrt P.
$$

In the first viscous S product use $\|\omega\nabla z\|_2\le\sqrt{Y_p}\|\nabla z\|_{2p/(p-2)}$ and $\|\omega\nabla\omega\|_2=\sqrt J$. In the second use $\|z\|_\infty\sqrt{PJ}$. Their combined absolute value after averaging is bounded by $12\nu\|\mathcal K\|_{p/(p-1)}\mathbb E\sqrt{P Y_p J}\le A\|\mathcal K\|_{p/(p-1)}\sqrt{2R_p^*}$. These estimates give the valid replacement

$$
\boxed{\tau_p=\left(\frac{L}{K}\right)^2
\max\left\{14+\frac{100}{3}(7L^2)^{2/p}R_p^*,\quad
64+50(7L^2)^{1/p}\sqrt{2R_p^*}\right\}.}\tag{B8}
$$

One may use any of the upper bounds for $R_p^*$ above. The original low-radius bound and (B8) can also be minimized. If $L<1$, every radius below $L$ retains only the constant mode. The shell observable is zero and the squared-vorticity observable is $W^2$, whose nonlinear derivative vanishes. In that case the omitted nonlinear contribution is exactly zero.

## 6. Verifiable asymptotic ranges

Choose $p=2\lceil\max(2,\log(7L^2))\rceil$ for $L\ge1$. Then $(7L^2)^{2/p}\le\mathrm e$. For $\inf\ell_f^2>0$, (B6)–(B8) give $\tau_p=O((L/K)^2\log^2(2L))$ for arbitrary drag and viscosity. If $x$ is bounded away from zero the stronger bound is $O((L/K)^2\log(2L))$. By (B3) the latter condition follows for large $K$ from $\inf\ell_f^2>0$ and $\liminf a>0$. It also follows from the energy identity if $y$ is bounded and $K\to\infty$ with $\inf\ell_f^2>0$.

In particular, for a bounded force band $|k|\le k_f$, $K\to\infty$, $a\ge a_0>0$ eventually and $(L/K)^2\log(2L)\to0$ for $L\ge1$, Eq. (B4) gives

$$
\liminf p_{L,K}\ge\frac{2a_0^2}{21 k_f^2}.
$$

This uses $1-c\le6k_f^2/K^2$ and no measured fourth-moment hypothesis. The condition on $a$ follows, for example, from a uniformly positive enstrophy fraction above $K$. The signed conclusion is existential over sharp radii within the window. The sign and the selected radius can vary between solutions. Bounded absolute plateaus are excluded if in addition $qM\to\infty$. These estimates concern the full stationary white-forcing dynamics. A Galerkin evolution generally has a separate global nonlinear fourth-moment correction, and a finite observation interval needs its own sampling-error analysis.
