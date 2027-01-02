# Every fixed sector survives in all sufficiently large dimensions

**Theorem.** For each integer $k\ge1$ there is a finite $M_0(k)$ such that for every $M\ge M_0(k)$ and **every** real $\sigma$,

$$N_k=\mathbb E|h_k|^2-\mathbb E|h_{k-1}|^2>0.$$

The notation and reduction to $N_k$ are in [the main answer](solution.md). This is a complementary quantifier order to the eventual large-$k$ result at fixed $M$ in the [trureturing note](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/baumannkiskoltaivattay2026guecrosstalk.html). The proof gives existence of the threshold. The four-mode theorem has a separate, effective proof.

By reflection we take $t=|\sigma|\sqrt M\ge0$. Write $p_j=\sum_i e^{ijt\lambda_i/\sqrt M}$, with $\lambda_i$ the variance-one GUE eigenvalues. Algebraically,

$$\sum_{r\ge0}h_r z^r=\exp\left(\sum_{j\ge1}p_j z^j/j\right),\qquad
\partial_{\operatorname{Re} p_1}h_k=h_{k-1}. \tag{1}$$

We prove positivity along subsequences of any purported sequence of failures with $M\to\infty$. The two possibilities are a finite limit of $t$ and $t\to\infty$. The first requires attention to the zero set of the mean trace. The second works without estimating any of the means.

## 1. Elementary projection estimates

Let $\psi_n(y)=(2\pi)^{-1/4}e^{-y^2/4}\operatorname{He}_n(y)/\sqrt{n!}$ for the monic probabilists' Hermite polynomials. The projection $P$ onto indices $0,\ldots,M-1$ has kernel $K_M$. Write $Q=I-P$. The joint density is $\det[\psi_{i-1}(\lambda_j)]^2/M!$, by the Vandermonde formula and orthonormality. Expanding both determinants and integrating each column gives, for bounded $f$ and $L_f=\sum f(\lambda_i)$,

$$\mathbb E e^{z L_f}=\det_{P L^2}(I+P(e^{zf}-1)P).$$

Expanding the logarithm to second order, with polarization for complex $f$, gives

$$\operatorname{Var} L_f=\|Q f P\|_{\rm HS}^2
 =\tfrac12\iint |f(u)-f(v)|^2 |K_M(u,v)|^2\,du\,dv. \tag{2}$$

Here variance uses squared modulus. The equality of the two crossing norms follows from the normality of multiplication by $f$ and the trace of the finite compression. For real $f$ the cumulant of order $r\ge2$ satisfies

$$|\kappa_r(L_f)|\le C_r\|f\|_\infty^{r-2}\operatorname{Var} L_f. \tag{3}$$

Indeed the coefficient of $z^r$ in the log determinant is a sum over compositions $b_1+\cdots+b_l=r$ of

$$\frac{(-1)^{l-1}}{l\prod b_i!}\operatorname{Tr}(P f^{b_1}P\cdots P f^{b_l}P).$$

Replacing each trace by $\operatorname{Tr}(P f^rP)$ gives zero in total by $\log(e^z)=z$. Expand the inserted identities in the latter trace as $P+Q$. Each difference term has at least two crossing blocks. The commutator product rule bounds $\|P f^b Q\|_{\rm HS}$ and its adjoint by $b\|f\|_\infty^{b-1}\sqrt{2\operatorname{Var} L_f}$. Use the Hilbert–Schmidt trace inequality on two crossings and operator norms on the rest. Multiplying by $r!$ proves (3).

The Hermite recurrence $y\psi_n=\sqrt{n+1}\psi_{n+1}+\sqrt n\psi_{n-1}$ gives $\|Q yP\|_{\rm HS}^2=M$. Formula (2) for $f(y)=y$ follows by the same kernel integration, all moments being finite. Thus $\operatorname{Var}p_j\le j^2t^2$ by the Lipschitz bound. From (3) for real and imaginary parts, every fixed centered moment is bounded when $t$ stays bounded. Throughout, estimates for polynomials in finitely many variables follow by Hölder's inequality using these bounds at all fixed integer orders.

## 2. The bounded-$t$ inputs

Take $t\to t_0<\infty$ along $M\to\infty$. Then for each fixed $j\ge1$,

$$p_j/M\longrightarrow a_j=\frac{J_1(2jt_0)}{jt_0}\quad\text{in every fixed }L^q, \qquad a_j(0)=1. \tag{4}$$

Here $J_d(z)=\sum_{l\ge0}(-1)^l(z/2)^{2l+d}/[l!(l+d)!]$. To see (4), the normalized mean is the average over $0\le n<M$ of the diagonal matrix elements of $e^{ijt y/\sqrt M}$. For fixed power $2l$ of $y/\sqrt M$ the recurrence gives closed paths with $l$ upward and $l$ downward steps. As $n/M\to u$, the diagonal element tends to $\binom{2l}{l}u^l$, including at $u=0$ for $l>0$. Odd powers have zero diagonal. Averaging gives the additional factor $1/(l+1)$. Each degree-$r$ matrix element starting at $n\le M$ is bounded by $2^r(1+r)^{r/2}$, so after division by $r!$ and multiplication by a fixed exponential base the bound is summable. This proves the mean limit and the centered estimates give (4).

The same paths across the edge of $P$ show

$$\liminf_{M\to\infty}\operatorname{Var}p_1\ge V(2t_0),\qquad V(z)=\sum_{d\ge1}d J_d(z)^2. \tag{5}$$

For fixed $d>0$ there are $d$ starts $n=M-d,\ldots,M-1$ for the transition $n\to n+d$ when $M\ge d$. Every such element of $e^{ity/\sqrt M}$ tends to $i^dJ_d(2t_0)$, since the number of paths of length $2l+d$ is $\binom{2l+d}{l}$ and the scaled weights tend to one. The same summable bound applies. Keep finitely many $d$ in the squared crossing norm (2), and then increase the cutoff. A lower limit suffices here.

### Two strict inequalities at the Bessel zeros

If $z>0$ is a zero of $J_1$, then

$$J_1(2z)>0,\qquad V(z)>1. \tag{6}$$

Here are details to control both signs. For $u(z)=\sqrt z J_1(z)$ the series gives $u''+(1-3/(4z^2))u=0$. Write $u=R\sin\theta$, $u'=R\cos\theta$ with continuous angle starting at zero. Then $\theta'=1-3\sin^2\theta/(4z^2)$, $\theta\sim 2z/3$ at zero. The phase stays positive since its derivative is 1 at multiples of $\pi$, and $\theta<z$. For $z\le1$ use $|\sin\theta|\le z$, and above 1 use $|\sin\theta|\le1$. Integration gives $0<z-\theta(z)<3/2$. The positive zeros $j_n$ thus satisfy $n\pi<j_n<n\pi+3/2$.

At $b=10/3$ the partial sums of the series through $l=11$ and $l=10$ give lower and upper bounds for $J_0(b),J_1(b)$ by the decreasing alternating tails. They give $J_1(b)>0$, so $j_1>b$ since $j_2>2\pi$. On $[j_1,\infty)$ the coefficient in the differential equation is increasing and at least $1-3/(4b^2)$. The successive gaps $d_n=j_{n+1}-j_n$ decrease and

$$d_n\le d_1\le \pi/\sqrt{1-3/(4b^2)}< b<j_1.$$

For the comparison translate two intervals to start at zero and normalize both initial slopes to 1. If $q_2\ge q_1$ are the two equation coefficients, $(u_2'u_1-u_2u_1')'=(q_1-q_2)u_1u_2\le0$ while both solutions are positive. The higher coefficient therefore gives the earlier next zero. This proves both comparisons, including the constant-coefficient bound. Now $j_{2n}-j_n=\sum_{m=n}^{2n-1}d_m\le d_n+\sum_{m=1}^{n-1}d_m<j_n$, while $j_{2n+1}>(2n+1)\pi>2j_n$. Alternation of the sign at the simple zeros gives the first part of (6).

Differentiating the series and using $2J_d'=J_{d-1}-J_{d+1}$ yields $V'=S=\sum_{d\ge1}J_dJ_{d-1}$. The equivalent two recurrences $J_d'=J_{d-1}-dJ_d/z$ and $J_{d-1}'=(d-1)J_{d-1}/z-J_d$ give $S'+S/z=J_0^2$. Thus

$$V'(z)=\tfrac z2(J_0^2+J_1^2),\qquad
V(z)=\tfrac{z^2}2(J_0^2+J_1^2)-\tfrac z2 J_0J_1,$$

by differentiation and the values at zero. All the series converge locally with their derivatives. The same two rational truncations give $V(b)>209/200$. This proves (6). The exact comparisons are also in [constants.py](constants.py).

## 3. The bounded-$t$ conclusion, including all rates of approach to a zero

Let $m=\mathbb E p_1\in\mathbb R$. Pass to further subsequences as needed. If $|m|/\sqrt M\to\infty$, then $h_k/m^k\to1/k!$ and $h_{k-1}/m^k\to0$ in $L^2$, by (1), bounded centered moments and $|p_j|\le M$ for $j\ge2$. This includes $a_1\ne0$.

Otherwise take $m/\sqrt M\to w\in\mathbb R$. Now $a_1=0$, $a_2>0$ by (6), and

$$M^{-k/2}h_k\longrightarrow \sum_{l=0}^{\lfloor k/2\rfloor}
\frac{w^{k-2l}(a_2/2)^l}{(k-2l)!l!} \quad\text{in }L^2.$$

Only parts 1 and 2 in (1) can survive at this scale, and $M^{-k/2}h_{k-1}\to0$. The displayed polynomial is nonzero unless $k=2r+1$ and $w=0$.

In that remaining case let $A=(a_2/2)^r/r!$ and $B=(a_2/2)^{r-1}a_3/[3(r-1)!]$ for $r\ge1$, with $B=0$ at $r=0$. Then $M^{-r}h_{2r}\to A$ in $L^2$. If $|m|\to\infty$ we have $h_{2r+1}/(M^r m)\to A$. If $m\to m_0$ is bounded, then $M^{-r}h_{2r+1}=A p_1+B+o_{L^2}(1)$. Indeed the term with one singleton and $r$ pairs is the only leading term with singletons. For $l\ge2$ singletons there are at most $\lfloor(2r+1-l)/2\rfloor$ other parts, and $(1+|m|)/\sqrt M\to0$ makes their contribution $o_{L^2}(M^r(1+|m|))$. With zero singletons the only possible $r$-part term has one triple and $r-1$ pairs. Consequently in the bounded-mean case

$$\liminf M^{-2r}N_{2r+1}\ge A^2(V(2t_0)-1)+(A m_0+B)^2>0.$$

This also handles $k=1$. Every bounded-$t$ subsequence leads to strict positivity eventually.

## 4. The unbounded-$t$ conclusion via the Hermite angle

Let $X=(\operatorname{Re}p_j,\operatorname{Im}p_j)_{j=1}^k$ and let $\Sigma$ be its real covariance matrix. We claim that for fixed $k$, whenever $M,t\to\infty$ at any relative speeds,

$$\lambda_{\min}(\Sigma)\to\infty. \tag{7}$$

Use scaled coordinates $u=y/\sqrt M$. Put $f(u)=M^{1/4}\psi_M(\sqrt M u)$ and $g(u)=M^{1/4}\psi_{M-1}(\sqrt M u)$. Telescoping the Hermite recurrence gives the scaled kernel

$$\widetilde K_M(u,v)=\sqrt M K_M(\sqrt M u,\sqrt M v)
=\frac{f(u)g(v)-g(u)f(v)}{u-v}.$$

The exact derivative equations are $f'=M(g-uf/2)$, $g'=M(ug/2-f)$. On $[-1,1]$, $E=f^2+g^2-ufg$ satisfies $E'=-fg$ and $R^2/2\le E\le3R^2/2$ for $R^2=f^2+g^2$. At zero the odd Hermite function vanishes and the even one has squared value $(2\pi)^{-1/2}\binom{2n}n/4^n$ before scaling, with $2n=M$ or $M-1$. Stirling's formula gives absolute positive upper and lower bounds for $E(0)$ after scaling. Since $|E'|\le E$, $R$ is bounded above and away from zero uniformly. The polar angle $\theta$ of $(f,g)$ has $\theta'=-ME/R^2$. In particular

$$ M/2\le |\theta'|\le 3M/2,\qquad |\widetilde K_M(u,v)|=
\frac{R(u)R(v)|\sin(\theta(v)-\theta(u))|}{|u-v|}. \tag{8}$$

Take a real trigonometric polynomial $F(u)=\sum_{j=1}^k(a_j\cos(jtu)+b_j\sin(jtu))$ with $\sum(a_j^2+b_j^2)=1$. On the rectangle $-1/2\le u\le1/2$, $\delta\le h\le2\delta$ for fixed $0<\delta<1/4$, the integral of $|F(u+h)-F(u)|^2$ tends to $\delta$ as $t\to\infty$, uniformly in the coefficients. Integrate each of the finitely many frequencies in $u,h$ to see this. The integrand is at most $4k$ by Cauchy–Schwarz.

For each $u$, the set of $h$ where $|\sin(\theta(u+h)-\theta(u))|<\eta$ has length at most $C\eta\delta+C/M$ for $0<\eta<1/2$, by (8) and the length of this set in each period. Choose $\eta$ small in terms of $k$ so that for large $M,t$ at least $\delta/2$ of the squared-difference integral remains on the complement. Equations (2) and (8) give the uniform variance lower bound $c_k/\delta$ there, with $c_k>0$ independent of $\delta$. Send $\delta$ to zero after taking the lower limit. This proves (7) even when the oscillation frequencies of the two factors are comparable.

Finally set $Z=\Sigma^{-1/2}(X-\mathbb E X)$ for sufficiently large $M$. Any fixed unit direction of $Z$ is a centered statistic of variance 1 whose underlying test function has supremum norm at most $\sqrt{k/\lambda_{\min}}$. By (3), cumulants of order $\ge3$ tend to zero. Polarization and the moment–cumulant identities give convergence of every fixed joint moment to that of a standard real Gaussian vector $G$ in dimension $2k$.

On the finite space of complex polynomials of degree $\le k$, the moment Gram matrix for $G$ is positive definite. Matrix convergence gives simultaneously for all such polynomials $P$, including ones depending on $M$,

$$\tfrac12\mathbb E|P(G)|^2\le\mathbb E|P(Z)|^2\le\tfrac32\mathbb E|P(G)|^2.$$

In the orthonormal product Hermite basis the sum of the squared derivative norms of a polynomial is its squared coefficient sum weighted by total degree. Hence $\mathbb E|\partial_v P(G)|^2\le k\|v\|^2\mathbb E|P(G)|^2$. Apply this to $P(z)=h_k(\mathbb E X+\Sigma^{1/2}z)$, interpreting real coordinates as complex pairs. With $v=\Sigma^{-1/2}e_1$, (1) gives

$$\mathbb E|h_{k-1}|^2\le \frac{3k}{\lambda_{\min}(\Sigma)}\mathbb E|h_k|^2.$$

The last norm is positive by the Gram bound since $P$ is a nonzero polynomial under an invertible substitution. The factor tends to zero. This rules out the last possible sequence of failures and proves the theorem.
