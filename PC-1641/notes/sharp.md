# A finite window theorem for the sharp disk

This note transfers the [white-noise pair constraint](white.md) to an actual **sharp** radius. It supplies a sufficient window-width criterion, a directional bound and an alternative in terms of a sharp, measurable fourth moment. It avoids applying a probability-kernel inequality to the signed disk kernel. The statement is for stationary solutions with the hypotheses of that note, with the additional integrability needed for the square of spatial enstrophy. Fix a square torus of side $2\pi$ and use its integer wavenumbers throughout. The result also applies after rescaling radii to units of the fundamental wavenumber.

## 1. Window theorem

Let $A=6qM$, $q=\sum q_k$, $M=E\omega^2$. Write $P_j$ for the closed disk. Define $n(L)=\#\{k\in\mathbb Z^2:|k|\le L\}$, including zero. For $0<L<K$ put

$$
 p_{L,K}=\sup_{L\le j\le K}\max\{0,\Pi_{S_{P_j}}/A,-\Pi_{B_{P_j}}/A\},\quad
 \tau_{L,K}=\min\{1,6L^2/K^2\}\left(2+\tfrac23 n(L)\right),\quad
 F_{B,K}=B_{P_K}/M^2 .
$$

Use the auxiliary, radial multiplier $G_k=g(k/K)$ defined by the normalized autocorrelation on the **plane**

$$
 \chi(v)=(1-4|v|^2)_+,\qquad
 g(t)=\frac{\int_{\mathbb R^2}\chi(v)\chi(v+t)\,dv}{\int_{\mathbb R^2}\chi(v)^2\,dv},\qquad
 c=q_G/q,\quad r=M_G/M,\quad a=1-r.
$$

When $0<r<1$ set $h=3F_{B,K}/a^3+2/7$. Then

$$
\boxed{\quad 4(1-c)+7(p_{L,K}+\tau_{L,K})
 \ \ge\ \left(\frac{2r}{\sqrt{2+4hr}+\sqrt2}\right)^2 .\quad} \tag{12}
$$

All quantities on the right involve the second-order spectrum and a single sharp squared-vorticity observable. There is no hypothesis on the transfers outside the window. The constants are conservative for short intervals. In particular the inequality has positive content for families satisfying

- the force support lies below $k_f$ with $k_f/K\to0$,
- $(1+L)L/K\to0$ in fundamental units,
- $r$ stays in a compact subinterval of $(0,1)$ and $F_{B,K}$ stays bounded.

Under these conditions **at some sharp radius in each sufficiently large window** either S has positive export or B has negative export of magnitude at least a fixed positive multiple of $qM$. The sign choice and radius may depend on the member of the family. This excludes a pair of uniformly bounded sharp plateaus there if $qM\to\infty$. It does not decide which transfer must dominate at an individual radius. A sufficient check for the condition on $r$ is that both $M(K/\sqrt{12})/M$ and $1-M(K)/M$ be bounded below by positive constants, with $M(j)=\sum_{|k|\le j}m_k$. Indeed $g\ge1/2$ in the smaller disk and vanishes outside the larger one. Bounded full vorticity flatness implies the stated sharp bound by Parseval.

## 2. Control of the unobserved low radii

Write $W=\langle\omega^2\rangle_x$, $P=\langle|\nabla\omega|^2\rangle_x$, $U=\langle\omega^4\rangle_x$ and $J=\langle\omega^2|\nabla\omega|^2\rangle_x$ for instantaneous spatial averages. Angle brackets here integrate over space alone. The additive noise bracket of $W$ is $4\sum q_k|\widehat\omega_k|^2\,dt$ and its drift is $q-2\alpha W-2\nu P$. Applying Itô to $W^2$ yields

$$
 \mathbb E[W(\alpha W+\nu P)] =qM/2+\sum_k q_km_k\le qM. \tag{13}
$$

The bound uses $q_0=0$ and $q_k=q_{-k}$, so $\max_k q_k\le q/2$. Meanwhile $\mathbb E[4\alpha U+12\nu J]=A$ by the global quartic balance. These two identities account separately for the square of the spatial mean and the mean of the local square.

For $j\le L$ set $n=n(L)$ and $z=P_j\omega$. The triangle and Cauchy inequalities applied to Fourier series give

$$
 \|P_j(\omega^2)\|_\infty\le nW,\qquad
 \|z\|_\infty\le\sqrt{nW},\qquad \|\nabla z\|_\infty\le\sqrt{nP} .
$$

Write $L_B=-D_{B_{P_j}}$ and $L_S=-D_{S_{P_j}}$. By (1) of the main note, the first two terms in $L_B$ sum to at most $A$ by Parseval. The last term is bounded in absolute value by $4n\nu\mathbb E[WP]$. Thus $|L_B|\le (1+2n/3)A$. For S, integrate by parts in the two Laplacian terms to get

$$
 L_S=4\alpha E[z\omega^3]+6\nu E[\omega^2\nabla z\cdot\nabla\omega+z\omega|\nabla\omega|^2].
$$

Using the displayed suprema and spatial Cauchy–Schwarz on each product gives

$$
\begin{aligned}
 |L_S|&\le\sqrt n\mathbb E[4\alpha W\sqrt U+12\nu\sqrt{WPJ}]\\
 &\le\sqrt{n\mathbb E[4\alpha W^2+12\nu WP]\mathbb E[4\alpha U+12\nu J]}
 \le\sqrt{2n}\, A.
\end{aligned}
$$

Both pumps are in $[0,A]$ for a disk. Consequently at every such radius both absolute stationary exports are bounded by $(2+2n/3)A$, since $1+\sqrt{2n}\le 2+2n/3$. This polynomial low-radius bound is independent of any unresolved flatness or dissipation scale. In particular there is no assumption about signed damping for a single sharp B or S.

## 3. A positive kernel supported spectrally inside the window's upper radius

Radial monotonicity of $g$ follows by writing each factor $\chi$ as a positive integral of centered disk indicators. The area of intersection of two disks decreases with separation, as seen by integrating lengths of intersections of parallel one-dimensional intervals along the displacement direction. The support of $g$ is $|t|\le1$ and $g(0)=1$. The probability law with density proportional to $|\widehat\chi(\xi)|^2$ in the convention $e^{-i\xi\cdot v}$ has characteristic function $g$. Reducing $\xi/K$ modulo the torus therefore gives a nonnegative displacement measure with Fourier coefficients $G_k$. Moreover for any unit vector $e$,

$$
 \int \chi^2=\pi/12,\quad \int |\partial_e\chi|^2=\pi,\qquad
 1-g(t)=\frac{\|\chi(\cdot+t)-\chi\|_2^2}{2\|\chi\|_2^2}\le 6|t|^2 .
$$

The translation inequality follows by integrating the weak directional derivative along line segments and applying Cauchy–Schwarz. In particular $1-c\le 6 k_f^2/K^2$. Take $H=\sqrt G$. Because B is linear in the squared multiplier and S is linear in its multiplier, the exports for $B_H,S_G$ are sharp averages against the same probability on $[0,K]$ with survival function $g(j/K)$. The mass of $[0,L)$ is at most $\min\{1,6L^2/K^2\}$. Section 2 then gives

$$
 m_*:=\max\{0,\Pi_{S_G}/A,-\Pi_{B_H}/A\}\le p_{L,K}+\tau_{L,K} .\tag{14}
$$

There is no upper tail contribution.

## 4. Closing the estimate and the endpoint variant

With $x=\alpha M/q$, $y=\nu K^2M/q$ and $T=\sum_{k\ne0}(1-G_k)m_k/|k|^2$, the signed-square duality argument [in the audit, (A6)](white_audit.md) gives

$$
 T\le 6M/K^2,\qquad
 \mathscr D=e_*+2s-b\ge \tfrac43 x a^2+\tfrac16 y a^3,\qquad
 \lambda\le (\tfrac23 x+\tfrac12 y) F_{B,K} .
$$

The last inequality uses the compact support and $0\le G_k\le1$. Thus $F_{B,K}\mathscr D\ge a^3\lambda/3$. Put $z=4(1-c)+7(p_{L,K}+\tau_{L,K})$. Now $0\le\mathscr D\le z$, and the pair inequality (3) and (14) give

$$
 r\le\lambda+1-c+s+\sqrt{2\mathscr D}\le hz+\sqrt{2z} .
$$

Solving this quadratic in $\sqrt z$ proves (12). If $p_{L,K}\to0$ and $r$ is interior while $c\to1$ and $\tau_{L,K}\to0$, one also has the explicit necessary flatness growth

$$
 F_{B,K}\ge\frac{a^3}{3}\left(\frac{r-\sqrt{2z}}{z}-\frac27\right) .
$$

For $r$ approaching one, the previous argument up to the substitution for $\lambda$ still gives

$$
 r\le (\tfrac23 x+\tfrac12 y)F_{B,K}+2z/7+\sqrt{2z} .\tag{15}
$$

Hence it suffices in this variant that the first term stay strictly below $r$ by a fixed margin. This includes $\liminf r>0$ and $(x+y)F_{B,K}\to0$, with no upper restriction on $r$. In both versions, the [sharp C estimate (9)](white.md) holds at every radius, including a radius selected by (12) or (15). For example, above the force, uniform smallness of $(\alpha+\nu K^2)C_{P_j}/[qM(j)]$ on the window gives $\Pi_{C_{P_j}}=6qM(j)(1+o(1))$ there. If $M(j)/M$ is bounded below throughout, the selected sharp C export is positive and of order $qM$ at the very same radius.

These estimates concern stationary, spatially homogeneous additive noise with uniform drag and ordinary viscosity. They do not establish the scale or moment hypotheses for a specific turbulent sequence, and give no scale-locality conclusion. With projected dynamics an extra nonlinear fourth-moment defect enters the normalization, as in (4) of the main note.
