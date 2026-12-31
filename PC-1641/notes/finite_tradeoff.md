# A finite-scale tradeoff for stationary white forcing

This is a quantitative refinement of [the white-forcing analysis](white.md). It concerns the unprojected two-dimensional Navier–Stokes equation on the $2\pi$ torus,

$$d\omega=(-u\cdot\nabla\omega-\alpha\omega+\nu\Delta\omega)dt+dW,$$

with $\nu>0$, $\alpha\ge0$, and additive, spatially homogeneous Gaussian noise. Assume a stationary mean-zero solution with the moments and differentiability needed below. All spatial averages are normalized, and all unbracketed quantities below are also stationary ensemble means. The noise covariance rate has Fourier coefficients $q_p=q_{-p}\ge0$, with $q=\sum_pq_p>0$. Put $m_k=\mathbb E|\omega_k|^2$ and $M=\sum_km_k>0$.

Let $H_k=\exp[-|k|^2/(2K^2)]$ and $G_k=H_k^2$. Define the two functionals and their nonlinear exports by

$$B_H=\mathbb E\langle[H(\omega^2)]^2\rangle,\quad
S_G=\mathbb E\langle(G\omega)\omega^3\rangle,\quad
\Pi_A=-\mathbb E[A'[N]],\qquad N=-u\cdot\nabla\omega.$$

**Theorem.** Define

$$\begin{gathered}
c=\frac{\sum_pq_pG_p}{q},\quad
r=\frac{\sum_km_kG_k}{M},\quad \delta=1-c,\quad
F_B=\frac{B_{H_{\sqrt2 K}}}{M^2},\quad A=6qM,\\
e=2\left(1-c-r+\frac{\sum_{p,k}q_pm_kG_{p+k}}{qM}\right),\\
u(x)=(1-x)\sqrt{(3+2x+x^2)/2},\quad
0\le e\le\min\{4\delta,4(1-r),2u(c)u(r)\}.
\end{gathered}$$

Assume $0<r<1$. Let $\bar e$ be $e$ or any available upper bound on $e$, for example $\min\{4\delta,4(1-r),2u(c)u(r)\}$. Set

$$\begin{gathered}
w=(1-r)^2\min\{1,(\mathrm e/2)\log(1/r)\},\quad
\kappa=F_B/(2w),\quad h=\kappa+2/7,\\
R=(r-\delta+2\bar e/7)_+,\quad
z_0=\frac{2R^2}{1+2hR+\sqrt{1+4hR+4\kappa R^2}}.
\end{gathered}$$

Then the stationary mean transfers obey the explicit, finite-scale inequality

$$\boxed{\max\{0,\Pi_{S_G},-\Pi_{B_H}\}\ge
6qM\left(\frac{z_0-\bar e}{7}\right)_+.}\tag{1}$$

The two filters have different widths, as stated. Every term in the lower bound is a noise or vorticity statistic. The positive part allows an uninformative bound at some scales. This is a constraint on the two signed exports for one unprojected stationary law. It does not assert a local cascade or decide which sign alternative occurs.

For illustration, if measured values were $c=0.99$, $r=0.5$ and $F_B=3$, the bound $\bar e=2u(c)u(r)=0.0251646702$ gives

$$\max\{0,\Pi_{S_G},-\Pi_{B_H}\}/(6qM)\ge0.002218825645.$$

These are hypothetical inputs, not a simulation result. The preceding bound in white.md, Eq. (10), yields zero after its positive part for these same inputs. If the actual value of $e$ is known, insert it to obtain a bound at least as strong as that obtained with an upper bound.

## Proof

Use an independent displacement $h$ distributed according to the positive normalized Gaussian convolution kernel $G$. Write $X=\omega(x)$, $Y=\omega(x+h)$, $V=X^2+Y^2$, and $J=(X-Y)^2$. With $\mathbb E_h$ including the displacement, define

$$\mathcal D(F,L)=4\alpha\mathbb E_h[FL]+3\nu\mathbb E_h[\nabla F\cdot\nabla L].$$

Gradients translate both positions together. This form is positive semidefinite. The full fourth-moment Itô balance gives $\mathcal D(X^2,X^2)=A$. Let

$$\lambda=\frac{4\alpha B_H+3\nu\mathbb E\langle|\nabla H(\omega^2)|^2\rangle}{A},\quad
s=\frac{\Pi_{S_G}}{3qM},\quad b=\frac{\Pi_{B_H}}{2qM},\quad
D=e+2s-b.$$

Itô's formula for the forcing and integration by parts for the damping give

$$\mathcal D(V,V)=2A(1+\lambda),\quad
\mathcal D(V,J)=2A(\delta+\lambda-r+s),\quad
\mathcal D(J,J)=2AD.$$

For example the full moment pump is $6qM$, the $S_G$ pump is $3qM(c+r)$, and the $B_H$ pump is $2qM+4\sum_{p,k}q_pm_kG_{p+k}$. Their stationarity balances and the identity $\Pi_{(X-Y)^4}=-8\Pi_{S_G}+6\Pi_{B_H}$ yield the last relation. Thus $D\ge0$ and Cauchy–Schwarz yields

$$ (\delta+\lambda-r+s)^2\le(1+\lambda)D.\tag{2}$$

The representation of $e$ is $2\mathbb E_h[(1-Q(h)/q)(1-C(h)/M)]$, where $Q(h)=\sum_pq_pe^{ip\cdot h}$ and $C(h)=\sum_km_ke^{ik\cdot h}$. Both factors lie in $[0,2]$, and their respective means are $\delta$ and $1-r$. This gives the first two upper bounds. Gaussian displacement also gives, for each wavevector $p$,

$$\mathbb E_h(1-\cos p\cdot h)^2
=\frac{3-4G_p+G_p^4}{2}=u(G_p)^2.$$

For each pair $p,k$, apply Cauchy–Schwarz to the two nonnegative displacement factors and sum with the normalized nonnegative spectral weights. Then

$$e\le2\left[\sum_p\frac{q_p}{q}u(G_p)\right]
\left[\sum_k\frac{m_k}{M}u(G_k)\right]\le2u(c)u(r).\tag{3}$$

The second inequality is Jensen's inequality. Indeed, for $g(x)=\sqrt{(3+2x+x^2)/2}$, direct differentiation yields

$$u''(x)=-\frac{x^3+3x^2+6x+2}{2g(x)^3}<0\quad(0\le x\le1).$$

The spectral product in (3) is also an admissible upper bound when the individual spectra are available. The simpler consequence $e\le6\delta(1-r)$ follows from $u(x)\le\sqrt3(1-x)$.

It remains to control $\lambda$ by $D$. Write $a=1-r$ and

$$T=\sum_{k\ne0}(1-G_k)m_k/|k|^2.$$

Set $Z=X-Y$ and let $(-\Delta)^{-1}Z$ be the zero-mean inverse Laplacian. The spatial mean of $Z$ vanishes. Integration by parts at fixed displacement, then Cauchy–Schwarz over position, displacement and ensemble, gives

$$\begin{aligned}
\mathbb E_h|Z|^3
&=\mathbb E_h\left[Z|Z|\,(-\Delta)(-\Delta)^{-1}Z\right]\\
&=\mathbb E_h\left[\nabla(Z|Z|)\cdot\nabla(-\Delta)^{-1}Z\right]\\
&\le\left(\mathbb E_h|\nabla(Z|Z|)|^2\right)^{1/2}
\left(\mathbb E_h|\nabla(-\Delta)^{-1}Z|^2\right)^{1/2}.
\end{aligned}$$

Here $|\nabla(Z|Z|)|^2=|\nabla J|^2$ almost everywhere. Parseval gives the second squared factor as $2T$. Lyapunov's inequality gives $\mathbb E_h|Z|^3\ge(\mathbb E_hZ^2)^{3/2}=(2Ma)^{3/2}$. Combining these three facts yields

$$8M^3a^3\le2T\,\mathbb E_h|\nabla J|^2,\qquad
\mathbb E_hJ^2\ge4M^2a^2.$$

For Gaussian $G$, concavity gives

$$K^2T/M=\int_0^1\sum_k(m_k/M)G_k^t\,dt
\le\frac{1-r}{\log(1/r)}.$$

Consequently

$$D\ge\frac Mq a^2\left(\frac43\alpha+\nu K^2\log(1/r)\right).\tag{4}$$

For $t\ge0$, $t e^{-t}\le(2/\mathrm e)e^{-t/2}$. Parseval therefore bounds the other term as

$$\lambda\le\frac{F_B M}{6q}\left(4\alpha+\frac6{\mathrm e}\nu K^2\right)
\le\frac{F_B}{2w}D=\kappa D.\tag{5}$$

Let $m=\max\{0,\Pi_{S_G}/A,-\Pi_{B_H}/A\}$ and $z=\bar e+7m$. The definitions give $s\le2m$ and $-b\le3m$. Hence $D\le z$. Equations (2) and (5) yield

$$r-\delta\le\lambda+s+\sqrt{(1+\lambda)D}
\le\kappa z+2m+\sqrt{z(1+\kappa z)}.$$

With $m=(z-\bar e)/7$, this becomes

$$R\le hz+\sqrt{z(1+\kappa z)}.$$

The right side is strictly increasing from zero. Its inverse at $R\ge0$ is $z_0$ as displayed in the theorem, obtained by squaring after isolating the square root and choosing the smaller nonnegative root. Therefore $z\ge z_0$, proving (1). The same argument holds for any upper bound $\bar e\ge e$.

## Independent controls and scope

Run `python3 -B verification/coordinator/white_tradeoff.py`. A stationary single-shell Ornstein–Uhlenbeck shear has exactly zero nonlinear exports. Its Gaussian Wick contractions check the forcing and damping normalizations and satisfy the new inequality. The script also compares the closed root with bisection and samples admissible scalar inequalities. These checks support the algebra and do not substitute for the proof.

The identities use the unprojected nonlinear drift and the full fourth-moment stationarity balance. A finite Galerkin solution needs its measured full-moment nonlinear defect, as explained in [white.md](white.md). No specific forcing-scale separation or boundedness of $F_B$ is assumed by (1).
