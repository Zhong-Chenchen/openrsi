# Zero global fourth-moment drift can hide a reversed shell export

[The resolution audit](grid.md) distinguishes product aliasing and truncating a correctly computed nonlinear output. Here all convolutions are exact. This result concerns diagnostics on given resolved data. It does not estimate the change of the fluid state when a numerical solver is rerun at another resolution.

## 1. A posteriori output checks

Let $w$ be a real trigonometric polynomial on the $2\pi$ torus supported on $|k|\le m_*$, $N=-u\cdot\nabla w$ its **full** Euler nonlinearity, $P=P_\Lambda$ the solver's orthogonal projection, $Q=1-P$ and $\Lambda\ge m_*$. For a real even diagnostic filter $G$ supported on $|k|\le K\le\Lambda$, write $\Delta_A=\Pi_A(PN)-\Pi_A(N)$, where only the nonlinear input to the first variation changes. From [Eq. (7)](stationary.md),

$$
\begin{aligned}
 \Delta_C&=0,\\
 \Delta_B&=4\langle G^2(w^2) w\,QN\rangle,\\
 \Delta_S&=3\langle (Gw) w^2\, QN\rangle .
\end{aligned}\tag{1}
$$

These are signed errors in the **export** convention. Let $Q_a=1-P_a$ and $T=\|QN\|_2$. Orthogonality and addition of spectral supports give the certificates

$$
\begin{aligned}
 |\Delta_B|&\le 4T\,\|G^2(w^2)\|_\infty\,\|Q_{\Lambda-K}w\|_2,\\
 |\Delta_S|&\le 3T\,\|Gw\|_\infty\,\|Q_{\Lambda-K}(w^2)\|_2.
\end{aligned}\tag{2}
$$

In each line the low part of the last field, multiplied by the filtered field, has maximum radius $\Lambda$ and pairs to zero. The remaining product obeys Cauchy–Schwarz. In particular $m_*+K\le\Lambda$ protects B. The analogous sufficient condition for S is $2m_*+K\le\Lambda$, or simply $\Lambda\ge2m_*$ since then $T=0$. One can evaluate $T^2=\langle(u\cdot\nabla w)^2\rangle-\|PN\|_2^2$ by exact quartic quadrature. For a noncompact multiplier one must also account for its high-frequency tail in (1).

The observed Galerkin global nonlinear drift $d_4=4\langle w^3 PN\rangle$ determines one component of the error. Put $R=Q(w^3)$, $A_*=Q\nabla_w A$ where the gradient uses the spatial-mean inner product, and $a=\langle A_*R\rangle/\|R\|_2^2$ when $R\ne0$. Then

$$
 \left|\Delta_A+\tfrac14 a d_4\right|
 \le \|A_*-aR\|_2\sqrt{T^2-d_4^2/(16\|R\|_2^2)} . \tag{3}
$$

Indeed $\langle R,QN\rangle=-d_4/4$ by full Euler conservation. Project both factors of $\langle A_*,QN\rangle$ orthogonally off $R$ and apply Cauchy–Schwarz. For $R=0$ use $T\|A_*\|_2$. In particular $d_4=0$ alone leaves the perpendicular component undetermined. A counterexample below realizes an error large enough to reverse the stationary sign throughout a widening interval.

## 2. A zero-drift sign reversal

Use integers $j\ge1$, $n=200j$, $\Lambda=7n$, viscosity $n^{-4}$, and the same unit-rate lowest shell as in [the phase construction](stationary.md). Denote the symmetrized coefficient for an unordered distinct input pair by

$$
 M(p,q)=(p_yq_x-p_xq_y)(|p|^{-2}-|q|^{-2}).
$$

Use the real field $w=\sum_p A_p\cos(p\cdot z)$ with the following amplitudes. Each individual Fourier coefficient is $A_p/2$.

| Label | Wavevector | $A_p$ |
| --- | --- | --- |
| $e$ | $(1,0)$ | $-1$ |
| $D$ | $(n,n)$ | $2n$ |
| $D'$ | $(n+1,n)$ | $a=2(2n^2+2n+1)/(2n+1)$ |
| $H$ | $(0,6n)$ | $n$ |
| $p$ | $j(-680,1)$ | $8n$ |
| $q$ | $j(1080,11)$ | $8n$ |
| $v$ | $j(-800,-24)=-2(p+q)$ | $b$ |

Set

$$
 \delta=-\frac34 a n^3 [M(D,H)+M(D',H)]
       =\frac{n^2}{4}(34n^2+16n-1),\qquad
 b=\frac{-16\delta}{3(8n)^4 M(p,v)} . \tag{4}
$$

Since $M(p,v)=-17120(1/462401-1/640576)<-1/100$ and $8n^4<\delta<9n^4$, we have $0<b<2$. All vorticity frequencies are at most $6n$, strictly below $\Lambda$. The full force $f=Lw-N$ makes the profile exactly stationary. The projected force $Pf$ makes the same profile exactly stationary under Galerkin dynamics. Both drives have support in $n/2\le|k|\le12n$. Both budgets use their own force. The full and projected force differ at high outputs, even though the input field and all retained force modes agree.

**Support and resonances.** Among distinct high representatives (allowing either sign), the only near-cancelling pair with nonzero length below $n/2$ is $D'-D=e$. To check the bound, the three additional letters $p,q,v$ have absolute horizontal components $3.4n,5.4n,4n$ with minimum difference $0.6n$. Their sums with the original carriers cannot approach zero horizontally. The H carrier is separated from both D carriers vertically. The low Euler stress from the D pair is $l=-\cos x$, as in (2)–(3) of the phase construction. It cancels $Ll$ in $f$.

For a closed product of up to five inputs, let $r_p,r_q,r_v$ be signed counts. Closure in $y$ modulo $200j$ forces $r_p+11r_q-24r_v=0$, since its magnitude is at most 120. As $|r_p-2r_v|\le10$, this gives $r_p=r_q=2r_v$. Thus the new letters either occur in cancelling pairs or constitute the entire quintet $p,p,q,q,v$ or its negative. In the first case the remaining leading directions $(1,1),(0,6)$ are independent, and each must be paired with its opposite. A nontrivial offset then comes only from $D'-D$ or its opposite and low $e$ letters.

**True exports.** For $2\le K<n/2$, the only low harmonics of $w^2$ are 0, 1, 2. The only stress at the fundamental comes from the D pair. In the transfer calculation (4)–(6) of the phase construction the triple and quartet with nonzero slow offsets are now absent. The new high letters through degree four enter only in opposite pairs. With $M_D=(4n^2+a^2)/2$ and $M_o=(129n^2+b^2)/2$ one obtains

$$
 (\Pi_E,\Pi_Z,\Pi_C,\Pi_B)=(-1/2,-1/2,-3/2,-1),\qquad
 \Pi_S=-3/4-9M_D/4-3M_o<0 . \tag{5}
$$

**Projected S.** From (1) every surviving term in $\Delta_S$ has at least one low letter from $Gw=l$. Another low letter coupled inside $QN$ is impossible since $6n+1<7n$. The only contributing quintets are $(-e,D',-D,H,-H)$ and its negative. In detail, an unmatched low offset needs a $D'-D$ difference. With one additional opposite high pair, a new letter of size at most $5.41n$ plus a D letter has length below $7n$, as do any two D letters. The remaining option H admits exactly the discarded pairs $(D',H)$ and $(-D,-H)$ in the displayed quintet. Each of the two remaining high letters can occupy either slot of $w^2$. Including conjugacy and the factor 3, this gives

$$
 \Delta_S=3\cdot2\cdot2\left(-\frac{a n^3}{16}\right)
          [M(D',H)+M(D,H)]=\delta.
$$

Therefore $\Pi_S(PN)=\Pi_S(N)+\delta>0$ because $|\Pi_S(N)|<210 n^2$. C and B are unaffected by (1)–(2), and the two quadratic gradients are retained. There is no quadrature error anywhere in this argument.

**Global cancellation.** The mixed quintets above contribute $4\delta$ to $4\langle w^3 QN\rangle$ since the low letter has three possible slots in $w^3$. For the pure high quintet, only $p+v$ lies outside the cutoff among distinct-letter sums. Its length is $j\sqrt{1480^2+23^2}>7n$. Equal-letter interactions have zero multiplier. The remaining factors $p,q,q$ have three orderings. Together with the conjugate this contributes

$$
 4\cdot2\cdot3\,\frac{(8n)^4 b}{32}M(p,v)=-4\delta .
$$

Hence $4\langle w^3 QN\rangle=0$ and $d_4=0$ **exactly**. The two systems each have zero total nonlinear fourth-moment drift and exact low/high complementary balances, with reversed signs for S throughout the gap. This tests a resolution diagnostic used in [Bowman §5](https://www.math.ualberta.ca/~bowman/publications/t4.pdf). It establishes no numerical error in the published simulations.

## 3. Reproduction

Run the [standard-library verifier](../src/truncation.py) with Python 3.10+ and compare with [the exact rational table](../results/truncation.json). It evaluates both forcings and all five gradients independently of (4)–(5), checks withdrawal of the compensating wave, and scans the nonlinear cutoff.

~~~sh
python3 -B src/truncation.py
~~~

At $n=200$ the full S export is approximately $-8100905.87$. At output radius 1400 the measured value is $+13623889094.13$ with zero global drift. At 1420 the correct S export has already returned, but the global drift is $54527960000$. Both checks agree with the full system at 1500 and 2400. The last case in the JSON preserves an exploratory variant with amplitudes $n$ on $p,q$ and $b$ multiplied by $8^4$.
