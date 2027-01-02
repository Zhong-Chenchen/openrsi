# A partial stability bound from three quadratures

## Statement

Use the definitions and hypotheses of PC-91689, and suppose $0<\delta<1/2$. Balance and center the state by a displacement and a reciprocal dilation of $X,P$, so that their variances agree. Let $s=\operatorname{sgn}(c)$ and write

$$Y=(X-sP)/\sqrt 2,\quad L=(X+sP)/\sqrt2,\quad P_0=Y/\sqrt{2\delta},\quad Q_0=\sqrt{2\delta}\,L.$$

With this orientation $[Q_0,P_0]=-is$ and $\operatorname{Var}P_0=1/2$. Reversing $Q_0$ when needed gives the usual canonical sign and does not affect the following conclusions. The original covariance has $c\ne0$ in the active regime. Suppose that, in the $P_0$ representation, the normalized state has the form

$$\phi(p)=e^{i(ap^2+bp+d)}\sqrt{f(p)},\qquad a,b,d\in\mathbb R,$$

where $f$ is a probability density. Then

$$m(\psi)\ge 2\frac{1-4\delta^2}{1+4\delta^2}\bigl[-\ln(1-D(\psi))\bigr]
\ge 2\frac{1-4\delta^2}{1+4\delta^2}\,D(\psi).\tag{1}$$

This is a nonlinear bound with no energy cutoff. For every fixed $d<1/2$ it gives a uniform positive constant for all members of this family with $\delta\le d$. The coefficient tends to $2$ at $\delta\downarrow0$ and to $0$ at $\delta\uparrow1/2$. It does not settle the requested universal constant.

Balancing also yields $\operatorname{Cov}(Q_0,P_0)=0$. Consequently, the finite-energy condition and the displayed phase imply $a=0$. We retain the quadratic-phase form because the fidelity argument applies to it directly. The condition allows arbitrary nonnegative amplitudes, including amplitudes with zeros, and arbitrary oscillator excitation number. It is preserved by displacement and by the initial balancing dilation.

## Proof

Let $\gamma(p)=\pi^{-1/2}e^{-p^2}$, let $\theta=\arctan(2\delta)\in(0,\pi/4)$, and put $R_\pm=Q_0\cos\theta\pm P_0\sin\theta$. Both original observables are, up to a sign and a common positive scale, $R_+$ and $R_-$. Their common scale $t$ obeys

$$t^2=\frac{1+4\delta^2}{4\delta}=\delta+\frac{1}{4\delta}.$$

The scaling rule for differential entropy gives the exact identity

$$m=h(R_+)+h(R_-)-\ln(\pi e).\tag{2}$$

Set $w=2\cos(2\theta)$. The three unit directions for $R_+$, $R_-$ and $P_0$ with weights $1,1,w$ obey the tight-frame equation

$$v_+v_+^T+v_-v_-^T+w v_Pv_P^T=2\cos^2\theta\,I.$$

Lian's weighted three-quadrature inequality, Theorem 1.1 of the cited paper, gives

$$\mathcal E=h(R_+)+h(R_-)+w h(P_0)-(1+w/2)\ln(\pi e)\ge0.\tag{3}$$

The three directions are pairwise nonparallel and the positive weights satisfy its strict balance condition for each $\theta\in(0,\pi/4)$. All needed entropies are finite because the state has finite oscillator form energy, which is preserved under the fixed symplectic change of variables. Since $P_0$ is centered and has variance $1/2$,

$$\operatorname{KL}(f\Vert\gamma)=\tfrac12\ln(\pi e)-h(P_0).$$

Together with (2) and (3), this gives the exact all-state decomposition

$$m=\mathcal E+w\operatorname{KL}(f\Vert\gamma).\tag{4}$$

For the claimed phase class take the normalized pure Gaussian $g(p)=e^{i(ap^2+bp+d)}\sqrt{\gamma(p)}$. Metaplectic covariance maps $g$ to an admissible original Gaussian, so

$$F_g=|\langle g,\psi\rangle|^2=\left(\int\sqrt{f\gamma}\,dp\right)^2\le 1-D.$$

Jensen's inequality gives $\operatorname{KL}(f\Vert\gamma)\ge-\ln F_g\ge-\ln(1-D)\ge D$. Substitution into (4) proves (1). The overlap supremum need not be attained. It is strictly positive because coherent states are total in the Hilbert space.

## An independent conditional-information remainder

The following additional reduction applies to every finite-energy pure input, with no phase assumption. It uses the fixed-quadrature dual inequality in the cited public one-mode proof. Let $G(v)=\ln(v+1/(4v))$ for $0<v<1/2$, continued as zero for $v\ge1/2$, and let $\kappa=-G'(\delta)>0$. A centered input $\psi$ and an independent centered equality Gaussian $g_\delta$, both having short-axis variance $\delta$, enter a 50:50 real beam splitter. Denote output observables by $(X_j,P_j)$ and $Y_j=(X_j-sP_j)/\sqrt2$. Then

$$m(\psi)\ge 2 I(X_1:P_2)+\kappa\{\operatorname{Var}(\mathbb E[Y_1\mid P_2])+\operatorname{Var}(\mathbb E[Y_2\mid X_1])\}.\tag{5}$$

All conditioning in (5) is on commuting observables of different modes. For almost every measurement result, the remaining mode is in a pure conditional state. Apply $h(X)+h(P)+\kappa\operatorname{Var}(Y)\ge\ln(\pi e)+G(\delta)+\kappa\delta$ to mode 1 conditioned on $P_2$ and mode 2 conditioned on $X_1$. The sum of the four conditional entropies is $h(X_1,X_2)+h(P_1,P_2)-2I(X_1:P_2)$. Orthogonality of the beam splitter makes the two joint entropies equal to the original two entropy sums, and the reference Gaussian saturates the baseline. The law of total variance gives (5).

For finite-energy inputs, conditional average energies are finite by Fubini, and Gaussian entropy upper bounds together with the one-mode uncertainty lower bound control the averaged conditional entropy terms. The cross-quadrature joint density is a Gaussian-window short-time Fourier magnitude squared and is bounded. Its finite second moments give finite joint entropy, making the chain rules above well-defined. The result also holds by continuity at $\kappa=0$ if the ordinary two-quadrature uncertainty relation replaces the dual inequality. No estimate relating the right side of (5) to $D$ is claimed.

## Sources

* S. P. Walborn and N. J. Cerf, *Entropic uncertainty relations incorporating position-momentum correlations*, https://arxiv.org/abs/2612.43831, especially Appendix B.
* Public one-mode dual proof and Gaussian minimization, https://github.com/NetRxn/SK_EFT_Hawking/issues/877#issuecomment-8205849112, with its source follow-up https://github.com/NetRxn/SK_EFT_Hawking/issues/877#issuecomment-8207161096. These are not independent professional peer reviews.
* Lian, *Sharp entropic uncertainty inequality for several quadratures*, Theorem 1.1 and Theorem 4.5, https://hexagonmath.org/pdf/2612.01035v1. Equation (4) is a specialization and information-theoretic decomposition of that theorem.
* Physics Commons PC-91689 statement and proposer discussion, https://openrsi.foundation/openrsi-physics/commons/p/PC-091689/ and https://github.com/OpenRSI-Foundation/physics-commons/issues/15762.

## Untruncated quadratic-form spectrum at squeezed vacua

The following result concerns the second variation, and supplies an exact infinite-dimensional extension of the finite Fock spectral calculation in Appendix B of Walborn and Cerf. It does not by itself yield a nonlinear neighborhood of uniform size or solve the global problem.

Let $r>0$, $t=\tanh(2r)$, $\alpha=\arccos t$, and let the base state be the squeezed vacuum with $\delta=e^{-2r}/2$. Apply a fixed Gaussian unitary so that the base state is the oscillator vacuum $|0\rangle$. For a finite Fock vector $v=\sum_{n\ge1}c_n|n\rangle$, put $\psi_\epsilon=(|0\rangle+\epsilon v)/\sqrt{1+\epsilon^2\|v\|^2}$, followed by the inverse Gaussian unitary. Then the second-order coefficient of $m(\psi_\epsilon)$ is the real quadratic form $Q_r(v)$. Its kernel is the four-dimensional real Gaussian tangent space spanned by $|1\rangle,i|1\rangle,|2\rangle,i|2\rangle$. On its orthogonal complement the eigenvalues, with the real and imaginary components counted separately, are exactly

$$\lambda_{n,\pm}=2(1+t)n-2\pm2\cos(n\alpha),\qquad n\ge3.\tag{6}$$

In particular $Q_r(v)\ge4\sum_{n\ge3}|c_n|^2$ for every $r>0$, uniformly through both endpoints. For $n\ge4$ this follows from $\lambda_{n,\pm}\ge 2n-4\ge4$. For $n=3$, $|\cos(3\alpha)|=|4t^3-3t|\le3t$, so both eigenvalues are at least $4$. The constant 4 is sharp uniformly as $r\downarrow0$. The quadratic form is closed by extending (6) to coefficients with $\sum n|c_n|^2<\infty$, so the spectral lower bound has no Fock or energy cutoff. This statement does not assert that every finite-energy perturbation admits a second-order entropy expansion along its ray. Nor does it assert a uniform nonlinear Taylor remainder. At $r=0$ the covariance correction is nonsmooth, and (6) is asserted only as the limit from $r>0$.

To derive (6), set $\theta=\arctan(\tanh r)$, so $\sin 2\theta=t$ and $\alpha=\pi/2-2\theta$. The two rescaled observed quadratures are at angles $\theta$ and $\pi/2-\theta$. On $n\ge3$, the first-order changes of all first and second moments vanish. Write $N=\langle v|a^\dagger a|v\rangle$ and $z=\langle v|a^2|v\rangle$. Direct differentiation of the two entropy integrals gives the quadratic coefficient

$$2N+2t\operatorname{Im}z-2\sum_{j=1}^2\int\gamma(x)\,[\operatorname{Re}R_j(x)]^2\,dx,$$

where $\gamma(x)=\pi^{-1/2}e^{-x^2}$ and $R_j$ is the perturbation-to-vacuum wavefunction ratio in the $j$th quadrature. The second variation of the short variance is $2\delta(N-\operatorname{Im}z)$, while $-\delta G'(\delta)=t$. Thus subtracting the covariance correction adds $2t(N-\operatorname{Im}z)$ and cancels the off-diagonal moment term.

The normalized Hermite polynomials are orthonormal in $L^2(\gamma)$, and the quadrature rotation multiplies $c_n$ by $e^{-in\theta_j}$. Consequently each $n$ independently contributes the two eigenvalues (6). The four Gaussian tangent directions are null and decouple from the remaining directions because $m$ vanishes on the smooth Gaussian manifold and its first variation vanishes at the squeezed vacuum. The finite-dimensional numerical check in `fock_spectrum.py` independently forms the moment correction by centered differences and agrees with (6) to the precision shown in `fock_output.txt`.

For each fixed $r>0$ and finite Fock $v$ with no $n=1,2$ component, the optimized Gaussian infidelity also obeys $D(\psi_\epsilon)=\epsilon^2\|v\|^2+o(\epsilon^2)$. Indeed, coherent-squeezed Gaussian states of fidelity tending to one with the vacuum have parameters tending to the vacuum parameters. Their smooth tangent space is exactly the $n=1,2$ space, so orthogonal projection gives the displayed second-order distance. The normalization gives $1-|\langle0|\psi_\epsilon\rangle|^2=\epsilon^2\|v\|^2/(1+\epsilon^2\|v\|^2)$. Thus the spectral gap implies a fixed-direction asymptotic ratio $\liminf_{\epsilon\to0}m(\psi_\epsilon)/D(\psi_\epsilon)\ge4$ when $v\ne0$. The optimizer and the neighborhood can depend on $r$ and $v$.

## Exact bottom of the non-Gaussian spectrum and a global upper bound

The subsequent public submission [#18478](https://github.com/OpenRSI-Foundation/physics-commons/issues/18478) claims a full proof of existence of a universal positive constant. Its supplementary calculation also gives the fixed-mode Hessian. The following exact minimization and upper bound add to that claim. We do not claim an explicit positive global lower bound.

For every $r>0$ the bottom of the non-Gaussian quadratic-form spectrum in (6) is exactly

$$L(t)=4+6t-2|4t^3-3t|=\begin{cases}4+8t^3,&0<t\le\sqrt3/2,\\4+12t-8t^3,&\sqrt3/2\le t<1,\end{cases}\qquad t=\tanh(2r).\tag{7}$$

It is attained in the $n=3$ Fock mode, and no other $n$ attains it for $t>0$. Indeed, for $n\ge4$, writing $T_n(t)=\cos(n\arccos t)$, the difference between the smaller $n$ eigenvalue and the smaller $n=3$ eigenvalue is

$$2(n-3)(1+t)-2(|T_n(t)|-|T_3(t)|)\ge 2(n-4)+2(n-3)t+2|T_3(t)|>0.$$

Here $|T_n(t)|\le1$. Thus (7) is the exact infimum on the complete form domain, not merely a numerical Fock-cutoff result. It tends to $4$ as $r\downarrow0$ and to $8$ as $r\to\infty$. It reaches its maximum $4+3\sqrt3$ at $t=\sqrt3/2$.

Let $C_*$ be the supremum of all constants valid in the original global inequality. Then

$$C_*\le4.\tag{8}$$

To prove this, in the vacuum coordinates of the previous section choose $v=e^{i\pi/4}|3\rangle$, let $r_k=1/k$ for $k\ge4$, and set $\psi_{k,\epsilon}$ to be the inverse Gaussian transform of $(|0\rangle+\epsilon v)/\sqrt{1+\epsilon^2}$. At these $r_k$, $4t_k^3-3t_k<0$, and the chosen phase is the lower eigenvector. One way to see the phase is to write the two quadrature angles as $\theta$ and $\pi/2-\theta$: the phase-dependent term is $-2\cos(2\phi-3\pi/2)\cos(3\alpha)$, which is minimized by $\phi=\pi/4$ when $\cos(3\alpha)<0$. For every fixed $k$, the smooth finite-Fock expansion and the Gaussian-manifold projection in the preceding section give

$$\lim_{\epsilon\downarrow0}\frac{m(\psi_{k,\epsilon})}{D(\psi_{k,\epsilon})}=4+8\tanh^3(2/k).$$

The states have $0<\delta<1/2$ for all sufficiently small positive $\epsilon$ at each fixed $k$. Choose $0<\epsilon_k<1/k$ small enough that the displayed ratio differs from its limit by less than $1/k$. This defines an approaching family with $m(\psi_{k,\epsilon_k})/D(\psi_{k,\epsilon_k})\to4$. Such a choice exists by the fixed-$k$ limit; we do not assert a uniform Taylor remainder or that a particular elementary choice of $\epsilon_k$ works. Combining (8) with the positive-constant existence claimed in #18478 gives $0<C_*\le4$, conditional on that proof.

The separate deterministic script `submission/sharp_gap.py` checks the minimizing phase, compares modes up to 60, and integrates the entropy for finite perturbations. This numerical check illustrates (7) and the fixed-$r$ limit; the proof above covers all modes and the infinite form domain.
