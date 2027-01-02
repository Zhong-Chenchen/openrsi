# Baselines for PC-91726

These are reproductions of K. Papagiannouli, M. Romito and D. Settecasi (PRS), Theorems 3.3 and 4.1, Appendix B and Proposition D.8, in the setting of the question. We retain the discrete invariant law throughout. [arXiv:2612.45645v1](https://arxiv.org/pdf/2612.45645v1)

## Quadratic potentials

Center at the minimizer and rotate to an eigenbasis of the Hessian. Write $a_i=1-h\lambda_i$, $s_i^2=2h/(1-a_i^2)$ and $v_i=a_i^{2n}$. Summing the independent Gaussian innovations gives independent coordinates with laws $N(a_i^nx_i,s_i^2(1-v_i))$ at time $n$ and $N(0,s_i^2)$ in stationarity. Completing the square in the integral of the geometric mean of the two densities gives, for $n>0$,

$$
-\log BC=\sum_i\left[-\tfrac14\log(1-v_i)+\tfrac12\log(1-v_i/2)+\frac{v_ix_i^2}{8s_i^2(1-v_i/2)}\right].
$$

In the logarithmic part the linear term cancels and the coefficient of $v^j$ for $j\ge2$ is $(1-2^{1-j})/(4j)$. Thus, writing $S=\sum_i v_i^2$, we have $-\log BC\ge S/16$. The overlap of the laws is at most $BC$, so

$$
D_n:=\|\delta_xP^n-\widehat\pi\|_{\rm TV}\ge 1-\exp(-S/16),\qquad S\ge d(1-\beta h)^{4n}\ge d e^{-8n\beta h}.
$$

This also holds at $n=0$, when $D_0=1$. For the centered start with $\max v_i\le 1/2$, the log part divided by $v_i^2$ is at most $4[-\log(1/2)/4+\log(3/4)/2]\le1/8$. Cauchy–Schwarz applied to the difference and sum of square roots gives $D_n\le\sqrt{1-BC^2}\le\sqrt S/2$. In particular every start satisfies $8\beta h\,t(1-\epsilon)\ge\log[d/(16\log(1/\epsilon))]$. The script evaluates exact-law formulas to floating-point precision, including scalar TV by crossing the densities.

## Uniform mixing window for deterministic starts

Put $F=I-h\nabla V$, $L=1-\alpha h$, $\sigma^2=2h$, $M=\sigma^2/(1-L^2)$. The Jacobian bounds make $F$ $L$-Lipschitz. Synchronous coupling makes the kernel a strict contraction on the complete Wasserstein-2 space, hence there is an invariant law with finite second moment, and convergence to it in that metric from each point. One extra step gives TV convergence by the continuity in TV of Gaussian translation (also bounded by the translation length divided by $2\sigma$ by Pinsker). Integrating the pointwise TV convergence against any invariant probability proves uniqueness.

Every iterate $\mu_j$ from a point is the image of independent standard Gaussians by a map with squared Lipschitz constant at most $\sigma^2\sum_{i<j}L^{2i}\le M$, by unwinding the contraction and Cauchy–Schwarz. Gaussian Poincaré and the chain rule give $\operatorname{Var}_\nu g\le M\nu|\nabla g|^2$ for smooth bounded functions with bounded gradient and $\nu=\mu_j$ or $\widehat\pi$ (pass to the limit). The same proof works for bounded $C^1$ functions with bounded derivative.

For bounded measurable $f$, differentiation of the Gaussian kernel followed by projection on its linear coordinates gives

$$
|\nabla Pf|^2\le (L^2/\sigma^2)[P(f^2)-(Pf)^2].
$$

Indeed the derivative before composition with $F$ is $\sigma^{-1}\mathbb E[\xi f(F(x)+\sigma\xi)]$, and the components of $\xi$ are orthonormal and centered. By Poincaré and total variance,

$$
\operatorname{Var}_\nu Pf\le\frac{L^2}{1-L^2}(\operatorname{Var}_{\nu P}f-\operatorname{Var}_\nu Pf),
\qquad \operatorname{Var}_\nu Pf\le L^2\operatorname{Var}_{\nu P} f.
$$

At $m=t(1-\epsilon)$ normalize the common part of $\mu_m$ and $\widehat\pi$ to a probability $\rho$. Relative to each law $\nu$ its density is bounded by $1/\epsilon$, hence $\int(d\rho/d\nu-1)^2d\nu\le1/\epsilon$. For $f=\mathbf1_B$, iterating the last variance bound gives $\operatorname{Var}_\nu(P^k f)\le L^{2k}/4$. Thus $|(\rho-\nu)P^k f|\le L^k/(2\sqrt\epsilon)$. Adding the two bounds yields $D_{m+k}\le L^k/\sqrt\epsilon$. This implies, in particular, the published window

$$
t(\epsilon)-t(1-\epsilon)\le\left\lceil\frac{3}{\alpha h}\log\frac1\epsilon\right\rceil.
$$

The same calculation allows $3/2$ in place of $3$ by keeping $L^k\le e^{-\alpha hk}$. No reversibility enters this calculation. Hence it suffices to prove $\alpha h\,t(1-\epsilon)\to\infty$ for each fixed $0<\epsilon<1/2$. The quadratic bound above gives this when $\beta/\alpha=o(\log d)$.
