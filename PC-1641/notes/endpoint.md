# A one-point law forced by simultaneous bounded transfers

This extends the [sharp-window comparison](sharp.md) to the case where the retained fraction of enstrophy tends to one. It links a signed transfer obstruction to a possible atom in the probability distribution of normalized vorticity, including its mass. The proof uses the unprojected stationary equation, additive homogeneous noise, uniform linear drag and ordinary viscosity. The torus is $[0,2\pi)^2$ and the vorticity has zero spatial mean. Use $E$ for the stationary and spatial mean. Assume the integrations in [the white-noise budgets](white.md), stationary Itô identities below and the necessary finite moments are justified. In particular assume finite moments through order six for the claims about C.

## 1. Statement for a fixed forcing scale

Put $M=E\omega^2$, $q=\sum q_k$, $A=6qM$, and define

$$
 x=\alpha M/q,\qquad y=\nu K^2 M/q,\qquad
 v=\frac{2\nu E|\nabla\omega|^2}{q}=1-2x,\qquad
 Y=\omega/\sqrt M,\qquad F=E Y^4 .
$$

Consider a sequence of solutions with the forced modes in $1\le |k|\le k_f$ for a fixed finite $k_f$, $K\to\infty$ and $y\to0$. For the sharp comparison take $0<L<K$, $(1+L)L/K\to0$. The proof works whenever the low-tail estimate $\tau_{L,K}$ in (14) of the window theorem tends to zero. Define the two-sided window statistic with only the indicated *directions* counted,

$$
 p_{L,K}=\sup_{L\le j\le K}\max\{0,\Pi_{S_{P_j}}/A,-\Pi_{B_{P_j}}/A\}.
$$

**Necessary law.** If $p_{L,K}\to0$, then on every subsequence for which $v\to v_0$ one has $0\le v_0\le 1-k_f^{-2}$ and

$$
\boxed{\quad Y\ \Longrightarrow\ v_0\,\delta_0+(1-v_0)\,\mathcal N\!\left(0,\frac{1}{1-v_0}\right),\qquad
 F\longrightarrow\frac{3}{1-v_0}.\quad} \tag{16}
$$

Here convergence is in law for the spatially sampled, stationary one-point vorticity. The same hypothesis implies $M(K)/M\to1$ and $2\Pi_{Z_{P_K}}/q\to v_0$ on the subsequence, with $Z=E\omega^2/2$. The coefficient of the possible atom is thus the limiting fraction of enstrophy input exported beyond $K$. At Gaussian width $K$ one also has $\Pi_{C_{H_K}}/A\to0$. If the sharp C export at $K$ is $o(A)$ as well, then $E|\omega-P_K\omega|^4/M^2\to0$.

In particular, assume a uniformly positive direct enstrophy flux fraction at $K$ and **no concentration of normalized vorticity near zero**, in the precise sense

$$
 \liminf 2\Pi_{Z_{P_K}}/q>0,\qquad
 \lim_{s\downarrow0}\limsup\Pr(|Y|\le s)=0 .
$$

Then $\liminf p_{L,K}>0$. A uniformly bounded density near zero suffices for the second condition. The conclusion also follows if all possible limits in (16) with the required atom mass are excluded by other one-point data. For example, $\limsup F\le3$ and a strictly positive limiting direct enstrophy flux fraction suffice. If $qM\to\infty$, the result excludes simultaneous uniformly bounded sharp B and S mean plateaus on these windows. There is no assumption about the size of C, or about a prescribed direction of either of the two measured transfers. The obstruction permits a large positive S export, a large negative B export, or both.

For a Gaussian-only version replace $p_{L,K}$ by $\max(0,\Pi_{S_{H_K^2}}/A,-\Pi_{B_{H_K}}/A)$, omit the window and set the tail error to zero. The entire argument below applies with the Gaussian $G(k)=\exp(-|k|^2/K^2)$.

## 2. Quantitative connection to the fourth-order viscous loss

Define

$$
 \theta=\frac{2\nu E[\omega^2|\nabla\omega|^2]}{qM}
       =1-\frac23 x F,\qquad
 \ell_f^2=\frac1q\sum_{k\ne0}\frac{q_k}{|k|^2} .
$$

The equality for $\theta$ is the global fourth-moment budget. In particular $0\le\theta\le1$. The stationary energy balance is

$$
 \ell_f^2/2=\alpha E|u|^2/q+\nu M/q\le x+y/K^2.
$$

Here $u$ denotes the mean-zero Biot–Savart velocity. Thus $x\ge1/(2k_f^2)-y/K^2$ is bounded below for large $K$, and $F\le 3/(2x)$. These two elementary bounds avoid an assumed flatness bound in this limit. The enstrophy balance gives $x\le 1/2$.

Let $G$ be the compact overlap multiplier in [the sharp-window theorem](sharp.md), $H=\sqrt G$, and set $c=q_G/q$, $r=M_G/M$. Use $\lambda$, $s$, $b$, $e_*$ and $\mathscr D=e_*+2s-b$ as in the [paired estimate](white.md). With $z=4(1-c)+7(p_{L,K}+\tau_{L,K})$ we have

$$
 \tfrac43 x(1-r)^2\le\mathscr D\le z,\qquad
 r\le\lambda+2z/7+\sqrt{2z},\qquad
 \lambda\le1-\theta+\tfrac12 yF .
$$

The first bound uses only the drag on the squared increment and Jensen. The second is the pair Gram inequality. The last follows from $B_H\le E\omega^4$ and $|k|^2G_k\le K^2$. For the Gaussian the same three inequalities hold with $\tau=0$ and the same upper constant. Hence whenever $x>0$,

$$
\boxed{\quad 1-r\le\sqrt{3z/(4x)},\qquad
 \theta\le\sqrt{3z/(4x)}+\sqrt{2z}+2z/7+yF/2 .\quad} \tag{17}
$$

As $p_{L,K}\to0$, the noise loss $1-c$ and the tail error also tend to zero. Thus $r\to1$ and $\theta\to0$. For the compact multiplier $r\le M(K)/M$. For the Gaussian, $1-M(K)/M\le (1-r)/(1-e^{-1})$. In either case the resolved enstrophy fraction tends to one. Since $K$ eventually contains the force, the normalized sharp enstrophy export is

$$
 \frac{2\Pi_{Z_{P_K}}}{q}=1-2x\frac{M(K)}M-\frac{2\nu}{q}\sum_{|k|\le K}|k|^2m_k .
$$

The last term is in $[0,2y]$, so the difference from $v$ tends to zero. These estimates use small $y$ at the chosen radius. The stronger interior result of the window theorem uses no such hypothesis.

## 3. One-point identity and a finite test

Write $\mathsf P$ for the law of $Y$ and define the nonnegative finite measure $\mu$ by

$$
 \int g\,d\mu=\frac{2\nu}{q}E[g(Y)|\nabla\omega|^2] .
$$

Its total mass is $v$ and its second moment is $\theta$. For smooth $f$ with bounded first and second derivatives, spatial advection integrates to zero. Apply the stationary Itô identity to $f(Y)$ and integrate viscosity by parts. This gives

$$
 \int f''\,d(\mathsf P-\mu)=2x\int y' f'(y')\,d\mathsf P(y') .\tag{18}
$$

Taking $f''$ nonnegative and compactly supported and choosing $f'(0)=0$ shows $\mu\le\mathsf P$. In particular, for every $s_0>0$,

$$
 \theta\ge s_0^2\big[v-\Pr(|Y|\le s_0)\big]_+ . \tag{19}
$$

Combined with (17) this gives a finite-scale test using the small-amplitude fraction, the vorticity moments and the enstrophy dissipation. The positive part is needed when that fraction already exceeds $v$.

For a stronger identification take $f'(y')=\exp(it y')$ and let $\phi,\widehat\mu$ be the characteristic transforms of the two measures. Then

$$
 2x\phi'(t)=-t(\phi(t)-\widehat\mu(t)),\qquad
 |\widehat\mu(t)-v|\le |t|\sqrt{v\theta} .
$$

Use the integrating factor $\exp(t^2/(4x))$ on $t\ge0$ and complex conjugation for negative $t$. With $\phi(0)=1$ and $x>0$ this gives

$$
 \left|\phi(t)-v-(1-v)e^{-t^2/(4x)}\right|
 \le |t|\sqrt{v\theta}\,(1-e^{-t^2/(4x)}). \tag{20}
$$

The right side tends to zero for each $t$. The limiting transform is that of (16). Convergence of characteristic functions to this continuous limit gives convergence in distribution. The fourth moment follows separately from $F=3(1-\theta)/(2x)$. In the direct-flux case a subsequence with $p_{L,K}\to0$ would make $v$ converge along a further subsequence to a positive number, contradicting either (19) with the stated no-concentration condition or the alternative flatness condition. This proves the directional lower bound.

## 4. Comparing C and the high-frequency tail

Write $Y_K=P_KY$ and $H_K(k)=e^{-|k|^2/(2K^2)}$. In the regime of the preceding argument $E|Y-H_KY|^2\to0$. For compact $G$ this follows from $r\to1$ because $1-g(t)$ is strictly positive away from $t=0$. Indeed equality in the autocorrelation Cauchy inequality would require a nonzero compactly supported function to be periodic under a nonzero translation. The high-frequency mass outside every fixed multiple $\varepsilon K$ therefore tends to zero. The Gaussian version follows from $1-H_K\le1-H_K^2$ directly. The stationary sixth moment satisfies $E Y^6\le5F/(2x)$ by applying Itô to $\omega^6$ and dropping its nonpositive viscous term. By convolution contraction and Hölder this gives $E(H_KY)^4=F+o(1)$. The Gaussian C gradient bound in [the white-noise proof](white.md) gives a normalized viscous loss at most $yF/2$. Thus

$$
 \Pi_{C_{H_K}}/A=1-\tfrac23 xF+o(1)=\theta+o(1) .
$$

For the disk no uniform $L^4$ contraction was used. Suppose additionally $\Pi_{C_{P_K}}/A=o(1)$. By (9) and the lower bound on $x$,

$$
 \tfrac23 x E Y_K^4\le M(K)/M-\Pi_{C_{P_K}}/A
 \le(\tfrac23 x+2y)E Y_K^4 .
$$

Consequently $E Y_K^4=3/(2x)+o(1)=F+o(1)$. Write $D=Y_K-Y$. Its fourth moment is bounded and $ED^2\to0$. Each mixed term $E[Y^{4-j}D^j]$ for $1\le j\le3$ tends to zero. Indeed Hölder uses $Y$ in $L^6$ and $D$ in $L^{6j/(2+j)}$, with exponent between two and four strictly below four. Interpolation between $L^2$ and $L^4$ suffices. Expanding the fourth power now gives $ED^4\to0$.

## 5. Scope

The possible mass at zero is an explicit necessary condition. No existence claim for such a turbulent family is made. For $v_0=0$ the necessary law is a full Gaussian, consistent with a vanishing fraction of input reaching viscosity. With bounded $qM$ the conclusion concerns transfers relative to $qM$ and does not exclude finite nonzero absolute fluxes. The fixed forcing scale, small $y$, window estimate and uniform drag enter distinct steps. A finite Galerkin trajectory does not satisfy (18) without its projection term. This argument identifies no specific individual sharp radius, transfer locality, or change to a spectral exponent.
