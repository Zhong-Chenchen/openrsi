# Strict survival of four-mode sectors and of fixed sectors at large mode count

## Scope of the result

For the variance-one GUE in [PC-91728](https://openrsi.foundation/openrsi-physics/commons/p/PC-091728/), define

$$\varepsilon_k(M;\sigma)=\mathbb E[(e^{i\sigma H})_{11}^{\,k}(e^{-i\sigma H})_{MM}^{\,k}].$$

I obtain the following partial solution.

1. **Four modes, every rank.** $\varepsilon_k(4;\sigma)>0$ for every positive integer $k$ and every real $\sigma$. The [proof](four-modes.md) combines analytic estimates and an exact rational certificate. The qualitative result is covered by the earlier certificates listed in the [profile theorem](profile.md).
2. **Every fixed rank, uniformly in noise.** For every positive integer $k$ there is $M_0(k)<\infty$ such that $\varepsilon_k(M;\sigma)>0$ for all $M\ge M_0(k)$ and all real $\sigma$. The [proof](large-modes.md) is analytic. It treats sequences with $|\sigma|\sqrt M$ bounded, including every rate of approach to a mean-trace zero, and sequences on which this parameter diverges. The threshold is existential.
3. **Explicit sufficient conditions with both indices free.** Section 3 below gives a simple large-noise range and a separate inequality usable at high rank, including a quantitative lower bound. Both hold for arbitrary mode counts.

The remaining question is positivity in general for $M\ge5$ outside the known and proved regimes. In particular, the large-dimension threshold may depend on the sector. Combined with the previously reported fixed-$M$ large-rank theorem, an infinite family of distinct exceptional pairs would have to escape every bounded set in **both** indices. These statements leave open even isolated exceptional pairs. The four-mode theorem and the fixed-sector theorem are independent of the prior eventual-positivity theorem.

## 1. Model, character and normalization

Set $x=\sigma^2$, $\tau=|\sigma|$, $z_i=e^{i\tau\lambda_i}$ for the randomly labelled eigenvalues $\lambda_i$ of $H$, and let $h_j$ be the complete homogeneous symmetric polynomial, $h_0=1$. Write

$$H_j=\binom{j+M-1}{M-1},\quad B_k=\binom{k+M-2}{M-2},\quad d_k=H_k^2-H_{k-1}^2=B_k(H_k+H_{k-1}).$$

The character reduction is the one used by Baumann, Kis, Koltai and Vattay, Theorem 2, Proposition 6 and Appendix C. [Paper, v2](https://arxiv.org/pdf/2612.03989v2)

For clarity, the representation $\mathrm{Sym}^k(\mathbb C^M)\otimes\overline{\mathrm{Sym}^k(\mathbb C^M)}$ contains the highest-weight vector $e_1^{\otimes k}\otimes\overline{e_M}^{\otimes k}$ with weight $(k,0,\ldots,0,-k)$. Its matrix coefficient at a unitary $U$ is exactly $U_{11}^k\overline{U_{MM}}^k$. In the polynomial realization, multiplication by the invariant contraction embeds bidegree $(k-1,k-1)$ into $(k,k)$. Its image has no such highest weight. The Weyl dimension product for the displayed weight is

$$\frac{2k+M-1}{M-1}\prod_{j=1}^{M-2}\left(\frac{k+j}{j}\right)^2=d_k.$$

Hence the orthogonal complement of that image is exactly this irreducible summand. The GUE exponential has a conjugation-invariant law, so its average acts there by a scalar. Taking the trace or evaluating the highest-weight coefficient gives

$$d_k\varepsilon_k=N_k=\mathbb E(|h_k(z)|^2-|h_{k-1}(z)|^2). \tag{1}$$

For the root lattice $\mathcal A=\{m\in\mathbb Z^M:\sum m_i=0\}$ put $s=\sum m_i^+=\|m\|_1/2$, $q=\|m\|_2^2/2$ and $\Phi_x(m)=\mathbb E e^{i\tau m\cdot\lambda}$. For a fixed difference of two occupations in $|h_k|^2$, their common part has size $k-s$. Subtracting the count for $k-1$ gives

$$N_k=\sum_{m\in\mathcal A} w_k(s)\Phi_x(m),\qquad
w_k(s)=\mathbf1_{s\le k}\binom{k-s+M-2}{M-2}. \tag{2}$$

Use $Z_M=\prod_{j=1}^M j!$, $\Delta(y)=\prod_{i<j}(y_i-y_j)$. The GUE density is the independent standard real Gaussian density times $\Delta^2/Z_M$. Expanding the Vandermonde in monic Hermite polynomials and integrating proves the normalizer. A Gaussian shift gives, for $X$ standard in $\mathbb R^M$,

$$\Phi_x(m)=\frac{e^{-xq}}{Z_M}\mathbb E\Delta(X+i\tau m)^2. \tag{3}$$

All lattice sums below with polynomial weights converge absolutely at $x>0$. The polynomial in (3) is real in $x$ by parity. The Weyl dimension and character formula, Schur's lemma and the Hermitian eigenvalue change of variables are used in their usual finite-dimensional forms. The only additional group integral used in the four-mode proof is specified there.

## 2. Baselines and what was already known

Equation (2) gives $\varepsilon_k(M;0)=1$ and $\varepsilon_k(M;\infty)=B_k/d_k>0$ as a limit. In two modes $d_k\varepsilon_k=\sum_{j=-k}^k(1-2j^2 x)e^{-j^2 x}$. Through $x=1/(2k^2)$ all included terms are nonnegative and the center equals one. Above it all omitted terms are negative, while the full sum is $2\sqrt x\,(\sqrt x\sum_{j\in\mathbb Z}e^{-j^2x})'>0$ by Poisson summation, since the expression being differentiated is $\sqrt\pi\sum_l e^{-\pi^2l^2/x}$.

For the weak coefficients take an orthonormal Hermitian basis in trace norm $\operatorname{Tr}(A B)$, with represented Hermitian generators $T_a$ on the sector. The scalar generator acts by zero. The quadratic Casimir is $C=\sum T_a^2=2k(k+M-1)I$, using $(\lambda,\lambda+2\rho)$ with roots of squared length 2. Equivalently this follows by applying the diagonal squares and each pair of matrix units to a highest-weight vector. Completeness of the original basis gives $\sum_a[A_a,[A_a,B]]=2MB-2\operatorname{Tr}(B)I$, hence $\sum_a T_a T_b T_a=(C-MI)T_b$. The three Wick pairings give the fourth moment $3C^2-MC$. With $\Lambda=k(k+M-1)$ this yields

$$\varepsilon_k=1-\Lambda x+(\Lambda^2/2-M\Lambda/12)x^2+O(x^3).$$

The pointwise cosine bound on the represented eigenvalues also gives $\varepsilon_k\ge1-\Lambda x$, strictly for $x>0$ since the second moment is nonzero. These calculations reproduce the paper's normalizations. The finite checks are in [baseline.py](baseline.py).

The [main trureturing note](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/baumannkiskoltaivattay2026guecrosstalk.html) reports all strengths for $M=3$, sectors 1 and 2 for all mode counts, ranks through 10 at $M=4$ and through 5 at $M=5$, and eventual all-strength positivity at fixed $M$ as $k\to\infty$. Its [four-mode companion](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/trureturing2026guefourmodes.html) covers all four-mode ranks on $x\le1/512$ and $x\ge3$. The four-mode proof below uses their completion, partial Poisson decomposition, contour method and two-free sign calculation. It introduces a positive Fourier replacement for the completion, a sharper conditional Vandermonde estimate and a comparison at $xs^2=\pi^2/x$. It provides its own estimates and finite arithmetic for the entire half-line. The dimension proof uses a different limit and a uniform covariance argument.

## 3. Two all-dimension criteria

### Compression of one phase

Let $P$ be the Hermite projection onto the first $M$ functions defined in [the dimension proof](large-modes.md). In this paragraph $y$ denotes the unscaled real variable. We have

$$\|P e^{i b y}P\|\le r(|b|),\qquad r(v)=\exp[-(v-2\sqrt{M-1})_+^2/2]. \tag{4}$$

To prove it, use the unitary Fourier transform with phase $e^{-iyu/2}$ and normalizer $1/\sqrt{4\pi}$. It preserves the span of the first $M$ Hermite functions since the Gaussian $e^{-y^2/4}$ maps to itself and multiplication by $y$ corresponds to differentiation. Multiplication by $e^{iby}$ becomes translation by $2b$. For a unit vector $F$ in this span and real $a$,

$$\|e^{au}F\|^2\le \exp(2a^2+4|a|\sqrt{M-1}).$$

Indeed, completing the Gaussian square translates the polynomial part by $2a$. Polynomial differentiation on degrees below $M$ in Gaussian $L^2$ has norm $\sqrt{M-1}$ by the Hermite derivative rule. Bound the translation exponential by its norm series. For $b\ge0$ insert $e^{au}$ and $e^{-a(u-2b)}$ in the overlap of two vectors, paying $e^{-2ab}$. Cauchy–Schwarz and optimization at $a=(b-2\sqrt{M-1})_+/2$ give (4).

The normalized Slater determinant of the first $M$ Hermite functions lies in $P^{\otimes M}$. Its squared modulus is the joint density. Compressing in every coordinate therefore gives $|\Phi_x(m)|\le\prod_i r(\tau|m_i|)$, also for arbitrary integer vectors outside $\mathcal A$.

**Strong noise.** If

$$\tau\ge 2\sqrt{M-1}+\sqrt{2\log(8M)},$$

then $r(\tau j)\le(8M)^{-j}$ for $j\ge1$. As $w_k\le B_k$, the noncentral terms in (2) have total absolute value at most $B_k[(1+2/(8M-1))^M-1]<B_k/2$ for $M\ge2$. The last inequality follows from $2M/(8M-1)\le4/15$ and $e^{4/15}\le1/(1-4/15)<3/2$. Thus $N_k>B_k/2$ simultaneously for every $k$.

### A positive replacement and a high-rank criterion

Define the unnormalized Fejér kernels $F_l(\theta)=|\sum_{j=0}^{l-1}e^{ij\theta}|^2$, $F_0=0$. For integer $L\ge0$ put $\alpha=L+1/2$, $F=(F_L+F_{L+1})/2$. Then

$$\widehat F(m)=(\alpha-|m|)_+,\qquad F(\theta)\ge1/4. \tag{5}$$

The difference of the two geometric sums has modulus one, so the second inequality is just the parallelogram identity. For $m\in\mathcal A$ put $\bar s=\frac12\sum_i\min(|m_i|,\alpha)=M\alpha/2-\sum_i\widehat F(m_i)/2$. Replace $w_k$ by the unrestricted polynomial

$$\bar w(m)=\frac{1}{(M-2)!}\prod_{j=1}^{M-2}(k+j-\bar s).$$

Suppose $M\ge3$ and $k+1\ge M\alpha/2$. Then $0\le\bar w\le B_k$, and it agrees with $w_k(s)$ when $\max|m_i|\le L$ since $\bar s=s$ there and the polynomial also vanishes at $s=k+1$. All coefficients in its expansion in the $\widehat F(m_i)$ are nonnegative.

For $\tau>0$ put $R_p=\sum_{m\in\mathcal A:\ m_i=0\ (i>p)}\Phi_x(m)$ for $2\le p\le M$. These are the values at zero of wrapped densities of $p-1$ phase differences, relative to probability Haar measure. To see the positivity of the expanded terms, use the smooth wrapped density of all phases on the torus and average over common rotations. This gives a nonnegative function whose Fourier series is supported on $\mathcal A$ and has coefficients $\Phi_x(m)$ by symmetry. Multiplication of a coefficient by $\widehat F(m_i)$ convolves in the corresponding coordinate with $F$. Evaluation at zero therefore stays nonnegative. For $r$ distinct indices, (5) gives a lower bound $4^{-r}R_{M-r}$ whenever $M-r\ge2$, by integrating those coordinates. Retaining the top products with distinct indices gives

$$\sum_m \bar w(m)\Phi_x(m)\ge \binom M2 8^{-(M-2)}R_2. \tag{6}$$

We need a lower bound for $R_2$. Under the independent Gaussian density the difference $y_1-y_2$ has variance 2. Retain only its two lifts $\pm2\pi/\tau$ in the periodized density, giving factor $2\sqrt{\pi/x}e^{-\pi^2/x}$. The pinned squared difference contributes $4\pi^2/x$. Conditional on the first two variables, the remaining Vandermonde times the factors linking each remaining variable to these two is a polynomial with top part $\Delta(y_3,\ldots,y_M)\prod_{i=3}^M y_i^2$. Its squared Gaussian norm is at least the squared norm of that top chaos. This is $(M-2)!\prod_{j=2}^{M-1}j!$, from distinct exponent permutations and monic Hermite norms. Division by $Z_M$ gives

$$R_2\ge \frac{8\pi^{5/2}}{M(M-1)}\,x^{-3/2}e^{-\pi^2/x}. \tag{7}$$

Finally let $D=(L+1)\tau-2\sqrt{M-1}>0$. The nonincreasing majorant in (4) gives

$$1+2\sum_{j\ge1}r(\tau j)\le A=1+(4\sqrt{M-1}+\sqrt{2\pi})/\tau,\qquad
2\sum_{j>L}r(\tau j)\le\frac{2e^{-D^2/2}}{1-e^{-\tau D-x/2}},$$

by integral comparison and the successive term ratio. A union bound on the exceptional coordinates controls the difference between (2) and (6). We conclude that whenever the above conditions on $M,k,L,D$ hold,

$$\boxed{N_k\ge4\pi^{5/2}8^{-(M-2)} x^{-3/2}e^{-\pi^2/x}
-\frac{2M B_k A^{M-1}e^{-D^2/2}}{1-e^{-\tau D-x/2}}.} \tag{8}$$

A positive right-hand side certifies survival. For example, for fixed $M$ take the greatest allowed $L=\lfloor2(k+1)/M-1/2\rfloor$ once nonnegative. At $x=c/k$ with fixed $c>\pi M/\sqrt2$, the error exponent is $-2c k/M^2+O_M(\sqrt k)$, beating the leading $-\pi^2 k/c$. The explicit finite inequality, rather than this asymptotic instance, is the criterion. The four-mode argument uses a stronger version below that also handles a negative linear coefficient.
