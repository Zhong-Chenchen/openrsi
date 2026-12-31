# Independent audit of the fixed-band endpoint

I checked the versions of [endpoint.md](endpoint.md), [white.md](white.md) and [sharp.md](sharp.md) identified in [the audit log](endpoint_audit_log.md). The implications (16)–(20) and the two C conclusions hold under the stated assumptions. This note gives independent derivations and several extensions. All transfers are stationary means for the unprojected equation. The only calculations here are analytic. A limit law is a necessary condition, with existence left open.

## 1. Normalization and the signed window argument

Use the unit-mass spatial average on the $2\pi$ torus followed by the stationary average, denoted $E$. Assume the regularity, integration by parts and Itô identities of the three notes. In particular the noise is additive, white, spatially homogeneous with symmetric Fourier variances $q_k\ge0$, $q=\sum q_k>0$ and no zero mode. The force has fixed support bound $1\le |k|\le k_f$. Write

$$
 Y=\omega/\sqrt M,\quad M=E\omega^2,\quad F=E Y^4,\quad A=6qM,\qquad
 m=2x=2\alpha M/q,\quad \delta=\nu M/q,\quad y=\delta K^2.
$$

Here $m$ is scalar, distinct from modal powers $m_k$. With time rescaled by $q/M$, the normalized noise has point variance one, drag coefficient $x$, and viscosity $\delta$. The nonlinear drift is $-R U\cdot\nabla Y$ with $R=M^{3/2}/q$ and $U=u/\sqrt M$ the mean-zero velocity of $Y$. The spatial mean of $Y$ vanishes. The half-enstrophy, energy and fourth-moment balances give

$$
 v=2\delta E|\nabla Y|^2=1-m,\quad
 \ell_f^2=\sum_k\frac{q_k}{q|k|^2}=m E|U|^2+2\delta\le m+2\delta,\quad
 \theta=2\delta E[Y^2|\nabla Y|^2]=1-m F/3.
$$

Thus if $\delta\to0$ then $m\ge k_f^{-2}-2\delta$, $m\le1$ and $F\le3/m$. In particular $m$ is eventually bounded below by a positive constant. For a fixed finite problem the inequalities involving $1/m$ require $m>0$.

Use either of the following pairs. For the compact autocorrelation multiplier $G=g(\cdot/K)$ in [the sharp note](sharp.md), take $H=\sqrt G$ and $u_*=p_{L,K}+\tau_{L,K}$. For the Gaussian take $G=e^{-|k|^2/K^2}$, $H=\sqrt G$, and $u_*=\max(0,\Pi_{S_G}/A,-\Pi_{B_H}/A)$. The paired terms are $S_G$ and $B_H$. Only the compact case needs an estimate for missing low cutoffs. In that case (13) of the sharp note follows by applying Itô to the square of instantaneous spatial enstrophy, using $\max_k q_k\le q/2$. At $j<L$, the bounds for $|D_B|/A$ and $|D_S|/A$ are $1+2n(L)/3$ and $\sqrt{2n(L)}$. Adding the pump and using $1+\sqrt{2n}\le 2+2n/3$ yields (14) after multiplying by the low-radius probability. Section 6 gives an independent replacement.

Write $c=q_G/q$, $r=M_G/M$, $d=\sum_{p,k}q_p m_kG_{p+k}/(qM)$ and

$$
 \beta=E[H(Y^2)]^2,\quad L_H=E|\nabla H(Y^2)|^2,\quad
 \lambda=m\beta/3+\delta L_H/2,\quad
 s=2\Pi_{S_G}/A,\quad b=3\Pi_{B_H}/A,\quad z=4(1-c)+7u_* .
$$

Throughout, $E[H(Y^2)]^2$ means $E((H(Y^2))^2)$. Write $E_h$ for also averaging over a displacement with law given by the nonnegative physical kernel of $G$. Put $Y_h=Y(\cdot+h)$, $J=(Y-Y_h)^2$, $V=Y^2+Y_h^2$, and $\Delta_4=E_h J^2$. The positive form

$$
 [D,T]=\tfrac{x}{3} E_h DT+\tfrac{\delta}{4} E_h\nabla D\cdot\nabla T
$$

is the fourth-order damping polarization divided by $2A$ in normalized variables. Expanding $(Y-Y_h)^4$ gives nonlinear export $-8\Pi_{S_G}+6\Pi_{B_H}$ in original units. The noise increment has point variance $2(q-Q(h))/q$ in normalized time. Thus

$$
 [J,J]=\mathscr D=e_*+2s-b,\quad
 e_*=2(1-c-r+d)\in[0,4(1-c)],\quad
 [V,V]=1+\lambda,\quad [V,J]=1+\lambda-c-r+s.
$$

The off-diagonal entry follows by taking the cubic-linear coefficient of the damping of $(Y+tY_h)^4$. In particular $0\le\lambda\le1$ by the global balance and Parseval. The two signed bounds $s\le 2u_*$ and $-b\le3u_*$ give $\mathscr D\le z$. Jensen and Cauchy–Schwarz then give

$$
 \Delta_4\le 3z/x,\qquad 4(1-r)^2\le\Delta_4,\qquad
 r\le\lambda+2z/7+\sqrt{2z}.\tag{A1}
$$

The last constant uses $1-c+s\le1-c+2u_*\le2z/7$. From $L_H\le K^2 F$ and $\beta\le F$, one gets $\lambda\le1-\theta+yF/2$. These prove (17) with the stated constants. Under $p_{L,K}\to0$, $\tau_{L,K}\to0$, $K\to\infty$ and $y\to0$, we get $r\to1$, $\theta\to0$, and likewise for the Gaussian assumption $u_*\to0$.

For $t>0$, $g(t)<1$ by strict Cauchy–Schwarz for a compact bump and its nonzero translate. The Gaussian has the same strict inequality. Thus for each $a>0$ the enstrophy fraction at $|k|>aK$ is at most $(1-r)/(1-g(a))$ by monotonicity. For any $j\ge k_f$, let $r_j=E(P_jY)^2$ and $y_j=\delta j^2$. The normalized half-enstrophy export obeys

$$
 2\Pi_{Z_{P_j}}/q-v=m(1-r_j)-2\delta E|\nabla P_jY|^2.\tag{A2}
$$

The second term on the right has magnitude at most $2y_j$. This proves the flux identification at $K$. Section 4 improves the estimate for that term.

## 2. The measure and the characteristic function

Let $\mathsf P$ be the one-point law of $Y$ and set $\mathcal M(W)=2\delta E[W|\nabla Y|^2]$, $\mu(B)=\mathcal M(\mathbf1_{Y\in B})$. In particular $\mu(\mathbb R)=v$ and $\int t^2\,d\mu(t)=\theta$. The stationary identity for $f(Y)$, with bounded first and second derivatives, has zero advective term by incompressibility. Viscosity contributes $-\delta E[f''(Y)|\nabla Y|^2]$, drag contributes $-x E[Y f'(Y)]$, and the Itô drift contributes $E f''(Y)/2$. Equivalently, for $\psi=f'$,

$$
 \int\psi'\,d(\mathsf P-\mu)=m\int t\psi(t)\,d\mathsf P(t).\tag{A3}
$$

For $\psi(t)=\int_0^t h(s)\,ds$, $h$ smooth with compact support, Fubini and $EY=0$ give the exact representation

$$
 (\mathsf P-\mu)(ds)=m n(s)\,ds,\qquad
 n(s)=\int_{[s,\infty)} t\,d\mathsf P(t)\quad\text{a.e.}\tag{A4}
$$

For $s<0$ rewrite $n(s)$ as the negative integral over the lower tail. The value at a jump is immaterial. We have $0\le n(s)\le E|Y|/2\le1/2$ and $\int n=E Y^2=1$. This proves $\mu\le\mathsf P$ and, for $a>0$,

$$
 \theta\ge a^2[v-\Pr(|Y|\le a)]_+,\qquad
 0\le \Pr(|Y|\le a)-\mu([-a,a])\le ma .\tag{A5}
$$

For smooth fields $\mu$ is itself absolutely continuous at each finite viscosity. For a Lebesgue-null target set, its inverse image on a line where the corresponding partial derivative is nonzero has length zero locally by the inverse function theorem. Countably many such intervals and Fubini suffice in both coordinate directions. The remaining set has zero gradient weight. Equation (A4) then gives absolute continuity of $\mathsf P$. A weak limit can acquire an atom.

Taking $\psi(t)=e^{i\xi t}$ in (A3) gives $m\phi'(\xi)=-\xi(\phi(\xi)-\widehat\mu(\xi))$. The factor $i$ cancels with $E[Y e^{i\xi Y}]=\phi'(\xi)/i$. For $m>0$, integrating from $0$ with $\phi(0)=1$ gives

$$
 \phi(\xi)-v-m e^{-\xi^2/(2m)}
 =\int_0^{|\xi|}\frac{s}{m}e^{-(\xi^2-s^2)/(2m)}
   (\widehat\mu(\operatorname{sgn}(\xi)s)-v)\,ds .\tag{A6}
$$

The modulus of the integrand's final factor is at most $s\sqrt{v\theta}$. Integrating the positive kernel proves (20). For the real part one may substitute $s^2\theta/2$ using $1-\cos t\le t^2/2$. If $v\to v_0$, $m\to m_0=1-v_0\ge k_f^{-2}$, $\theta\to0$, the characteristic functions converge to those of $v_0\delta_0+m_0\mathcal N(0,1/m_0)$. The fourth moment converges by $F=3(1-\theta)/m$, independently of weak convergence. In particular the limiting variance is one, and $0\le v_0\le1-k_f^{-2}$. When the liminf in (A2) is positive at $K$, a subsequence with $p_{L,K}\to0$ has a further subsequence with $v_0>0$. Equation (A5) contradicts the specified no-concentration condition. Alternatively $F\to3/m_0>3$ contradicts $\limsup F\le3$. These contradictions imply a strictly positive liminf of the nonnegative window statistic.

## 3. Stronger distributional tests

### Finite total variation estimate after removing the measured viscous part

Let $\gamma_m=\mathcal N(0,1/m)$, $m>0$. For a smooth test $0\le h\le1$ with compact support put

$$
 \psi(t)=e^{m t^2/2}\int_{-\infty}^t(h(s)-\gamma_m h)e^{-m s^2/2}\,ds .
$$

The centered integral over the whole line vanishes. Use the nearer tail to obtain $|\psi|\le\sqrt{\pi/(2m)}$ and $m|t\psi(t)|\le1$ by bounding the tail exponential by $e^{-m|t|u-mu^2/2}$ for $u\ge0$. Therefore $\psi'=m t\psi+h-\gamma_m h$ is bounded. Substituting in (A3) and using (A4) gives $\int (h-\gamma_m h)n\,dt=\int t\psi(t)\,d\mu(t)$. By Cauchy–Schwarz and regularity of finite Borel measures on the line,

$$
 \sup_B |\mathsf P(B)-\mu(B)-m\gamma_m(B)|
 \le \sqrt{\pi m v\theta/2}.\tag{A7}
$$

In particular the eventwise error relative to $m\gamma_m$ on sets outside $[-a,a]$ is at most the right side plus $\theta/a^2$. One must retain the actual $\mu$ for the full-line estimate. Testing $B=\{0\}$ excludes total variation convergence of absolutely continuous approximants to a limit with a positive atom.

### All even moments from bounded-derivative tests

For $n\ge1$ take $\psi'(t)=(2n-1)t^{2n-2}\chi(t/T)$ and $\psi(0)=0$, with $\chi$ a nonnegative smooth compact cutoff equal to one near zero and nonincreasing in $|t|$. Both $\psi'$ and $t\psi(t)$ increase pointwise as $T$ increases. Use (A3), the positivity in (A4), and induction starting at the second moment. Monotone convergence gives

$$
 m E Y^{2n}=(2n-1)\int t^{2n-2}\,d(\mathsf P-\mu)(t),\qquad
 E Y^{2n}\le m^{1-n}(2n-1)!! .\tag{A8}
$$

In particular $E Y^6\le5F/m$. For $0\le t<m/2$, summing the nonnegative series gives $E e^{tY^2}\le v+m(1-2t/m)^{-1/2}$. As soon as $m$ has a positive uniform lower bound this gives uniform integrability for every polynomial moment. The separate sixth-moment assumption in the C argument can be replaced by the bounded-derivative Itô identities. The same truncation applied to the odd powers gives $m E Y^3=-2\int t\,d\mu(t)$ after using $EY=0$, hence $|m E Y^3|\le2\sqrt{v\theta}$.


## 4. The endpoint with a weaker viscosity restriction

The following assumptions suffice for the limit law, the sharp enstrophy conclusion and the Gaussian C conclusion. They include bounded $y$ when $z\to0$.

$$
 K\to\infty,\qquad z\to0,\qquad y\sqrt z\to0 .\tag{A9}
$$

Constants below may depend on the fixed band and kernel. Both radial symbols obey

$$
 1-g(t)\ge c_0\min(t^2,1),\qquad t^2g(t)\le C_0(1-g(t)).\tag{A10}
$$

For the compact bump take a directional difference quotient of $\chi$: the ratio $(1-g(t))/t^2$ tends to $\|\partial_e\chi\|_2^2/(2\|\chi\|_2^2)=6$ as $t\downarrow0$. The weak derivative is square integrable and the difference quotients are averages of its translates. Use continuity and strict inequality away from zero. For the Gaussian use $e^{t^2}\ge1+t^2$. Since all forced modes have $|k|\ge1$, $z\ge4(1-c)\ge 4c_0/K^2$ for large $K$. Thus (A9) implies $\delta\to0$ and ensures the positive lower bound for $m$.

The square-field loss has an increment identity. By Cauchy–Schwarz and $E_h(Y+Y_h)^4\le16F$,

$$
 0\le F-\beta=\tfrac12 E_h(Y^2-Y_h^2)^2\le2\sqrt{F\Delta_4},\qquad
 \delta L_H\le C_0 y(F-\beta).
$$

The second estimate is Parseval with (A10). Replacing $y F/2$ in the proof of (17) by $\delta L_H/2$ gives

$$
 \theta\le (1-r)+2z/7+\sqrt{2z}+C_0 y\sqrt{F\Delta_4}
 =O((1+y)\sqrt z).\tag{A11}
$$

Also $\delta E|\nabla P_KY|^2\le c_0^{-1} y(1-r)=O(y\sqrt z)$. Equations (A1)–(A6) now give the limit law and (A2) identifies the mass $v_0$ with the limiting flux fraction.

### A test using neighborhoods of the dissipation measure

The normalized B budget yields an exact identity for a mixed statistic. In $b$ units its pumping is $1+2d$ and the three losses are $2x\beta$, $\delta L_H$ and $\mathcal M(G(Y^2))$. Hence

$$
 0\le\mathcal M(G(Y^2))=1+2d-b-3\lambda+\tfrac12\delta L_H
 \le 3(1-r)+9z/7+3\sqrt{2z}+\tfrac12\delta L_H .\tag{A12}
$$

Here $d\le1$, $-b\le3u_*$ and $1-\lambda\le1-r+2z/7+\sqrt{2z}$. The quantity on the left must vanish under (A9). When $v$ stays positive it measures, after dividing by $v$, the local mean square seen from a point sampled by the viscous dissipation. Both displacement kernels have density bounded below by $c_1 K^2$ on $|h|\le c_2/K$. Indeed the compact case uses the periodization of the scaled plane density proportional to $|\widehat\chi|^2$, continuous and positive at zero. Thus the normalized average of $Y^2$ on this small disk can replace $G(Y^2)$ in the vanishing conclusion. The statistic tests spatial information in addition to the one-point concentration.

### Passing to a Gaussian filter from either pair

For $|h|\le c_2/(2K)$ split the increment at $h$ as the sum of increments at $u$ and $h-u$, translating one endpoint as needed. Average over $|u|\le c_2/(2K)$ and use the kernel lower bound to get $\|Y-Y_h\|_4\le C\Delta_4^{1/4}$. The norm includes the stationary and spatial averages. Subdivision and the triangle inequality therefore give, for any displacement lifted to the plane,

$$
 \|Y-Y_h\|_4\le C(1+K|h|)\Delta_4^{1/4}.\tag{A13}
$$

For the Gaussian $H_K=e^{-|k|^2/(2K^2)}$ and $G'=H_K^2$, let $\Delta'_4,\beta',r',c'$ refer to this new pair. Gaussian displacement moments and (A13) give $\Delta'_4\le C\Delta_4$. Write $Z=H_KY$ and $C'=E Z^4$. The local variance $H_K(Y^2)-Z^2$ is half the mean squared difference under two independent displacements with law $H_K$. Their difference has law $G'$. Jensen then gives

$$
 \|H_K(Y^2)-Z^2\|_2\le\tfrac12\sqrt{\Delta'_4},\qquad
 0\le\beta'-C'\le\sqrt{F\Delta'_4} .
$$

In particular $F-C'\le3\sqrt{F\Delta'_4}$. To check the viscous term, project the translated field onto $1,Z_1,Z_2$ in the auxiliary standard normal displacement $(Z_1,Z_2)/K$. Gaussian integration by parts gives $|\nabla Z|^2\le K^2(H_K(Y^2)-Z^2)$. Thus

$$
 \tfrac\delta2 E|\nabla Z^2|^2
 \le2y(\sqrt{\beta'C'}-C')\le y(\beta'-C')=O(y\sqrt z).
$$

The pump in $A$ units is $c'r'\to1$, since $1-c'=O(K^{-2})$ and $4(1-r')^2\le\Delta'_4$. Consequently $\Pi_{C_{H_K}}/A=\theta+o(1)\to0$ under (A9). The same reasoning applies at any fixed positive multiple of $K$.

## 5. Sharp C and its fourth-order tail

### A one-sided condition and a defect formula

Let $j\ge aK$ for any fixed $a>0$, $Y_j=P_jY$, $D=Y_j-Y$, $t=\|D\|_2$, $d_4=\|D\|_4$. Here $t^2=1-r_j\to0$. For $j\ge k_f$ the stationary sharp C budget is exactly

$$
 \frac{\Pi_{C_{P_j}}}{A}=r_j-\frac{m}{3}E Y_j^4-\mathcal L_j,\qquad
 \mathcal L_j=\tfrac\delta2 E|\nabla(Y_j^2)|^2\in[0,2y_j E Y_j^4].\tag{A14}
$$

The spectral support of $Y_j^2$ reaches $2j$. This gives the factor 2 in (A14). The expansion of $E(Y+D)^4$, Hölder with $Y\in L^6$ and interpolation between $L^2$ and $L^4$ give

$$
 |E Y_j^4-F-d_4^4|\le4\|Y\|_6^3t
 +6\|Y\|_6^2 t^{2/3}d_4^{4/3}
 +4\|Y\|_6 t^{1/3}d_4^{8/3}
 =o(1)(1+d_4^4).
$$

The exponents of $D$ in the three Hölder norms are $2,3,18/5$. Uniformity follows from (A8). This gives a formula valid even if the filtered fourth moment diverges,

$$
 \boxed{\quad \Pi_{C_{P_j}}/A=-\tfrac{m}{3}d_4^4-\mathcal L_j+o(1)(1+d_4^4) .\quad}\tag{A15}
$$

Under (A9) it follows that $\limsup \Pi_{C_{P_j}}/A\le0$. The one-sided condition $\liminf\Pi_{C_{P_j}}/A\ge0$ forces both $d_4\to0$ and $\mathcal L_j\to0$. Indeed $m$ is bounded below, so the error coefficient in (A15) can be absorbed. If $y_j\to0$ the loss is itself $o(1)(1+d_4^4)$ by (A14). More generally, if $y_j$ is bounded and $d_4\to0$, then $\mathcal L_j\to0$. To see this, write $Y_j^2=P_{2j}(Y^2)+P_{2j}(Y_j^2-Y^2)$ and obtain

$$
 \mathcal L_j\le C_a y_j(F-\beta)+4y_j\|Y_j^2-Y^2\|_2^2 .
$$

The first bound uses $|k|^2\mathbf1_{|k|\le2j}\le C_a j^2(1-G_k)$, by (A10). The second uses $\|Y_j^2-Y^2\|_2\le d_4(2F^{1/4}+d_4)$. Thus for bounded $y_j$ the one-sided condition, convergence of the signed normalized C export to zero and $L^4$ convergence of the sharp tail are equivalent. For unbounded $y_j$ retain $\mathcal L_j$ in (A15).

### A sufficient rate without measuring sharp C

For $j\ge aK$, the following deterministic multiplier estimate and the stochastic increment bound give

$$
 E|Y-P_jY|^4\le C_a(1+j)\Delta_4\le C_a(1+j)z/x .\tag{A16}
$$

In particular $Kz\to0$ suffices at $j=K$. With $y$ bounded this gives $\Pi_{C_{P_K}}/A\to0$ without a separate hypothesis on its sign or magnitude. Using the original $\tau$ it suffices that $p_{L,K}=o(K^{-1})$ and $L=o(K^{1/4})$. This rate is sufficient, with no assertion of optimality.

Here is a proof on the discrete torus. For $j\ge1$ let $D_j(h)=\sum_{|k|\le j}e^{ik\cdot h}$. A frequency shift of $n\ge1$ along a coordinate direction changes at most $C(1+j)n$ lattice sites of the disk, by counting row endpoints. Thus by Parseval,

$$
 \int |1-e^{in h_i}|^2 |D_j(h)|^2\,dh\le C(1+j)n
$$

with normalized spatial measure. In $r\le |h|_\infty\le2r$, $0<r\le1$, take $n=\lfloor 1/r\rfloor$. For at least one coordinate $1/2\le n|h_i|\le2$, so the integral of $|D_j|^2$ over this annulus is at most $C(1+j)/r$. Cauchy–Schwarz bounds its $L^1$ contribution by $C\sqrt{(1+j)r}$. Sum over dyadic $r$ and use $n=1$ for $1\le |h|_\infty\le\pi$. This proves $\|D_j\|_1\le C\sqrt{1+j}$. For clarity, $L^4$ interpolation can be checked directly. Put $B=\|D_j\|_1$. The part of a field $f$ with $|f|\le s/(2B)$ has projected supremum at most $s/2$. The remaining part gives

$$
 \Pr_x(|P_j f|>s)\le4s^{-2}\int_{|f|>s/(2B)}|f|^2\,dx .
$$

Integrating against $4s^3ds$ proves $\|P_j f\|_4^4\le32B^2\|f\|_4^4$ on each realization. For the compact pair and $j=K$, $P_KG=G$ and $E|Y-GY|^4\le\Delta_4$ suffice. For the general claim take a smooth plane symbol supported in the unit disk, equal to one near zero, scaled by $j$. The corresponding operator $T_j$ averages translates against a signed kernel $j^2\kappa(jh)$ on the plane, where the inverse Fourier transform $\kappa$ is rapidly decreasing and integrates to one. By (A13), $\|(I-T_j)Y\|_4\le C_a\Delta_4^{1/4}$. Apply $I-P_j$ to this residual, using $P_jT_j=T_j$, then average over realizations. This proves (A16) without replacing any random tail energy by its mean before squaring.


## 6. A wider sharp-window criterion for the endpoint

Assume $m\ge m_*>0$ and $1\le L\le K/2$. Constants in this section can depend on $m_*$, the fixed torus and the chosen smooth taper. Assume stationary Itô calculus for the products below, or the corresponding localized identities for smooth solutions. In (A1) and the endpoint results one can use

$$
 u_*=p_{L,K}+C_{m_*}(L/K)^2\log(2+L) .\tag{A17}
$$

Thus $(L/K)^2\log(2+L)\to0$ suffices to discard the low end of this window. The positive lower bound on $m$ is automatic if $\delta\to0$ with fixed forcing support. For a criterion which starts with (A9), one may first deduce $\delta\to0$ using $z\ge4(1-c)$, independently of the value of the tail constant. The original explicit $\tau$ remains available when $m$ is small.

### A dissipative moment estimate

Here $\langle\cdot\rangle$ and $\|\cdot\|_{p,x}$ are spatial only. Set $W=\langle Y^2\rangle$, $P=\langle|\nabla Y|^2\rangle$, $U_p=\langle |Y|^p\rangle$ for even $p\ge4$. The normalized drifts of $W,U_p$ are

$$
 1-2xW-2\delta P,\qquad
 \tfrac12p(p-1)U_{p-2}-pxU_p-\delta p(p-1)\langle Y^{p-2}|\nabla Y|^2\rangle .
$$

The cross-bracket rate has magnitude bounded by $2p\langle |Y|\rangle\langle |Y|^{p-1}\rangle\le2pU_p$ because $|Q(h)|/q\le1$. The other positive product term uses $W U_{p-2}\le U_p$. Dropping the nonpositive losses other than $-2\delta P U_p$ gives

$$
 2\delta\mathbb E[P U_p]\le(1+p(p-1)/2+2p)E|Y|^p .
$$

All polynomial moments needed for the martingale and the positive drifts are finite by (A8). In the localized version integrate the product formula, use the square-integrable martingale from the polynomial bounds and nonnegativity of the integrated losses. Hölder with weight $\delta P$ and $\delta\mathbb E P=v/2\le1/2$ now gives

$$
 \delta\mathbb E[P\|Y\|_{p,x}^2]
 \le(\delta\mathbb E P)^{1-2/p}(\delta\mathbb E[P U_p])^{2/p}\le C_{m_*}p.\tag{A18}
$$

### Removing low cutoffs smoothly

Let $d\sigma(j)=-g'(j/K)\,dj/K$ be the compact radial cutoff mixture. Use a fixed smooth $0\le\psi\le1$ equal to one on $[0,1]$ and zero on $[2,\infty)$. The omitted part of the mixture with weight $\psi(j/L)$ has multiplier

$$
 T(k)=\int_{|k|}^\infty\psi(j/L)\,d\sigma(j)=t_\rho(k/L),\quad
 t_\rho(v)=\int_{|v|}^\infty\psi(u)(-\rho g'(\rho u))\,du,\quad \rho=L/K .
$$

The remaining weight $1-\psi(j/L)$ uses only $j\in[L,K]$. For S the omitted budget uses the multiplier $T$ and for B the squared multiplier is $T$. In particular the zero-mode factor of the first B pump term is $T(0)$, the mass of the omitted mixture.

The planar autocorrelation $g$ is $C^2$ with bounded second derivatives. Each second derivative can be split between two $L^2$ first derivatives of $\chi$, and translations are continuous in $L^2$. Since $\nabla g(0)=0$, $\|t_\rho\|_{C^2}\le C\rho^2$ on its support $|v|\le2$. At the origin use $t_\rho(v)=t_\rho(0)+g(\rho v)-1$ for $|v|\le1$. Its plane inverse transform has $L^1$ norm at most $C\rho^2$ by Cauchy–Schwarz with weight $(1+|h|^2)^{-1}$ and Plancherel through two derivatives. Scaling and periodization give the same bound for the torus convolution kernel. Its supremum is at most $C\rho^2 L^2$ by counting frequencies. Interpolating the kernel norms and using Hölder gives the pointwise bounds

$$
 \|T(Y^2)\|_\infty\le C\rho^2 L^{4/p}\|Y\|_{p,x}^2,\qquad
 \|TY\|_\infty\le C\rho^2 L^{2/p}\|Y\|_{p,x} .\tag{A19}
$$

The omitted pumps in units $A$ have magnitude $O(\rho^2)$ since each sharp pump is in $[0,A]$. In the B damping, the drag and differentiated-square terms have this bound by Parseval and the global balance. The remaining term is at most $C\delta\mathbb E[P\|T(Y^2)\|_\infty]\le C_{m_*}\rho^2 L^{4/p}p$ in these units. For S put $Z=TY$. Its drag has the required $O_{m_*}(\rho^2)$ bound by $\|Z\|_2\le C\rho^2$ and the sixth moment of $Y$. The absolute value of the normalized viscous contribution is bounded by

$$
 \delta E|Y^2\nabla Z\cdot\nabla Y|+\delta E|ZY||\nabla Y|^2
 \le (\delta E|\nabla Z|^2)^{1/2}(\delta E Y^4 |\nabla Y|^2)^{1/2}
 + (\delta\mathbb E[P\|Z\|_\infty^2])^{1/2}\sqrt{\theta/2}.
$$

The first product is $O_{m_*}(\rho^2)$ by Parseval and $2\delta E Y^4|\nabla Y|^2=\int s^4\,d\mu(s)\le F$. The second is at most $C_{m_*}\rho^2L^{2/p}\sqrt p$ by (A18)–(A19). Choose the smallest even $p\ge4\log(2+L)$. Both omitted **signed integrals** are bounded in absolute value by $C_{m_*}\rho^2\log(2+L)$ in $A$ units. This proves (A17). No bound on the integral of the absolute value over the omitted low cuts is needed.

### Both signs in a macroscopic interior interval

Write $a_j=\Pi_{S_{P_j}}/A$, $b_j=\Pi_{B_{P_j}}/A$, $w=1-\psi(j/L)$ and $\tau'$ for the tail bound in (A17). From $0\le\mathscr D=e_*+\int(4a_j-3b_j)d\sigma$ and $a_j^+,b_j^-\le p_{L,K}$ on the retained window,

$$
 \int w(4|a_j|+3|b_j|)\,d\sigma
 \le4(1-c)+7\tau'+14p_{L,K}.\tag{A20}
$$

Indeed the weighted integral of $4a_j^-+3b_j^+$ is bounded by $e_*+7\tau'+7p_{L,K}$, and the other signs add at most $7p_{L,K}$. With $w=\mathbf1_{[L,K]}$ the original $\tau$ also works. On a fixed interior interval $0<a\le j/K\le b<1$, $-g'(j/K)$ has a positive lower bound. To verify strict positivity, differentiate the bump autocorrelation and pair the first coordinate $w_1>0$ with $-w_1$ in the disk $|w|<1/2$. The integral for $-g'(t)$ is a positive multiple of the integral of $w_1[\chi(w-te_1)-\chi(w+te_1)]$. The integrand is nonnegative and strictly positive near $(t/2,0)$ for $0<t<1$. Thus when $L/K\to0$ and the right side tends to zero, both normalized sharp exports tend to zero in $L^1(dj/K)$ on each such interval. This permits exceptional individual cutoffs.

## 7. A separate necessary growth condition from the gradient balance

This extension assumes the stationary gradient Itô balance, finite second-derivative and cubic gradient moments, and the regularity for the following integrations. Put

$$
 P_0=E|\nabla Y|^2=v/(2\delta),\quad J_0=E[Y^2|\nabla Y|^2]=\theta/(2\delta),\quad
 D_0=E|\nabla^2Y|^2,\quad T_3=E|\nabla Y|^3,\quad \Omega=\sum_k |k|^2q_k/q .
$$

Let $s_U$ be the operator norm of the symmetric strain of $U$. On the torus $D_0=E|\Delta Y|^2$. Differentiate the normalized equation, discard the zero advective integral, and use the absolute strain bound to obtain

$$
 xP_0+\delta D_0\le\Omega/2+R\|s_U\|_3 T_3^{2/3} .
$$

Integrating $T_3$ by parts gives $T_3=-E[Y\operatorname{div}(|\nabla Y|\nabla Y)]$. The derivative of $v\mapsto |v|v$ is $|v|(I+e\otimes e)$ at $v\ne0$, $e=v/|v|$, and zero at zero. In dimension two the matrix in parentheses has Frobenius norm $\sqrt5$. Thus $P_0^{3/2}\le T_3\le\sqrt{5J_0D_0}$. Divide the squared upper bound by $T_3^{2/3}\ge P_0>0$ and substitute the gradient balance. This yields

$$
 \boxed{\quad v^2\le10\theta\left(\frac{\delta\Omega}{v}+R\|s_U\|_3\right).\quad}\tag{A21}
$$

For completeness, the strain has $\|s_U\|_3\le(1+\sqrt2)^{4/3}F^{1/6}$. Here is a direct torus proof. For a real mean-zero trigonometric polynomial $f$, choose a unit vector $e$ not orthogonal to any nonzero lattice frequency and use the directional transform $H_e$ with multiplier $-i\operatorname{sgn}(k\cdot e)$. All frequencies of $f+iH_e f$ lie in the strict positive half-plane. Its fourth power has zero spatial mean. Taking real parts gives $\|f\|_4^4+\|H_e f\|_4^4=6\langle f^2(H_e f)^2\rangle$, so $\|H_e f\|_4\le(1+\sqrt2)\|f\|_4$. The Riesz multiplier $-ik_i/|k|$ is the uniform angular average of $(\pi/2)e_iH_e$ and $(\pi/2)\operatorname{avg}|e_i|=1$. Hence each Riesz operator has the same bound by the triangle inequality. Approximation extends the bounds to smooth fields, and averaging fourth powers extends them to the stationary ensemble. The two independent strain entries are, up to signs, $R_1 R_2Y$ and $(R_1^2-R_2^2)Y/2$, with $R_i$ the Riesz operators. Their Euclidean length is $s_U$, since the strain is symmetric traceless. Thus $\|s_U\|_4\le\sqrt2(1+\sqrt2)^2 F^{1/4}$. The sum of squared symbols equals $1/4$ on every nonzero mode, so $\|s_U\|_2=1/2$. Interpolation proves the claimed third-moment bound.

If $v$ stays bounded away from zero and (A9) holds, (A11) and (A21) require $R\to\infty$ and, quantitatively, $\liminf R(1+y)\sqrt z>0$. Thus bounded $R$ supplies a different route to a directional obstruction, without a small-ball assumption on $Y$. In regimes with $M$ increasing and fixed $q$ this extra condition can be weak.

## 8. Attempts to falsify or overextend the endpoint law

1. **Exact stationary shell.** Force one Laplace eigenshell of radius $k_0$ and take its stationary Gaussian Ornstein–Uhlenbeck solution. The streamfunction is proportional to the vorticity, hence $N=0$ and every transfer is zero. Here $M=q/[2(\alpha+\nu k_0^2)]$, $m=\alpha/(\alpha+\nu k_0^2)$, $v=\theta=1-m$ and $F=3$. With fixed $\alpha,\nu>0$ and $K\to\infty$, $p=0$ but $v>0$ and the law has no atom. This falsifies dropping all scale control from the implication. In this example $y\sqrt z$ diverges and the sharp enstrophy export above the shell vanishes. Sending $\nu\to0$ with $y\to0$ at fixed positive drag instead gives the allowed Gaussian endpoint $v_0=0$.
2. **Exact scalar stress test.** Choose $0<v<1$, $m=1-v$, $0<a<1$, $b=(1-va)/m$, and let $G_c$ denote the centered Gaussian with variance $c$. Take $\mathsf P=vG_a+mG_b$, $\mu=v(1-ma)G_a+m(1-mb)G_b$. These are positive with masses $1,v$, $EY^2=1$, $\mu\le\mathsf P$ and $\theta=va(2-a)$. Gaussian integration by parts proves (A3) for every allowed test. As $a\downarrow0$ the possible nonzero atom occurs exactly. This is a check of the scalar constraints only. No field solving the Navier–Stokes equation is constructed by these measures.
3. **Sharp-filter pitfall.** Applying Jensen directly to $P_K$ would assume a nonnegative spatial kernel. Squaring a bound for mean tail energy would likewise lose control of random fluctuations. Equations (A15)–(A16) instead use interpolation, the positive auxiliary increment form, and an explicit growing norm for the disk.
4. **Projection and scope.** A solver-mode projection adds the nonlinear defect to (A3) and to global moment identities. Finite Galerkin checks must measure the defect separately. The results constrain joint stationary means under uniform drag. They do not establish scale-locality, a turbulent family realizing an atom, or a changed energy spectral exponent.


## 9. Interior selection when the top radius can reach dissipation

The sharp-window results permit a smaller comparison scale chosen from the data. This avoids a viscosity hypothesis at the original upper radius in a useful regime. Assume the product identities of §6, $K\to\infty$, $\delta\to0$, $p=p_{L,K}\to0$ and $L\ge1$ (one may raise a smaller $L$ to one). Put $\Lambda=L^2\log(2+L)$. If

$$
 \sqrt\Lambda=o(\min(K,\delta^{-1/2})),\tag{A22}
$$

choose $\sqrt\Lambda\ll J\ll\min(K,\delta^{-1/2})$ where $a\ll b$ in this section means $a/b\to0$. Use $p_{L,J}\le p$ and (A17) at $J$. Then $z_J=O(p+\Lambda/J^2)\to0$, $y_J\to0$ and $J\to\infty$. Consequently the law (16) holds along any subsequence with $v\to v_0$. Above the force support the sharp enstrophy export is nonincreasing in the radius by the two nonnegative damping sums in (A2). Hence, on that subsequence,

$$
 \limsup 2\Pi_{Z_{P_K}}/q\le v_0=\lim 2\Pi_{Z_{P_J}}/q .
$$

In particular a positive liminf of the flux fraction at $K$ still forces a positive atom. No equality with the flux at the original $K$ is required here.

Under the stronger assumption

$$
 \Lambda=o(\min(K,\delta^{-1/2},1/p)),\qquad 1/0=+\infty,\tag{A23}
$$

choose $\Lambda\ll J\ll\min(K,\delta^{-1/2},1/p)$, for example the geometric mean of the two bounds. Then $J z_J\to0$. On any fixed interior interval $0<a<b<1$, $aJ\le j\le bJ$, (A16) gives uniform $L^4$ tail convergence. Equation (A14) gives uniform $\Pi_{C_{P_j}}/A\to0$, and (A2) gives uniform $2\Pi_{Z_{P_j}}/q-v\to0$. At the same time (A20) controls the mean absolute B and S exports on this interval. In particular some common sharp radius $j$ there satisfies

$$
 (|\Pi_{C_{P_j}}|+|\Pi_{B_{P_j}}|+|\Pi_{S_{P_j}}|)/A\to0,
 \qquad 2\Pi_{Z_{P_j}}/q-v\to0 .
$$

This follows by choosing a point where the sum of the two normalized absolute B and S exports is no larger than twice its interval mean, with any point of zero sum if the mean vanishes. For bounded $L$, both (A22) and (A23) follow from the three limits $K\to\infty$, $\delta\to0$, $p\to0$. The conclusions concern normalized transfers at interior scales, leaving the absolute size of a putative plateau open.
