# A counterexample to deterministic-start cutoff for the unadjusted Langevin algorithm

**Physics Commons PC-91726.** The answer is **no**, even at the minimum. This resolves the question in the negative and disproves Conjecture 5.1 of Papagiannouli, Romito and Settecasi (PRS). [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/) · [PRS, arXiv:2612.45645v1](https://arxiv.org/pdf/2612.45645v1)

## 1. Statement and mechanism

**Theorem.** In dimension $D=d+1$ there are $C^\infty$ potentials with unique minimum at zero, Hessians between $\alpha_D I$ and $\beta_D I$, and

$$
 h=7/32,\qquad h\beta_D=9/20,\qquad
 \beta_D/\alpha_D=O(\sqrt{\log D}),
$$

for which the chain $X_{n+1}=X_n-h\nabla V_D(X_n)+\sqrt{2h}\,\xi_n$ with i.i.d. standard Gaussian noises and $X_0=0$ satisfies

$$
 \liminf_{D\to\infty}\frac{t_D(1/1000)}{t_D(999/1000)}\ \ge\ 2.
$$

Here $t_D(u)$ is the first integer time at which TV distance to the **discrete invariant law** is at most $u$, with TV equal to the supremum over events. All assertions about the construction below are for sufficiently large $d$. Arbitrary finitely many initial dimensions can use the unit quadratic with $\alpha_D=\beta_D=1$.

The main step is a fast $d$-dimensional block that mixes from its minimum in $O(\sqrt{\log d})$ steps at fixed conditioning. A quadratic block would retain a width deficit for order $\log d$ steps. Here a small gradient correction changes the *shape* of the one-coordinate quantile error. Starting in the width direction, the error passes through successively higher Hermite modes. Gaussian smoothing damps mode $j$ by a factor $a^{j+1}$ per step, with $a=3/4$. The resulting product is exponentially small in the square of the number of modes traversed. One independent slow coordinate then gives a nonvanishing relative window.

The index of the current mode is used only to design a list of points and gradients. The implemented update uses **a single time-independent potential**. We specify gradients on the permutation orbits of representative ordered samples, interpolate, and smooth. Sampling fluctuations cost only $O(\sqrt{\log d})$ in unnormalized Euclidean distance, which a further $O(\sqrt{\log d})$ ordinary contractions erase. This comparison also controls the discrepancy between the actual stationary law and a product Gaussian.

Use the following constants throughout. Logs are natural.

$$
 a=3/4,\quad \sigma=\sqrt{2h}=\sqrt{1-a^2},\quad
 M=1/5,\quad L=a+M=19/20,\quad
 m=\lceil\sqrt{\log d}\rceil,\quad N=200m,\quad J=10000,\quad
 n_*=N+J(m-1).
$$

Write $\gamma$ for the standard normal law on the line, $\varphi,\Phi$ for its density and CDF, and $z$ for the identity function in $L^2(\gamma)$. A quantile $q$ in this proof takes a **normal** argument, so $q=F^{-1}\circ\Phi$ for a CDF $F$. For Euclidean vectors use $|\cdot|$, and for functions use $\|\cdot\|_2$ in $L^2(\gamma)$.

## 2. The ideal path of quantile errors

Let $H_k$ be the normalized probabilists' Hermite polynomial, so

$$
 e^{tx-t^2/2}=\sum_{k\ge0}H_k(x)t^k/\sqrt{k!}.
$$

These are orthonormal by integrating the product of two generating functions. Write $e_j=-H_j$ for $j\ge1$, in particular $e_1=-z$. Let $\mathcal D e_j=a^{j+1}e_j$. Section 3 derives this multiplier for the linearized quantile update.

The ideal input at time $i$ is $z+r_i u_i$ and its desired gradient correction is $r_i k_i$. First use $N$ ordinary autoregressive steps from zero. For $0\le i\le N$ put

$$
 r_i=1-\sqrt{1-a^{2i}},\qquad u_i=e_1,
$$

and set $k_i=0$ for $i<N$. This gives $r_{i+1}/r_i\le a^2$ for $i<N$, by rationalizing the numerator. At $i=N$ start the following rotations.

For each $j=1,\dots,m-1$, take $J$ steps in the plane $(e_j,e_{j+1})$. At $i=N+(j-1)J+\ell$, $0\le\ell<J$, set $\eta=\pi/(2J)$, $\theta=\ell\eta$, $\psi=\theta+\eta$, and

$$
 u_i=\cos\theta\,e_j+\sin\theta\,e_{j+1},\qquad
 v_i=-\sin\theta\,e_j+\cos\theta\,e_{j+1},\qquad
 u_{i+1}=\cos\psi\,e_j+\sin\psi\,e_{j+1}.
$$

The endpoints agree at changes of plane. Put

$$
 b_i=\frac{\cos\theta\sin\psi-a\sin\theta\cos\psi}
 {a\cos\theta\cos\psi+\sin\theta\sin\psi},\quad
 w_i=u_i+b_i v_i,\quad k_i=a b_i v_i,
 \qquad c_i=\|\mathcal D w_i\|_2,\quad r_{i+1}=c_i r_i.
$$

The coordinates of $w_i$ are proportional with positive constant to $(a\cos\psi,\sin\psi)$, since its projection on $u_i$ is one. Hence $\mathcal D w_i=c_i u_{i+1}$. The following bounds are uniform over the path.

$$
 \begin{gathered}
 \|u_i\|_2=1,\quad \langle k_i,u_i\rangle=0,\quad \|k_i\|_2\le K=0.12,\\
 \|u_{i+1}-u_i\|_2\le 10^{-3},\qquad \|k_{i+1}-k_i\|_2\le 10^{-3}\quad\text{when defined},\\
 a^{m+1}\le c_i\le a^{j+1}\sqrt{1+0.16^2}<\min(0.6,a^j)\quad\text{on plane }j.
 \end{gathered} \tag{1}
$$

Indeed with $C=\cos\theta$, $S=\sin\theta$, $t=\tan\eta$, the quotient for $b$ becomes

$$
 b=\frac{(1-a)CS+(C^2+aS^2)t}{aC^2+S^2+(1-a)CSt}.
$$

It is between zero and $(1-a)/(2\sqrt a)+t/a<0.16$, using $aC^2+S^2\ge2\sqrt a CS$. Each numerator and denominator has derivative in $\theta$ of magnitude at most $(1-a)(1+t)$ and the denominator is at least $a$, so $|b'|<1$. Within a plane use $\|v'\|_2=1$. At a junction the last $b$ is $t$ and the first in the next plane is $t/a$, so the jump in $k$ is bounded by $(1+a)t$. The initial jump is at most $t$. The bounds for $c_i$ follow from the two diagonal entries of $\mathcal D$ and $\|w_i\|_2=\sqrt{1+b_i^2}$. In particular,

$$
 r_N\le a^{400m}\le e^{-115m},\qquad
 r_{n_*}\le a^{Jm(m-1)/2}=o(d^{-1}). \tag{2}
$$

For the last assertion use $\log d\le m^2$ and $J|\log a|/2>1$.

## 3. Realizing the path with scalar probability laws

The next construction is an auxiliary process with independent coordinates. Its scalar update maps the current quantile $q_i$ to $a p_i$, then adds $\sigma$ times a fresh standard normal. The exact quantile of the result is called $q_{i+1}$. Initially $q_0=0$. For $i<N$ take $p_i=q_i$, so $q_i=\sqrt{1-a^{2i}}\,z$ through $i=N$. We will choose $p_i$ on the rotations. Define $g_i=a(p_i-q_i)$.

### 3.1 A uniform quantile estimate

For bounded, centered $B$ under $\gamma$ let

$$
 \mathcal T B(x)=-\frac{\int_{-\infty}^x B(y)\varphi(y)\,dy}{\varphi(x)}.
$$

For $\delta=r\|B\|_\infty$ sufficiently small, the quantile $Q$ of $(1+rB)\gamma$ satisfies, with absolute constants,

$$
 \|Q-z-r\mathcal T B\|_\infty\le C_0\delta^2,\qquad
 \|Q'-1\|_\infty\le C_0\delta. \tag{3}
$$

The derivative bound is understood almost everywhere, with $Q$ locally absolutely continuous. To see this, write $y=Q(x)$. Both the lower and upper Gaussian tail probabilities at $y$ divided by their counterparts at $x$ lie in $[(1+\delta)^{-1},(1-\delta)^{-1}]$. On $|x|\le1$, the inverse function estimate on a fixed compact interval gives $|y-x|=O(\delta)$. For $x\ge1$ and small $\delta$ one has $y>0$, and $\varphi(s)/(1-\Phi(s))\ge s$ for $s>0$ by integration of $u\varphi(u)$ over $u\ge s$. Integrating this logarithmic derivative gives $|y^2-x^2|=O(\delta)$, and reflection gives the other tail. Thus $|y-x|=O(\delta)$ uniformly and $\varphi(s)/\varphi(x)=1+O(\delta)$ between $x$ and $y$. The derivative formula $Q'(x)=\varphi(x)/[(1+rB(y))\varphi(y)]$ proves the slope assertion. Finally

$$
 \Phi(y)-\Phi(x)=-r\int_{-\infty}^y B\varphi.
$$

Replacing the left side by $(y-x)\varphi(x)$ and the upper endpoint on the right by $x$ costs $O(\delta^2\varphi(x))$ in total. This proves (3).

The generating function gives $(H_j\varphi)'=-\sqrt{j+1}H_{j+1}\varphi$, whence $\mathcal T H_{j+1}=H_j/\sqrt{j+1}$. We will use $\|\mathcal T B\|_2\le\|B\|_2$ also for centered sums of bounded functions and polynomials. Indeed $f=\mathcal T B$ satisfies $B=xf-f'$ and

$$
 \int B^2\,d\gamma=\int (f^2+(f')^2)\,d\gamma
$$

by integration by parts. The boundary terms vanish since the bounded part, after centering, gives $f=O(1/|x|)$ in the tails and the centered polynomial part gives a polynomial.

Let $P_a B(x)=\mathbb E B(ax+\sigma Z)$ for $Z\sim\gamma$. This operator contracts $L^2(\gamma)$ and $L^\infty$ by Jensen and preserves centering. The jointly Gaussian pair $(Z_0,a Z_0+\sigma Z_1)$ for independent standard normals is exchangeable, so the scalar update from $(1+rB)\gamma$ by $x\mapsto ax+\sigma Z_1$ has density $1+rP_a B$ relative to $\gamma$. The generating function gives $P_a H_l=a^l H_l$. This symmetry is used **only for the auxiliary scalar Gaussian transition**.

### 3.2 Bounded density perturbations

On rotation step $i$ write $w_i=\sum_{l=j}^{j+1}w_{il} e_l$. Define

$$
 B_i^0=-\sum_{l=j}^{j+1}w_{il}\sqrt{l+1}\,H_{l+1},\qquad
 B_i(x)=B_i^0([x]_R)-\mathbb E B_i^0([Z]_R),\quad R=10\sqrt m,
$$

where $[x]_R=\min(R,\max(-R,x))$. Then $\mathcal T B_i^0=w_i$ and $\mathcal T P_a B_i^0=\mathcal D w_i$. Uniformly over all rotation steps, for large $m$,

$$
 \|B_i\|_\infty\le e^{20m},\qquad
 \|B_i-B_i^0\|_2\le e^{-5m}. \tag{4}
$$

For detail, bounding the coefficient in the generating function on the complex circle of radius $\sqrt l$ gives $|H_l(x)|\le e^{\sqrt l|x|+l/2}$ since $\sqrt{l!}\le l^{l/2}$. The bound includes $l=0$ directly. For $l\le m+1\le2m$ on $[-R,R]$ this is at most $e^{16m}$. For $|x|\ge R$ the squared bound times the Gaussian density is at most $e^{-0.19x^2}$, since $2\sqrt{2m}|x|+2m\le(2\sqrt2/10+0.02)x^2$. The same envelope bounds the squared clipped polynomial times that density in the tails. Integration, taking square roots and allowing for the $O(\sqrt m)$ coefficients and centering proves (4). Also $H_l'=\sqrt l H_{l-1}$, so every clipped $H_l([\cdot]_R)$ here is $e^{20m}$-Lipschitz for large $m$.

Choose $p_i$ to be the quantile of $(1+r_i B_i)\gamma$. This is a strictly positive probability density relative to $\gamma$ by (2) and (4), and $q_{i+1}$ is the quantile of $(1+r_i P_a B_i)\gamma$. Formula (3) and contraction of $\mathcal T$ give

$$
 \begin{aligned}
 \|p_i-z-r_iw_i\|_2 &\le r_i e^{-5m}+C_0r_i^2e^{40m},\\
 \|q_{i+1}-z-r_{i+1}u_{i+1}\|_2 &\le r_i e^{-5m}+C_0r_i^2e^{40m}.
 \end{aligned} \tag{5}
$$

Even divided by $r_{i+1}$ the right side tends uniformly to zero, by $c_i\ge a^{m+1}$ and (2). Thus, including the exact prefix,

$$
 q_i=z+r_i(u_i+o_{L^2}(1)),\qquad
 g_i=r_i(k_i+o_{L^2}(1)). \tag{6}
$$

Here and below errors are uniform over the indicated indices. The statement for $q_i$ includes $n_*$, and that for $g_i$ ends at $n_*-1$. Errors do not accumulate in (5), since each pre-noise law is specified directly and its transport uses the actual preceding marginal. On rotation inputs $q_i'$ and $p_i'$ are $1+o(1)$ uniformly by (3) and the explicit $q_N$. Consequently $M q_i\pm g_i$ are increasing there. They are nondecreasing on the prefix, including the constant first state. All $q_i,p_i$ are 2-Lipschitz as functions of the normal argument.

## 4. Discretizing quantiles and controlling sampling noise

Let $I_l=((l-1)/d,l/d)$ and let $A_d f$ be the vector with entries $d\int_{I_l} f(\Phi^{-1}(s))\,ds$, $1\le l\le d$. Write $\Pi_d f$ for the corresponding cell-constant function of the normal argument. This is orthogonal projection in $L^2(\gamma)$, and $|A_df|=\sqrt d\,\|\Pi_df\|_2$.

**Ordered sample estimate.** For i.i.d. $Z_l\sim\gamma$, order them as $Z_{(l)}$. If $f$ is $B$-Lipschitz, then

$$
 \mathbb E\sum_{l=1}^d |f(Z_{(l)})-(A_df)_l|^2\le C B^2\log(ed),\qquad
 \|z-\Pi_d z\|_2^2\le C\log(ed)/d. \tag{7}
$$

To prove this, put $U_{(l)}=\Phi(Z_{(l)})$ and let $S_l$ be independent uniform points in their respective cells, independent of the sample. For $0<u,v<1$ the Gaussian tail estimate used in (3), together with boundedness on a central interval, gives

$$
 |\Phi^{-1}(u)-\Phi^{-1}(v)|\le C\left(\left|\log\frac uv\right|+\left|\log\frac{1-u}{1-v}\right|\right)
$$

by integrating $(\Phi^{-1})'(s)\le C/[s(1-s)]$. The beta density of the $l$th uniform order statistic gives $\mathbb E U_{(l)}^t=\prod_{k=l}^d k/(k+t)$ for $t$ near zero (integrate the density proportional to $s^{l-1}(1-s)^{d-l}$). Differentiating its log gives

$$
 \mathbb E\log U_{(l)}=-\sum_{k=l}^d k^{-1},\qquad
 \operatorname{Var}\log U_{(l)}=\sum_{k=l}^d k^{-2}\le 2/l.
$$

The mean differs from $\log(l/d)$ by at most $1/l$ by integral comparison. For $l\ge2$, $|\log S_l-\log(l/d)|\le 2/l$, and for $l=1$ the squared difference has expectation 2. Reflecting the same estimates for $1-U_{(l)}$ and $1-S_l$ gives

$$
 \mathbb E|Z_{(l)}-\Phi^{-1}(S_l)|^2\le C(1/l+1/(d+1-l)).
$$

The sum is $O(\log(ed))$. Conditional Jensen gives the first bound in (7). The cell mean minimizes squared error among constants, so using the independent $Z_{(l)}$ as a candidate cell value proves the other bound after division by $d$.

For $l\le m+1$, approximate $H_l$ first by the clipped function in Section 3.2. Its cell projection error is at most $e^{20m}\|z-\Pi_d z\|_2$, by using the clipped function evaluated at the cell mean as a candidate constant. The clipping error tends uniformly to zero by the same tail estimate as (4). Since $\log d>(m-1)^2$, we have

$$
 \max_{l\le m+1}\|(I-\Pi_d)H_l\|_2=o(1). \tag{8}
$$

In particular projecting (6) changes the normalized deviations by $o(1)$ in $L^2$, **relative to their own radii**. The common center for the projected states is $A_d z$, so projection of the center incurs no error in differences.

## 5. One gradient map for all times

Use the sorted data

$$
 x_i=A_d q_i,\qquad y_i=A_d g_i\qquad(0\le i<n_*),\qquad
 x_\infty=A_d z,\quad y_\infty=0.
$$

Include *every* simultaneous coordinate permutation of every pair $(x_i,y_i)$. In particular $(0,0)$ is included. We require function value zero and gradient $y_i$ at each $x_i$. A sufficient condition, proved below, for a function $G$ with $M$-Lipschitz gradient is that for every two data pairs $(x,y),(x',y')$,

$$
 |y-y'|^2+2M|\langle y+y',x-x'\rangle|\le M^2|x-x'|^2. \tag{9}
$$

### 5.1 Verification of all pair inequalities

First match sorted coordinates. Identify vectors divided in norm by $\sqrt d$ with the corresponding cell functions. By (6)–(8), after subtraction of the common center the data equal $(r_i u_i,r_i k_i)$ up to $o(r_i)$ in both components, with zero error at the center. For two finite indices $i<i+p$, write $r=r_i$, $s=r_{i+p}\le 0.6^p r$. For the ideal data let $X=r u_i-s u_{i+p}$ and $Y=r k_i-s k_{i+p}$. By (1),

$$
 \begin{aligned}
 \|X\|_2&\ge r-s,\\
 \|Y\|_2&\le K(r-s)+10^{-3}ps,\\
 |\langle r k_i+s k_{i+p},X\rangle|&\le 2 K\,10^{-3}p r s .
 \end{aligned}
$$

The last bound uses orthogonality at both endpoints and $\|u_{i+p}-u_i\|_2\le10^{-3}p$. Since $r-s\ge0.4r$ and $p\,0.6^p\le\sum_{n\ge1}n\,0.6^n=3.75$, the second right side is at most $0.13(r-s)$ and the third at most $0.006(r-s)^2$. Thus the left side of (9), in the scaled ideal variables, is at most

$$
 (0.13^2+2M\cdot0.006)(r-s)^2 < M^2(r-s)^2.
$$

For the center use $s=0$ and orthogonality. The strict margin is uniform after division by $r^2$, so the $o(r)$ perturbations preserve (9) for all distinct labels at once. This includes pairs crossing the junction with the prefix. Identical sorted labels give equality.

To check independent permutations, expand the right side minus the left side for either sign of the absolute value. The only terms depending on the matching combine into

$$
 -2\langle Mx\mp y, Mx'\pm y'\rangle.
$$

Both vectors in this inner product are sorted in the original matching by the monotonicity at the end of Section 3 and by cell averaging. Their scalar product is maximal in that matching by rearrangement (exchanging an inverted pair cannot decrease it). This proves (9) for the whole data set. It also forces coinciding points to have equal gradients.

### 5.2 Explicit interpolation and smoothing

Index the full finite data set by $s$. Put $h_s=M|x_s|^2/2$, $p_s=M x_s+y_s$ (local symbols for this interpolation only). By expansion, (9) implies

$$
 h_t\ge h_s+\langle p_s,x_t-x_s\rangle+|p_t-p_s|^2/(4M)
$$

for every ordered pair. Define

$$
 \Psi(p)=\max_s\{\langle p,x_s\rangle-h_s+|p-p_s|^2/(4M)\},\quad
 H(x)=\sup_p\{\langle p,x\rangle-\Psi(p)\},\quad
 G(x)=H(x)-M|x|^2/2. \tag{10}
$$

At $p_s$ the $s$th term attains the maximum, so $x_s$ is a subgradient of $\Psi$ there. Each quadratic has Hessian $I/(2M)$, hence $\Psi$ is $1/(2M)$-strongly convex. The supremum defining $H$ has a unique maximizer $p(x)$ by coercivity and strict convexity. Strong convexity applied in both directions to the subgradients $x,x'$ at $p(x),p(x')$ gives

$$
 \langle p(x)-p(x'),x-x'\rangle\ge |p(x)-p(x')|^2/(2M).
$$

Thus $p$ is Lipschitz. Bounding $H(x')-H(x)$ by the affine increments with slopes $p(x)$ and $p(x')$ shows $\nabla H=p$. We have $p(x_s)=p_s$, $H(x_s)=h_s$, and expansion of $|p(x)-p(x')-M(x-x')|^2$ gives $\operatorname{Lip}(\nabla G)\le M$. This proves the interpolation assertion. The maximum over all permutations makes $G$ permutation invariant.

With $Z\sim\gamma^{\otimes d}$, define

$$
 G_0(x)=\mathbb E G(x+d^{-1}Z),\qquad
 \widetilde G(x)=G_0(x)-\langle\nabla G_0(0),x\rangle.
$$

The at-most-quadratic growth of $G$ permits Gaussian convolution and differentiation. The result is smooth, with $\nabla\widetilde G(0)=0$ and

$$
 \operatorname{Lip}(\nabla\widetilde G)\le M,\qquad
 \sup_x |\nabla\widetilde G(x)-\nabla G(x)|\le 2M/\sqrt d=:\rho_d. \tag{11}
$$

Indeed each of the smoothing and centering operations costs at most $M\mathbb E|Z|/d$ since $\nabla G(0)=0$.

Define the fast potential and its noiseless map by

$$
 V^{\rm f}(x)=\frac{(1-a)|x|^2/2-\widetilde G(x)}h,
 \qquad F(x)=x-h\nabla V^{\rm f}(x)=a x+\nabla\widetilde G(x).
$$

Every eigenvalue of $DF$ belongs to $[a-M,a+M]=[11/20,19/20]$. Hence $h\nabla^2 V^{\rm f}$ has spectrum in $[1/20,9/20]$. In particular $F$ is $L$-Lipschitz and the minimum of $V^{\rm f}$ is zero in position. Equations (1)–(11) specify the construction by finite-dimensional operations, one-dimensional laws and a Gaussian convolution. Efficiency of evaluating the large maximum in (10) is immaterial to existence.

## 6. From the auxiliary process to actual TV mixing

Let $P$ denote the fast kernel $x\mapsto F(x)+\sigma Z$ and let $\pi_{\rm f}$ be its invariant law. It exists and is unique by contraction, as in the window derivation in [baseline.md](baseline.md). Write $W_2$ for quadratic Wasserstein distance with the usual unnormalized Euclidean norm. By using the same noise in the two updates,

$$
 W_2(\mu P,\nu P)\le L W_2(\mu,\nu).
$$

Let $\nu_i$ be the product law of $d$ independent copies of $q_i(Z_1)$ for $Z_1\sim\gamma$, and $\Gamma=\gamma^{\otimes d}$. The following one-step estimates hold with one absolute constant independent of $i,d$.

$$
 W_2(\nu_i P,\nu_{i+1})\le C\sqrt{\log(ed)},\qquad
 W_2(\Gamma P,\Gamma)\le C\sqrt{\log(ed)}. \tag{12}
$$

For the first, take $Z\sim\Gamma$, apply scalar functions coordinatewise and put $U=q_i(Z)$. Sort by the normal arguments using a permutation matrix $S$ with $SZ=(Z_{(1)},\ldots,Z_{(d)})$. The data contain $(S^{-1}x_i,S^{-1}y_i)$, so

$$
 |F(U)-a p_i(Z)|\le M|SU-x_i|+\rho_d+|y_i-Sg_i(Z)|.
$$

Use (7) for $q_i$ and $g_i=a(p_i-q_i)$, which have uniformly bounded Lipschitz constants. The $L^2$ norm of the right side is $O(\sqrt{\log(ed)})$. Adding the same independent noise produces the two required laws, even at the constant initial quantile. For the second estimate use $q=p=z$, $g=0$ and the permuted equilibrium data. In particular the error involves $|SZ-A_d z|$, and the residual $\rho_d$ is included at equilibrium too.

The triangle inequality, contraction and (12) give

$$
 W_2(\delta_0P^{n_*},\nu_{n_*})\le \frac{C\sqrt{\log(ed)}}{1-L},\qquad
 W_2(\pi_{\rm f},\Gamma)\le \frac{C\sqrt{\log(ed)}}{1-L}.
$$

For the latter, apply invariance and absorb $L W_2(\pi_{\rm f},\Gamma)$ on the left. Moreover

$$
 W_2(\nu_{n_*},\Gamma)\le \sqrt d\,\|q_{n_*}-z\|_2\le(1+o(1))\sqrt d\,r_{n_*}=o(1)
$$

by (2) and (5). Thus $W_2(\delta_0P^{n_*},\pi_{\rm f})=O(\sqrt{\log(ed)})$. After $m$ more steps this is $O(L^m\sqrt{\log(ed)})=o(1)$. Equal-covariance Gaussian kernels satisfy

$$
 \|\mu P-\nu P\|_{\rm TV}\le \frac{L}{2\sigma}W_2(\mu,\nu)
$$

by integrating the Gaussian translation bound (Pinsker, or the one-dimensional crossing formula) over a coupling. Consequently

$$
 \sup_{n\ge n_*+m+1}\|\delta_0P^n-\pi_{\rm f}\|_{\rm TV}=o(1). \tag{13}
$$

Only the last step uses TV regularization. The estimate on the invariant law in (12) does not require its density or detailed balance.

## 7. A slow coordinate and the failure of cutoff

Put $T=8(J+201)m$, $b=1-1/T$ and take

$$
 V_D(x,s)=V^{\rm f}(x)+\frac{s^2}{2hT},\qquad
 \alpha_D=\frac1{hT},\qquad \beta_D=\frac{9}{20h}.
$$

The Hessian bounds follow from Section 5, $h\le1/(2\beta_D)$, and $\kappa_D=9T/20=O(\sqrt{\log D})=o(\log D)$. The added coordinate is independent and evolves by $s\mapsto bs+\sigma Z_1$. Starting at the joint minimum $(0,0)$, its law divided in scale by the stationary standard deviation $\sigma/\sqrt{1-b^2}$ is $N(0,1-b^{2n})$. The joint invariant law is the product by independence and uniqueness.

Write $D_n$ for joint TV. It is at least the scalar TV by projection and at most the sum of the two marginal TVs by the product triangle inequality. Since $n_*+m+1\le (J+201)m$, (13) gives for $s=1/4,1/2$,

$$
 D_{sT}\longrightarrow \|N(0,1-e^{-2s})-N(0,1)\|_{\rm TV}.
$$

Both observation times are integers. The limits follow from $b^{2sT}\to e^{-2s}$ and continuity in TV of nondegenerate Gaussian densities. At $s=1/4$, the limiting variance $q=1-e^{-1/2}>1/4$ lies below 1. The squared affinity is $2\sqrt q/(1+q)>1/2$, so the limit is at most $1/\sqrt2<999/1000$. At $s=1/2$ the limiting TV is at least $1-\exp(-e^{-2}/16)>1/1000$ by the scalar affinity bound in [baseline.md](baseline.md) (already $e<3$ suffices). Therefore, eventually,

$$
 t_D(999/1000)\le T/4,\qquad t_D(1/1000)>T/2.
$$

TV is nonincreasing under a Markov kernel and the initial distance is one, so the denominator is positive. This proves the theorem.

## 8. Scope

The construction disproves the universal quantifier over deterministic starts with a sequence of exact minimizers. A single fixed admissible step suffices. If prescribed positive steps $h'_D$ are desired, put $c_D=\sqrt{h'_D/h}$ and replace the potential by $V_D(\cdot/c_D)$. The new chain started at zero is the previous one multiplied in space by $c_D$, so the Hessian bounds scale by $c_D^{-2}$, $h'_D\beta'_D=h\beta_D$, the condition number is unchanged and all TV distances are identical. This covers arbitrarily small steps under the problem's dimension-dependent curvature bounds.

The PRS window estimate is compatible with this example. The slow coordinate gives a window of order $1/(\alpha_Dh)=T$ on the same scale as the joint mixing time at fixed accuracy. The fast block alone has uniformly bounded conditioning and mixes much sooner than a comparable quadratic from its minimum. Whether all **bounded-condition-number** sequences have cutoff is a separate question. The construction uses dimension-dependent interactions with no dimension-uniform bounds on derivatives above the Hessian, as permitted by the question.
