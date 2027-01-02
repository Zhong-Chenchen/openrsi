# The mixing profile of the counterexample

This supplement gives matching lower and upper time scales for the specific potentials in [the proof](solution.md). The counterexample inequality there is independent of this refinement. Use the same notation, in particular $D=d+1$, $m=\lceil\sqrt{\log d}\rceil$, $a=3/4$, $J=10000$ and $T=B m$, where $B=8(J+201)$.

Define

$$
 \tau=200+\sqrt{J/|\log a|},\qquad
 G(t)=\|N(0,1-e^{-2t})-N(0,1)\|_{\rm TV}\quad(t>0).
$$

For each fixed $s>0$, away from $s=\tau$, the joint TV at $n=\lfloor s m\rfloor$ converges to

$$
 \begin{cases}
 1 & 0<s<\tau,\\
 G(s/B) & s>\tau.
 \end{cases} \tag{14}
$$

In particular every fixed level $0<u<1$ has a mixing time limit

$$
 \lim_{D\to\infty}\frac{t_D(u)}m=\max\{\tau,B G^{-1}(u)\}. \tag{15}
$$

## The fast block

For $0<s<200+J$, the radii in Section 2 satisfy

$$
 \frac{\log r_{\lfloor sm\rfloor}}{m^2}\longrightarrow
 -\frac{|\log a|}{2J}(s-200)_+^2. \tag{16}
$$

On the prefix, $a^{2i}/2\le r_i\le a^{2i}$ suffices. On plane $j$, $a^{j+2}\le c_i\le a^j$ by the two eigenvalues and (1), so $\log c_i=j\log a+O(1)$ uniformly. If $p=(\lfloor sm\rfloor-N)_+$ steps have been taken after the prefix, the sum of their plane indices is $p^2/(2J)+O(p+1)$, by summing $\lfloor k/J\rfloor+1$ over $0\le k<p$. Dividing by $m^2$ proves (16). Since $\log d/m^2\to1$, $\sqrt d\,r_n$ dominates $\sqrt{\log(ed)}$ for $s<\tau$ and tends to zero for $\tau<s<200+J$.

Let $f_d(x)=\min_S|x-S A_d z|$, with the minimum over permutation matrices. It is 1-Lipschitz as distance to a set, and sorting minimizes the squared distance by rearrangement. For $U=q_n(Z)$ with $Z\sim\Gamma$ and $S$ sorting $Z$, monotonicity gives $f_d(U)=|SU-A_d z|$. By (7),

$$
 \left(\mathbb E\left|f_d(U)-|A_d(q_n-z)|\right|^2\right)^{1/2}
 \le C\sqrt{\log(ed)}.
$$

The deterministic center $R_n=|A_d(q_n-z)|$ equals $(1+o(1))\sqrt d\,r_n$ by (6)–(8). The same induction as in (12) gives $W_2(\delta_0P^n,\nu_n)\le C\sqrt{\log(ed)}/(1-L)$ at *every* earlier step. Applying the Lipschitz bound in a coupling and the triangle inequality in $L^2$ therefore gives

$$
 \mathbb E_{\delta_0P^n}(f_d-R_n)^2=O(\log(ed)),\qquad
 \mathbb E_{\pi_{\rm f}} f_d^2=O(\log(ed)).
$$

For the stationary estimate use (7) with $z$ and the invariant comparison in Section 6. For $s<\tau$, the event $f_d>R_n/2$ consequently has probability tending to one for the fast chain and to zero in stationarity. This supplies the matching TV lower bound from the exact minimum.

For $s>\tau$ pick $s'$ strictly between $\tau$ and $\min(s,200+J)$, possible since $J|\log a|>1$. At $n'=\lfloor s'm\rfloor$, $W_2(\nu_{n'},\Gamma)\le (1+o(1))\sqrt d\, r_{n'}=o(1)$. The remaining $n-n'$ steps give a geometric factor $L^{n-n'-1}$ on the $O(\sqrt{\log(ed)})$ error and then one TV smoothing step. This proves that the fast block has cutoff at $\tau m$ in the sense that its mixing time divided by $m$ tends to $\tau$ at every fixed level.

## The joint chain

The independent slow coordinate has normalized variance $1-(1-1/T)^{2n}\to1-e^{-2s/B}$. Projection and the product triangle inequality give (14). For $q=1-e^{-2t}$ the crossing of the two centered normal densities occurs at $\pm c$, where $c^2=-q\log q/(1-q)$. Hence

$$
 G(t)=2[\Phi(c/\sqrt q)-\Phi(c)].
$$

It is continuous, tends to 1 as $t\downarrow0$ and to 0 as $t\to\infty$. Strict decrease follows by testing the maximizing centered interval for the larger variance at the smaller variance. Thus $G^{-1}$ exists. Times immediately below and above the right side of (15) have limiting TV strictly above and below $u$, respectively, by (14). Monotonicity and an arbitrarily small time bracket imply (15), including $u=G(\tau/B)$. No value of (14) at the jump is needed.

## Nonlinearity and detailed balance

A quadratic fast block with these Hessian bounds could not have the time scale just proved, by the dimension-dependent lower bound in [baseline.md](baseline.md). Thus the fast potentials are genuinely nonquadratic for all sufficiently large dimensions. In fact these fast kernels are nonreversible. The stationary density $p$ is smooth and strictly positive by Gaussian convolution. If detailed balance held then

$$
 \log p(x)-|y-F(x)|^2/(2\sigma^2)=
 \log p(y)-|x-F(y)|^2/(2\sigma^2)
$$

would hold everywhere by continuity. Mixed derivatives in $x_i,y_j$ would force $\partial_i F_j(x)=\partial_j F_i(y)$ for every $x,y$. This makes $DF$ constant and $V^{\rm f}$ quadratic, a contradiction. The scalar Gaussian symmetry used to compute (5) and the coupling with the actual invariant measure in (12) are valid in this nonreversible setting.

## What happens to the variance deficit

At $n=n_*+m$ the fast law has $W_2$ distance $o(1)$ to $\pi_{\rm f}$ by Section 6. Both laws have second moments $O(d)$, since $F(0)=0$ and the update bounds the next second moment by $L^2$ times the previous one plus $\sigma^2d$. For any coupling of random vectors $X,Y$, the difference between their centered root mean squares is bounded in absolute value by $(\mathbb E|X-Y|^2)^{1/2}$, by the reverse triangle inequality and centering. Multiplying by the sum of the two root mean squares and taking the infimum gives

$$
 \left|\operatorname{tr}\operatorname{Cov}(X_n^{\rm f})-
 \operatorname{tr}\operatorname{Cov}_{\pi_{\rm f}}(X)\right|=o(\sqrt d).
$$

For every quadratic block with the same spectral bounds, the missing trace at that time is $\sum_i s_i^2 a_i^{2n}\ge\sigma^2 d(11/20)^{2n}$ by the exact laws in [baseline.md](baseline.md). This dominates $\sqrt d$ because $n=O(\sqrt{\log d})$. Thus even the order of the quadratic variance deficit cannot hold uniformly over these smooth nonlinear potentials.
