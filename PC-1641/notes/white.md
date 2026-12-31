# Pair constraints on stationary quartic transfer under white forcing

## Setting and normalizations

Consider a periodic, incompressible two-dimensional vorticity equation

$$
 d\omega=(N-\alpha\omega+\nu\Delta\omega)\,dt+dW,
 \qquad N=-u\cdot\nabla\omega,\qquad \nu>0,\ \alpha\ge0.
$$

The linear drag here is uniform. Assume additive Gaussian white-in-time noise, homogeneous in space, with covariance per unit time $Q(h)=\sum_p q_p e^{ip\cdot h}$, $q_p=q_{-p}\ge0$, $q=Q(0)>0$, no zero mode. A finite forced band suffices. Use spatial and stationary ensemble averages $E$ with area normalized to one. Assume smooth solutions and integrability sufficient for the displayed Itô identities and integrations by parts, in particular finite fourth moments, gradient-weighted fourth moments and integrable transfers. The enstrophy input in the half-quadratic convention is $q/2$. Define

$$
 m_p=\mathbb E|\widehat\omega_p|^2,\quad M=\sum_p m_p=E\omega^2>0,\quad
 M_a=\sum_p a_p m_p,\quad q_a=\sum_p a_p q_p,\quad A=6qM.
$$

In this note the letters $C,B,S,\Pi,I,D$ denote **averages**. For any real even Fourier filter $H$ with $H_0=1$, the three functionals are $C_H=E(H\omega)^4$, $B_H=E\left[(H(\omega^2))^2\right]$ and $S_H=E[(H\omega)\omega^3]$. Exports are minus the derivatives in direction $N$, and the signed damping terms are the derivatives in direction $-\alpha\omega+\nu\Delta\omega$. The corresponding stationary balance is $\Pi=I+D$ for each row. The low-side convention is the one in the [revised statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). For the stochastic injection in the shell allocation compare the finite forcing step in [Bowman (2013), Eq. 3.12](https://www.math.ualberta.ca/~bowman/publications/t4.pdf).

## 1. Exact injections and damping

Write $z=H\omega$. Then

$$
\begin{aligned}
 I_{C_H}&=6q_{H^2}M_{H^2},\\
 I_{B_H}&=2qM+4\sum_{p,k}q_p m_k H_{p+k}^2,\\
 I_{S_H}&=3(q_H M+q M_H),\\[2pt]
 D_{C_H}&=-4\alpha C_H-3\nu E|\nabla(z^2)|^2,\\
 D_{B_H}&=-4\alpha B_H-2\nu E|\nabla H(\omega^2)|^2
            -4\nu E[(H^2\omega^2)|\nabla\omega|^2],\\
 D_{S_H}&=-4\alpha S_H+2\nu E[\omega^3\Delta H\omega]
            -6\nu E[(H\omega)\omega|\nabla\omega|^2].
\end{aligned}\tag{1}
$$

Here $H^2$ on a field means applying the operator twice. For C use the quadratic variation of $H W$ in Itô's formula. In B the equation for $\omega^2$ has drift $q$ from the forcing and noise $2\omega\,dW$. The drift times twice the filtered square field gives $2qM$. The noise bracket contributes $4\sum q_p m_k H_{p+k}^2$ by Fourier orthogonality. For S the bracket of $H W$ with $W$ gives $3q_H M$ and the second derivative of the cubic gives $3q M_H$. For the viscous terms use $2\omega\Delta\omega=\Delta(\omega^2)-2|\nabla\omega|^2$ and $3\omega^2\Delta\omega=\Delta(\omega^3)-6\omega|\nabla\omega|^2$. At $H=1$ all three pumps equal $A$ and the nonlinear derivative vanishes, so

$$
 A=4\alpha E\omega^4+3\nu E|\nabla(\omega^2)|^2. \tag{2}
$$

For a sharp disk $P_K$ above the whole force support $|p|\le k_f$, let $M(K)=\sum_{|k|\le K}m_k$. Then $I_C=6q M(K)$, $I_S=3q[M+M(K)]$ and

$$
 2qM+4q M(K-k_f)\le I_B\le 2qM+4q M(K+k_f).
$$

This last bound follows from the triangle inequality in the shifted disk. At $K$ strictly below the forcing band $I_C=0$, hence $\Pi_C\le0$. For $\alpha>0$ and $M(K)>0$ it is strictly negative. The B and S pumps can persist there. The constant mode of $\omega^2$ already contributes to B. At $K=0$ its nonlinear derivative vanishes because $E_x\omega N=0$ at each time.

## 2. A finite-scale inequality coupling B, S and the pump of C

Now pair $C_H,B_H$ with **$S_G$ at $G=H^2$**. Require that $G$ also have a nonnegative physical-space convolution kernel of mass one. This holds for Gaussian $H(k)=e^{-|k|^2/(2K^2)}$, in which case $S$ uses width $K/\sqrt 2$. This positivity assumption is substantive. The sharp disk is covered by (1), and §4 below gives a consequence for averages of sharp exports.

Set $c=q_G/q$, $r=M_G/M$, $d=\sum_{p,k}q_p m_k G_{p+k}/(q M)$, and

$$
 b=\frac{\Pi_{B_H}}{2qM},\qquad s=\frac{\Pi_{S_G}}{3qM},\qquad
 \lambda=\frac{4\alpha B_H+3\nu E|\nabla H(\omega^2)|^2}{6qM},\qquad
 e_*=2(1-c-r+d).
$$

Here and below $0\le G_k\le1$ follows from spectral squaring and the nonnegative normalized kernel. In particular $0\le c,r,d,\lambda\le1$ by (2). The C pump in units $A$ is exactly $cr$. **For every such stationary solution**,

$$
\boxed{(1+\lambda)(2s-b+e_*)\ \ge\ (1+\lambda-c-r+s)^2,\qquad 0\le e_*\le4(1-c).}\tag{3}
$$

Equivalently $(c+r-s)^2\le(1+\lambda)(1+2d-b-\lambda)$. This involves only the two signed exports, the forcing spectrum, the vorticity spectrum and one nonnegative quadratic statistic of the squared vorticity. The statistic $A\lambda$ is generally different from $-D_{B_H}$.

### Proof by polarization

Average also over an independent displacement $h$ distributed with kernel $G$. Write $X=\omega(x)$, $Y=\omega(x+h)$, $P=X^2$, $R=Y^2$, $U=XY$. Subscripts on $E$ below indicate this additional averaging. The gradient acts by simultaneous translation of the two positions at fixed $h$. Define the positive semidefinite form

$$
 \mathcal D(F,J)=4\alpha E_h[FJ]+3\nu E_h[\nabla F\cdot\nabla J].
$$

For any linear combination $L=aX+b_0Y$, the signed damping of $E_h L^4$ is $-\mathcal D(L^2,L^2)$. This follows by integrating $4\nu L^3\Delta L$ by parts. The same spatial average is used on both sides. Translation symmetry and (2) give $\mathcal D(P,P)=\mathcal D(R,R)=A$. Self-adjointness and $G=H^2$ give $\mathcal D(P,R)=A\lambda$. Comparing the cubic-linear coefficient in the damping of $(X+tY)^4$ gives

$$
 \mathcal D(P,U)=\mathcal D(R,U)=I_{S_G}-\Pi_{S_G}=A(c+r-s)/2.
$$

Indeed $E_h X^3 Y=S_G$ and $E_h X^2Y^2=B_H$. Let $V=P+R$ and $J=(X-Y)^2=V-2U$. The pump of $E_h(X-Y)^4$ is

$$
 I_\delta=6E_h[(X-Y)^2\,2(q-Q(h))]=24qM(1-c-r+d)=2A e_*.
$$

The bound $0\le E_x\mathbb E(X-Y)^2\le4M$ and $q-Q(h)\ge0$ give the claimed bounds for $e_*$. For the nonlinear export expand the fourth power. The two single-site nonlinear exports vanish, so $\Pi_\delta=-8\Pi_{S_G}+6\Pi_{B_H}$. Therefore

$$
\begin{aligned}
 \mathcal D(V,V)&=2A(1+\lambda),\\
 \mathcal D(V,J)&=2A(1+\lambda-c-r+s),\\
 \mathcal D(J,J)&=I_\delta-\Pi_\delta=2A(e_*+2s-b).
\end{aligned}
$$

Cauchy–Schwarz proves (3). The difference between the two sides equals $(1+\lambda)\mathcal D(J-tV,J-tV)/(2A)$ with $t=(1+\lambda-c-r+s)/(1+\lambda)$. Thus the slack has a direct field-level interpretation. The proof uses neither Gaussian vorticity statistics nor a decoupling of vorticity and dissipation.

### What survives in a finite Galerkin system

At finite projection take the noise covariance of the retained modes (or include the entire force band). The same algebra holds with $A$ on the two diagonal entries replaced by the measured $D_0=4\alpha E\omega^4+3\nu E|\nabla(\omega^2)|^2$, which can differ from $6qM$. For an exact stationary projected process define $L_A=I_A-\Pi_A$ for each functional using the **projected** nonlinear drift. Let $R_0=4\alpha B_H+3\nu E|\nabla H(\omega^2)|^2$. The unnormalized form is

$$
 (D_0+R_0)(D_0-4L_S+3L_B)\ge(D_0+R_0-2L_S)^2. \tag{4}
$$

At any time the inequality holds pointwise in the ensemble of fields using $L_S=-D_{S_G}$ and $L_B=-D_{B_H}$ computed from the damping itself. Replacing these by pump minus mean export requires stationarity, time and stochastic error control. At a finite cutoff $D_0=6qM-\Pi_{\rm full}$, where $\Pi_{\rm full}=-4E[\omega^3 P_{\rm solver}N]$ may have either sign. The [output projection test](truncation.md) demonstrates another limitation of using only the global check.

## 3. A joint plateau obstruction and a measurable intermittency alternative

Take a family with $qM\to\infty$, $c\to1$ and $\liminf r>0$. These are scale and second-moment assumptions. The filter must retain a nonvanishing fraction of enstrophy and asymptotically all the noise variance. Put $F=E\omega^4/M^2$. If $\sup_k |k|^2 G_k\le L K^2$, then

$$
 0\le \lambda\le \frac{(4\alpha+3L\nu K^2) F M}{6q}. \tag{5}
$$

This is Parseval applied to $\omega^2$. For a Gaussian $L=1/e$ by maximizing $t e^{-t}$. Thus for any sequence on which the right side tends to zero, B and S **cannot both have bounded mean exports**, of either sign. In fact (3) implies the finite bound

$$
 |\lambda-r|\le 1-c+|s|+\sqrt{2[2|s|+|b|+4(1-c)]}. \tag{6}
$$

If both exports are $o(qM)$, then $\lambda=r+o(1)$. Hence a necessary condition for simultaneous bounded plateaus in this regime is

$$
 F\ge \frac{6q\,[r-o(1)]}{(4\alpha+3L\nu K^2)M} . \tag{7}
$$

In particular, if $(\alpha+\nu K^2)M/q\to0$, those plateaus would require divergent full vorticity flatness. This is a constraint on the joint budgets, independent of any assumption about C transfer. A directional consequence when $\lambda=o(1)$ is that $b\ge-o(1)$ forces $s\ge 1+r-\sqrt{1+2r}-o(1)$, strictly positive in the limit. If instead $s=o(1)$ then $b\le-r^2+o(1)$. These follow from the equivalent form of (3) and $|d-r|\le1-c$.

For a Gaussian, $H$ is also a probability convolution. Thus $C_H\le E\omega^4$ and $E|\nabla (H\omega)^2|^2\le C K^2 E\omega^4$, with an absolute constant $C$. Indeed the $L^1$ norm of the gradient of the periodized Gaussian is at most that of the gradient on the plane, of order $K$. Apply Hölder to $2(H\omega)\nabla H\omega$ and use the convolution bounds in $L^4$. Hence, if $(\alpha+\nu K^2)FM/q\to0$,

$$
 \Pi_{C_H}/A=cr+o(1).
$$

In this regime, for bounded normalized $s,b$, (3) gives a comparison in observable units,

$$
 4\Pi_{S_G}-3\Pi_{B_H}\ \ge\ \frac{(\Pi_{C_H}-2\Pi_{S_G})^2}{6qM}-o(qM). \tag{8}
$$

For sharp C there is a separate exact estimate. Since the support of $(P_K\omega)^2$ lies in $|k|\le2K$,

$$
 0\le6q_{P_K} M(K)-\Pi_{C_{P_K}}
 \le (4\alpha+12\nu K^2) C_{P_K}. \tag{9}
$$

Let $F_K=C_{P_K}/M(K)^2$ when $M(K)>0$. Above the entire forcing band, if $(\alpha+\nu K^2) F_K M(K)/q=o(1)$ uniformly, then $\Pi_C=6q M(K)(1+o(1))$ uniformly. A fixed nonzero relative growth of the resolved enstrophy therefore forces a corresponding relative change in the transfer. A nearly flat curve on a short log interval and growth over a much wider interval are compatible. In particular a spectrum whose integrated enstrophy follows $M(K)\sim C_0 [\log(K/k_f)]^{2/3}$ would give a ratio $(b_0/a_0)^{2/3}$ between $K=k_f R^{a_0}$ and $K=k_f R^{b_0}$, for fixed $0<a_0<b_0$ and $R\to\infty$. This is a conditional example consistent with the logarithmic coarse-grained vorticity scaling discussed in [Falkovich, Lebedev and Stepanov, pp. 1–3](https://arxiv.org/pdf/1011.3647). The spectral or flatness hypotheses still require verification for a chosen flow.

Below the forcing band, (9) gives $|\Pi_C|\le(4\alpha+12\nu K^2)F_K M(K)^2$. For instance $M(K)=O(K^{4/3})$ with bounded $F_K$ and bounded $\alpha+\nu K^2$ implies a vanishing sharp C transfer as the physical $K\to0$ on expanding tori. This is a conditional inverse-range statement in fixed forcing units. The [manufactured profiles](stationary.md) take a different limit with a fixed box, a growing forcing wavenumber, signed work and a low-shell drag.

## 4. Exact relation to averages over sharp cutoffs

For any nonincreasing radial $g(|k|)$ with $g(0)=1$ and $g(\infty)=0$, take its cutoff-mixture representation $g(|k|)=\int \mathbf 1_{|k|\le a}\,\mu(da)$ with probability measure $\mu$. Use continuous symbols to avoid endpoint conventions. Since S is linear in its filter and B is linear in the **square** of its multiplier, every term in the S and B budgets for $G=g,H=\sqrt g$ is the corresponding average of sharp-cutoff terms against this same $\mu$. This includes the stochastic forcing terms. For $g=\exp(-|k|^2/K^2)$, $\mu(da)=(2a/K^2)e^{-a^2/K^2}\,da$.

When the mixture also has a nonnegative physical-space kernel, as in the Gaussian case, (3) applies to these averages of the sharp transfers. In particular if both sharp transfers are bounded on windows whose outside contributions are $o(qM)$ in this weighted average, the obstruction (6)–(7) applies to the windows. One must control those outside contributions. An individual sharp spectral projector generally has a sign-changing spatial kernel, so the proof using a probability distribution of displacements does not give (3) for a lone sharp radius. The three **same-width** Gaussian measurements can be recovered by comparing S at the neighboring width as specified above.

## 5. Removing the small-damping hypothesis in the Gaussian comparison

The [independent audit](white_audit.md) gives the following strengthening. Take $H(k)=e^{-|k|^2/(2K^2)}$ and $G=H^2$, as above. Let $0<r<1$, $a=1-r$ and $D_*=e_*+2s-b$. Denote Euler's number by $\mathrm e$.

**Directional bound.** Put

$$
 w_*=a^2\min\{1,\mathrm e\log(1/r)\},\qquad
 h_*=\frac{F}{2w_*}+\frac27,\qquad
 m_*=\max\{0,\Pi_{S_G}/A,-\Pi_{B_H}/A\} .
$$

Then, at finite viscosity and finite scale,

$$
 4(1-c)+7m_*\ \ge\
 \left(\frac{2r}{\sqrt{2+4h_*r}+\sqrt 2}\right)^2. \tag{10}
$$

In particular if $c\to1$, $r$ stays in a compact subinterval of $(0,1)$ and $F$ stays bounded, at least one of **positive S export** and **negative B export** is of order at least $qM$ at each sufficiently separated scale. The choice can depend on scale. If $qM\to\infty$ this precludes two simultaneous bounded plateaus. The statement uses no smallness assumption on $(\alpha+\nu K^2)M/q$. The same bound holds with $F$ replaced by the potentially smaller $F_B=B_{H_{\sqrt2 K}}/M^2$ and $w_*$ replaced by $a^2\min\{1,(\mathrm e/2)\log(1/r)\}$.

### Proof

For the increment $f=X-Y$ and $J=f^2$, Jensen gives $E_h J^2\ge 4M^2 a^2$. Since $f$ has spatial mean zero and $|\nabla(f|f|)|=|\nabla J|$, integration by parts followed by Cauchy–Schwarz gives

$$
 (2Ma)^3\le (E_h |f|^3)^2
 \le E_h |\nabla J|^2\ E_h |\nabla(-\Delta)^{-1}f|^2
 =2T E_h |\nabla J|^2,\qquad
 T=\sum_{k\ne0}\frac{(1-G_k)m_k}{|k|^2} .
$$

Concavity of $u^t$ for $t\in[0,1]$ and the Gaussian symbol give

$$
 K^2 T/M =\int_0^1\sum_k (m_k/M)G_k^t\,dt
 \le\int_0^1 r^t\,dt=\frac{1-r}{\log(1/r)}.
$$

Consequently

$$
 D_*=\frac{\mathcal D(J,J)}{2A}
 \ge \frac{M}{q} a^2\left(\frac43\alpha+\nu K^2\log(1/r)\right).
 \tag{11}
$$

Using (5) with $L=1/\mathrm e$ gives $F D_*\ge2\lambda w_*$. For the alternative version use $t e^{-t}\le (2/\mathrm e)e^{-t/2}$ in the definition of $\lambda$, and monotonicity of the B weights. This replaces $F$ by $F_B$ and $L$ by $2/\mathrm e$ in (5).

By definition $D_*\le z_*=4(1-c)+7m_*$. By (3),

$$
 r\le\lambda+(1-c)+s+\sqrt{2D_*}
 \le h_* z_*+\sqrt{2z_*} .
$$

Here $s\le2m_*$ and $1-c+2m_*\le2z_*/7$. Solving the quadratic inequality for $\sqrt{z_*}$ gives (10). Equivalently, if both exports are bounded by $P$ in absolute value then $z_*\le4(1-c)+7P/A$, and

$$
 F\ge 2w_*\left[\frac{r-\sqrt{2z_*}}{z_*}-\frac27\right].
$$

For interior $r$ and $c\to1$, $A\to\infty$ this forces growth at least proportional to $[1-c+P/A]^{-1}$, also for $F_B$ with the adjusted constant. For a band-limited forcing $1-c\le(k_f/K)^2$. The conclusion is a quantitative alternative linking observable vorticity intermittency to two transfer directions. It does not assert which alternative a particular high-Reynolds-number family chooses.

### Additional bounds for C

The Gaussian filter is averaging over a displacement $Z/K$ with $Z$ a standard normal vector in two dimensions, reduced modulo the torus. At fixed $x$ the functions $1,Z_1,Z_2$ are orthonormal in the Gaussian displacement. Gaussian integration by parts and Bessel's inequality give $|\nabla z|^2\le K^2(H\omega^2-z^2)$. Hence

$$
 E|\nabla(z^2)|^2\le4K^2(\sqrt{C_H B_H}-C_H)\le K^2 B_H,
 \qquad 0\le I_{C_H}-\Pi_{C_H}\le(4\alpha+3\nu K^2)B_H .
$$

For sharp C, removing the zero mode before applying Parseval in (9) improves the bound to $4\alpha C_{P_K}+12\nu K^2(C_{P_K}-M(K)^2)$. Both estimates use measurable fourth-order quantities.
