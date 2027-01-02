# Four modes at every noise strength and every rank

**Theorem.** For $H\sim\mathrm{GUE}(4)$ in the normalization of PC-91728, $\varepsilon_k(4;\sigma)>0$ for every $k\ge1$, $\sigma\in\mathbb R$.

Use the notation of [the main answer](solution.md), in particular $x=\sigma^2$, $q=\|m\|^2/2$, $s=\|m\|_1/2$, $N_k=d_k\varepsilon_k$, $Z_4=288$. We have $N_k(0)=d_k$. Throughout the rest of the proof $x>0$. Define

$$K=k+3/2,\qquad Y=\pi^2/x,\qquad W(s)=\tfrac12[(K-s)^2-1/4].$$

In (2) of the main answer, $w_k(s)=\mathbf 1_{s\le k} W(s)$. We use the following cover.

| Strength | Condition | Argument |
|---|---|---|
| $0<x\le1/48$ | $(k+3)^2x\le36$ | shifted ball, Section 4 |
| $0<x\le1/6$ | $(k+3)^2x\ge36$ | completion and cutoff, Sections 1–3 |
| $x\ge1/6$ | $x(\lfloor k/2\rfloor+1)^2\ge216$ | direct Fejér approximation, Section 2 |
| $x\ge40$ | every rank | absolute tail, Section 1 |
| remaining compact intervals | $1\le k\le69$ | exact arithmetic, Section 5 |

Here and below the numbered sections refer to this file. The [main note](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/baumannkiskoltaivattay2026guecrosstalk.html) and its [four-mode companion](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/trureturing2026guefourmodes.html) supply the starting completion, inclusion–exclusion and contour ideas. We rederive the estimates we need, including their two-free sign bound. Our comparison of the two errors with different positive contributions is essential for the stated cover.

## 1. Gaussian estimates and the two pinned densities

For a complex vector $z$ of length four,

$$|\Delta(z)^2|\le(2\|z\|^2/3)^6,$$

by arithmetic–geometric mean on the six squared distances and $\sum_{i<j}|z_i-z_j|^2\le4\|z\|^2$. For a standard Gaussian $G$ in any subspace of dimension at most four, $\|\|G\|^2\|_{L^6}\le15$, since the sixth moment at dimension four is $4\cdot6\cdot8\cdot10\cdot12\cdot14<15^6$. Thus by Minkowski, with $c_0=(2/3)^6/288$,

$$|\Phi_x(m)|\le c_0(2xq+15)^6e^{-xq}\le(xq)^6e^{-xq}\quad(xq\ge20), \tag{1}$$

where the first bound holds for every $xq$. For integer $q\ge1$ there are at most $(2\sqrt{2q}+1)^3\le64q^2$ choices, by the first three coordinates. Since $w_k(s)\le B_k$, at $x\ge40$ the entire nonzero contribution divided by $B_k$ is bounded by

$$64x^6\sum_{q\ge1}q^8e^{-xq}\le128x^6e^{-x}<1.$$

Here the successive ratios are at most $2^8e^{-40}<1/2$ and the last function decreases. This proves the large-$x$ row.

Recall $R_p$ from the main answer, the wrapped joint density of $p-1$ phase differences at zero. The two-pinned bound (7) there gives $R_2\ge10x^{-3/2}e^{-Y}$. For $x\le1/6$ we strengthen it to

$$R_2\ge4000x^{-11/2}e^{-Y},\qquad R_3\le x^{-1}(8Y+15)^6e^{-4Y}. \tag{2}$$

For $R_2$, again take the two nearest nonzero lifts. The two pinned variables are $Z\pm\sqrt Y$ with $Z\sim N(0,1/2)$. Relative to their center write $U_i=X_i-Z$ for the two free independent standard Gaussians $X_i$. Weight their law by $(X_1-X_2)^2/2$, a probability density multiplier leaving $Z$ independent. Under this weighting $\mathbb E U_i^2=5/2$, as follows from the second and fourth moments. Hence

$$\mathbb E[(Y-U_1^2)(Y-U_2^2)]\ge Y^2-5Y>0.$$

Jensen's inequality on the square of this product, restoring the factor 2 and pinned distance $4Y$, gives

$$R_2\ge\frac{2\sqrt{\pi/x}}{288}e^{-Y}\,4Y\cdot2(Y^2-5Y)^2
=\frac{\pi^{21/2}}{18}x^{-11/2}e^{-Y}(1-5/Y)^2.$$

Here $Y\ge54$. For $R_3$, two differences relative to a third variable have Gaussian covariance with diagonal 2 and off-diagonal 1. Their lifts are $(2\pi/\sqrt x)(l,r)$, with $0,l,r$ distinct or the summand vanishes. The half squared norm of the minimum-norm lift is

$$E=\tfrac{2Y}{3}(l^2+r^2+(l-r)^2)\ge4Y,\qquad E\ge Y\max(|l|,|r|)^2.$$

The remaining Gaussian is standard in the orthogonal complement of the two constraint directions. Applying the above norm estimate to the conditional expectation, including the Haar density factor, gives

$$R_3\le\frac{2\pi}{\sqrt3 x}\,c_0\sum_{l,r\ \mathrm{allowed}}(2E+15)^6e^{-E}.$$

For $u\ge4Y$, the logarithmic derivative of $(2u+15)^6e^{-u}$ is at most $-1/2$. Factor out its value at $4Y$. The remaining sum is bounded by $24+\sum_{j\ge3}8j e^{-27(j^2-4)}<25$ by grouping the maximum coordinate. As $2\pi/\sqrt3<4$ this proves (2).

## 2. The positive replacement for the completed quadratic

For $0<x\le1/6$ define the completed sum $C_k=\sum_{m\in\mathcal A} W(s)\Phi_x(m)$. We prove

$$C_k\ge100 x^{-11/2}e^{-Y}. \tag{3}$$

At $x\ge1/6$ we instead apply the replacement to $N_k$ directly if $x(\lfloor k/2\rfloor+1)^2\ge216$. Choose

$$L=\begin{cases}
\max(\lfloor k/2\rfloor,\lceil6/x\rceil)&\text{for the completion},\\
\lfloor k/2\rfloor&\text{for the direct bound}.
\end{cases}$$

Let $F,\alpha,\bar s$ be as in (5) of the main answer. Set $b=K-2\alpha=k+1/2-2L$ and $f_i=\widehat F(m_i)$. The new weight is

$$W(\bar s)=\tfrac12(b^2-1/4)+\tfrac b2\sum_i f_i+\tfrac18\sum_{i,j} f_i f_j. \tag{4}$$

The first term is nonnegative since $b$ is a half integer. In the lattice sum it multiplies $R_4\ge0$. The diagonal products are nonnegative after summation, being two convolutions with $F$ in one coordinate followed by evaluation at zero. Each of the twelve ordered off-diagonal products contributes at least $R_2/16$ before its coefficient, since $F\ge1/4$. Each single factor contributes between zero and $(L+1)^2R_3$, using $F\le(L+1)^2$. Consequently

$$\sum_m W(\bar s)\Phi_x(m)\ge\tfrac3{32}R_2-2(-b)_+(L+1)^2R_3. \tag{5}$$

In the direct case $b\ge1/2$. In the completion case, $b<0$ requires $L=\lceil6/x\rceil$. Then $L+1\le7/x$, $2(-b)\le4(L+1)$, and the loss in (5) is at most

$$4(7/x)^3 x^{-1}(83/x)^6 e^{-4Y}<\tfrac1{16} x^{-3/2}e^{-Y}. \tag{6}$$

After division by $x^{-3/2}e^{-Y}$, bound $Y\ge9/x$ and use monotonicity up to $x=1/6$ of $x^{-17/2}e^{-27/x}$.

For either replacement only $\max|m_i|\ge L+1$ can cause an error. In the direct case this uses $s\le2L\le k$ when all coordinates are bounded by $L$. On the exceptional set $s\ge L+1$, $0\le\bar s\le s$, $K\le2L+5/2\le(5/2)s$. Both $W(s)$ and $W(\bar s)$ lie in $[-1/8,(25/8)s^2-1/8]$, since each squared distance to $K$ is at most $(5s/2)^2$. This interval also contains zero, the cutoff value. Thus even when $W(\bar s)$ is negative the absolute difference is at most $4s^2\le8q$. The zero-sum constraint gives $q\ge2(L+1)^2/3$ by Cauchy–Schwarz on the other three coordinates. Put $T=2x(L+1)^2/3$, which is at least $24/x$ for the completion and at least 144 for the direct bound. In both cases $T\ge144$. By (1) and the count at fixed $q$ the error is at most

$$512x^{-3}\sum_{q:\,xq\ge T}(xq)^9e^{-xq}
\le512x^{-3}(1+2/x)T^9e^{-T}<\tfrac1{16}x^{-3/2}e^{-Y}. \tag{7}$$

Indeed $(\log(u^9 e^{-u}))'\le-1/2$ for $u\ge144$ and $(1-e^{-x/2})^{-1}\le1+2/x$. In the completion case substitute $T=24/x$, $Y\le10/x$ and $1+2/x\le3/x$. The ratio to $x^{-3/2}e^{-Y}$ is bounded by $512\cdot3\cdot24^9 x^{-23/2}e^{-14/x}$, increasing up to $1/6$. In the direct case use $x^{-1}\le6$, $T\ge144$, $Y\le60$. The endpoint comparisons in (6)–(7) are included in [constants.py](constants.py).

Combining (2), (5)–(7) proves (3). In the direct case $N_k\ge(30/32-1/16)x^{-3/2}e^{-Y}>0$. In particular the direct case covers every $k\ge70$ at $x\ge1/6$.

## 3. Controlling the cutoff when $x\le1/6$ and $(k+3)\sqrt x\ge6$

Set $S_s=\sum_{m:\,s(m)=s}\Phi_x(m)$. The completed weights vanish at $k+1,k+2$, so

$$N_k=C_k-\sum_{s\ge k+3} W(s)S_s. \tag{8}$$

For a fixed shell $s>0$, partition the positions into the strictly positive group and its nonpositive complement with sums $s,-s$. Expand the sign restrictions by inclusion–exclusion. A wrong entry is fixed at $u_i\le0$ in the first group or $u_i>0$ in the second. The remaining free integers in each group are constrained only by the group sum. Each group needs a free entry because of its prescribed total. The decomposition is the one in the main trureturing note, section on inclusion–exclusion at the finite cutoff.

### 3.1 The two-free contribution

Exactly two free positions give sign $+1$, with 12 ordered choices. Each fixed pair $u\in\mathbb Z^2$ determines its wrong-group assignments. With $u_+,u_-$ the sums of the positive entries and the absolute values of the negative entries, the contribution is

$$D_s=12\sum_{u\in\mathbb Z^2}\Phi_x(s+u_-,-s-u_+,u_1,u_2).$$

We use the companion note's sign calculation with its margin retained. Put $p=s\sqrt x$, $t=p^2$, $a=\sqrt x|u_1|$, $b=\sqrt x|u_2|$. Up to permutation and overall sign the scaled arguments are $(p,-p-a-b,a,b)$ and $(p+b,-p-a,a,-b)$. Their exponential factors in (3) are $e^{-t}$ times $e^{-p(a+b)-a^2-b^2-ab\mathbf1_{u_1u_2>0}}$.

Normalize these latter weights on $u$. Conditional on $u_2$, the law of $|u_1|$ is dominated by the absolute value of the signed discrete Laplace law with mass proportional to $e^{-p\sqrt x |u_1|}$. The ratio to that absolute law is proportional to $e^{-a^2}(1+e^{-ab})/2$, decreasing in $a$, including at zero. Its tail at $a>v$ is therefore at most $2e^{-pv}$. The same holds with the variables exchanged. Integrating tails and conditioning gives $\mathbb E a^r b^l\le c_r' c_l' p^{-r-l}$ for $c_0'=1$ and $c_j'=2j!$ for $j>0$.

In the two cases expand $\mathbb E_X\Delta(X+i z)^2$ in $p,a,b$ with $z$ the scaled argument. Both have term $-8p^{10}$. For each other monomial $p^j a^r b^l$ take the maximum of the two coefficients and zero, multiply by $c_r' c_l'$ and group by $10-j+r+l=2i$. The coefficients in increasing $i=1,\ldots,11$ are

$$164,3040,31056,192384,748320,2708736,18130176,109808640,437640192,1217064960,1669939200.$$

Writing these as $e_i$, $8-\sum e_i 6^{-2i}=90657717935/297538935552>24/100$. The expansion and fraction are recomputed by [constants.py](constants.py) from the polynomial in Section 5. Thus for $p\ge6$, since the normalizing weight sum includes the unit term at the origin,

$$D_s\le-\tfrac1{100} t^5e^{-t}. \tag{9}$$

### 3.2 The other free groups

We prove the following sharper error estimate for $t=xs^2\ge36$ and $x\le1/6$.

$$|S_s-D_s|\le x^{-1}(2Y+t+15)^6e^{-Y-t/2}. \tag{10}$$

The two free groups have sizes $p_1,p_2$ with $p_1+p_2=3$ or 4. There are at most 48 choices with one wrong entry (choose its position, its original group and a nonconstant two-group assignment of the other three) and 14 with none. Write the free lattice as a translate in its direction space $V$ of $A_{p_1-1}\oplus A_{p_2-1}$, the zero-sum integer lattices in the groups. Its dimension is $d=p_1+p_2-2$, covolume $\sqrt{p_1p_2}\ge1$. The orthogonal component $m_0$ consists of the fixed entry if present and the free group means. Each remaining group total has magnitude at least $s$. Thus

$$a=x\|m_0\|^2/2\ge t/2+x\|u\|^2/2$$

since $1/p_1+1/p_2\ge1$.

Apply Poisson summation along $V$. For a dual point $\eta$ set $z=2\pi\eta/\sqrt x$, $b=\|z\|^2/2$. Up to a unit phase and reciprocal covolume the partial transform is

$$\frac{(2\pi/x)^{d/2}}{288} e^{-a-b}\,
\mathbb E\Delta(z+G+i\sqrt x\,m_0)^2, \tag{11}$$

where $G$ is a standard real Gaussian on $V^\perp\subset\mathbb R^4$. Indeed Fourier inversion in $V$ fixes the projection of the original Gaussian eigenvalue vector to $z$, leaving the Gaussian on the complement. Completing the square there gives (11). All functions involved are Schwartz. The norm squared of the complex argument is exactly $2a+2b+\|G\|^2$. Thus each modulus is bounded by $(2\pi/x)^{d/2} c_0(2a+2b+15)^6e^{-a-b}$. This orthogonality avoids separate large polynomial bounds in the two transform variables.

The summand is zero if two dual coordinates within a free group coincide, by the Vandermonde in (11). For one group of size two the cost is $b=Y n^2$, $n\ne0$. For two such groups it is $Y(n^2+m^2)$. For size three it is $(4Y/3)(n^2-nm+m^2)$, by centering $(0,n,m)$. Thus $b\ge Y\|\nu\|_\infty^2$ in the integer dual coordinates $\nu\ne0$. The sum of $e^{-(b-Y)/2}$ over surviving points is below 3 at $d=1$ and below 9 at $d=2$, by grouping $\|\nu\|_\infty=j$ and using $Y\ge54$.

The logarithmic derivative estimate of Section 1 now applies from $Y+t/2$ upwards. Factoring out $(2Y+t+15)^6e^{-Y-t/2}$ leaves at most $e^{-(b-Y)/2}e^{-x\|u\|^2/4}$. For one wrong entry the remaining integer sum is at most $1+2\sqrt{\pi/x}\le4/\sqrt x$. The total constant multiplying $x^{-1}$ is at most

$$c_0(48\cdot3\cdot4\cdot3+14\cdot7\cdot9)<1,$$

using $\sqrt{2\pi}<3$, $2\pi<7$. This proves (10).

### 3.3 Comparing at the crossover

For $36\le t\le Y$, the ratio of (10) to the magnitude guaranteed in (9) is at most

$$\frac{100}{x}\frac{(3Y+15)^6}{Y^5}e^{-Y/2}
\le\frac{100\cdot33^6}{9^5} x^{-2}e^{-9/(2x)}<1,$$

since $e^{t/2} t^{-5}$ increases for $t\ge36$. These shells have $S_s<0$ and help in (8).

For $t>Y$ use only $D_s<0$, $0<W(s)\le s^2$ on the tail. In units of $100x^{-11/2}e^{-Y}$, the loss per shell is at most

$$\frac{x^{7/2}}{100}\, t(2Y+t+15)^6e^{-t/2}.$$

The logarithmic derivative with respect to $t$ is at most $-1/3$ from $Y\ge54$ onwards. Consecutive $t$ differ by $x(2s+1)>2\pi>6$ here. Summing geometrically costs less than twice the bound at $Y$, which gives total relative loss at most

$$\frac{2\cdot33^6}{10} x^{-7/2}e^{-9/(2x)}<1/2.$$

Both comparisons increase up to $x=1/6$ and [constants.py](constants.py) verifies those endpoints with $e>8/3$. Equations (3) and (8) prove strict positivity throughout this row.

## 4. The origin and the inner range

Suppose $x\le1/48$ and $(k+3)^2x\le36$. We give a quantitative version of the bounded contour shift in the main note. The central Gaussian direction acts trivially. On traceless Hermitian matrices let $G$ be standard Gaussian for the inner product $\operatorname{Tr}(A B)$, so there are 15 standard real coordinates. Define

$$\Lambda=\operatorname{diag}(K,1/2,-1/2,-K),\qquad
J(B)=\prod_{i<j}\operatorname{sinc}\big((\lambda_i(B)-\lambda_j(B))/2\big),\qquad h(B)=1/J(B),$$

where $\operatorname{sinc} z=\sin(z)/z$ by continuous extension. The Weyl character formula and the Harish-Chandra–Itzykson–Zuber orbital integral give

$$\chi_k(e^{iB})/d_k=h(B)\int_{U(4)}e^{i\operatorname{Tr}(B U\Lambda U^*)}\,dU. \tag{12}$$

In detail the Weyl determinant ratio has exponent lists $\Lambda$ and $\rho=(3/2,1/2,-1/2,-3/2)$. The orbital integral with diagonal list $L$ is $\prod_{j=1}^3j!\,\det[e^{i\lambda_i(B)L_j}]/[i^6\Delta(\lambda(B))\Delta(L)]$ using probability Haar measure. For $L=\rho$ this is $J(B)$ by factoring the ordinary Vandermonde in $e^{i\lambda_i(B)}$. The dimension is $\Delta(\Lambda)/\Delta(\rho)$. This specifies the standard orbital formula as used in the [main note, bounded Gaussian contour shift](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/baumannkiskoltaivattay2026guecrosstalk.html#the-bounded-gaussian-contour-shift). Coincidences follow by continuity.

**Uniform strip bound.** Whenever the Hermitian part $A$ of a traceless complex matrix $B$ has Frobenius norm $\le2$, the real parts of the eigenvalues are diagonal entries of $A$ in a unitary Schur basis. Thus their sum of squares is at most $\|A\|^2$. For the real parts $r_{ij}$ of the half-gaps this gives $\sum_{i<j}r_{ij}^2\le4$ and $r_{ij}^2\le2$. The identity $|\sin(r+iv)|^2=\sin^2 r+\sinh^2 v$ yields

$$|\operatorname{sinc}(r+iv)|\ge\operatorname{sinc}(r)\ge1-r^2/6,\qquad -\log(1-r^2/6)\le r^2/4.$$

Consequently $|h(B)|\le e<3$. The symmetric entire product $J$ is holomorphic in the entries, for instance by locally uniform approximation by symmetric polynomials in the eigenvalues. It has no zeros in a neighborhood of this strip since half-gap real parts stay strictly below $\pi$ in modulus. Also $\sinh u/u\le e^{u^2/6}$ by coefficient comparison. At $B=i x\Lambda$,

$$1\ge h(i x\Lambda)\ge e^{-x^2\|\Lambda\|^2/6}\ge1-(72x+x^2/2)/6>7/10. \tag{13}$$

Use (12) on $\|\sqrt x G\|\le2$. By invariance we may drop the orbital average there and use $\Lambda$ itself. Outside the ball the normalized character is bounded by one. Write $G=V+z\Lambda/\|\Lambda\|$ orthogonally, and $a=\sqrt x\|\Lambda\|$, so $a<9$ and $a^2/2=x(K^2+1/4)<37$. For each $V$ in the projected ball shift the Gaussian chord in $z$ up by $ia$. On the top edge the integral, with Gaussian normalization, becomes

$$e^{-a^2/2}\,\mathbb E[\mathbf1_{\|\sqrt xG\|\le2} h(\sqrt xG+i x\Lambda)].$$

For a Hermitian unit direction $U$, Cauchy's estimate on $|z|=2$ for $h(i x\Lambda+zU)$ bounds the even part's variation from its center at a real argument $r\le1$, $r\ge0$, by $3r^2/(4-r^2)\le r^2$. By symmetry, (13), $\mathbb E\|\sqrt xG\|^2=15x$ and the chi-square moment generating function at $1/4$, the real part of the expectation is at least

$$7/10-15x-4\cdot 2^8 e^{-1/(4x)}>1/3. \tag{14}$$

The unshifted radial tail costs at most $2^8 e^{-1/x}$. On each vertical edge $z=\pm\sqrt{4/x-\|V\|^2}+i\eta$, the exponential modulus including the transverse Gaussian is $e^{-2/x}e^{\eta^2/2-a\eta}\le e^{-2/x}$ for $0\le\eta\le a$. The normalized volume factor for the 14-dimensional ball of radius $2/\sqrt x$ is $(2/x)^7/7!$ after including its Gaussian normalization. With both edge lengths and $|h|<3$, the two errors together, relative to $e^{-a^2/2}$, are at most

$$2^8 e^{37-1/x}+\frac{54}{7!}(2/x)^7e^{37-2/x}<1/6.$$

Both bounds are worst at $x=1/48$ and are checked in [constants.py](constants.py). This proves the first row with a margin.

## 5. Exact finite verification

### Fourier polynomials

For a sum-zero four-vector $m$, the orthonormal coordinates in its three-dimensional hyperplane are $a=m_1+m_2$, $b=m_1+m_3$, $c=m_1+m_4$. The inverse sends $(a,b,c)$ to $(a+b+c,a-b-c,-a+b-c,-a-b+c)/2$. In these coordinates the squared Vandermonde is

$$D(a,b,c)=(a^2-b^2)^2(a^2-c^2)^2(b^2-c^2)^2.$$

The common scalar coordinate drops out. In (3) of the main answer the unnormalized polynomial is obtained by replacing each monomial $a^{2i}b^{2j}c^{2l}$ of $D$ by

$$\operatorname{He}_{2i}(\sqrt x a)\operatorname{He}_{2j}(\sqrt x b)\operatorname{He}_{2l}(\sqrt x c).$$

Indeed $\mathbb E(X+i v)^{2i}=(-1)^i\operatorname{He}_{2i}(v)$ and $i+j+l=6$. The integer polynomial has degree at most six in $x$. The same substitution with real coordinates gives the corner expansions in Section 3.1.

[Fourier code](four.py) expands the determinant in $a^2,b^2,c^2$ twice. For each $s\ge1$ the sorted positive and absolute negative partitions of $s$ have total length at most four. The code keeps one order of the two partitions, doubling for sign reversal if they differ, and multiplies by the number of distinct coordinate permutations. As a check, the shell size is $10s^2+2$, obtained by summing $4!/(p!r!(4-p-r)!)\binom{s-1}{p-1}\binom{s-1}{r-1}$ over positive $p,r$ with $p+r\le4$. It accumulates integer polynomials $P_{s,q}$ including orbit sizes, so that

$$288 N_k(x)=\sum_{s=0}^k\binom{k-s+2}{2}\sum_q P_{s,q}(x)e^{-qx}. \tag{15}$$

The code implements the binomial weights by three successive cumulative sums across $s$, after forming lower polynomials. Their nonnegative weights preserve all lower bounds.

### Continuous cells and numerical rigor

[Interval code](intervals.py) uses $x=(A+z)h$, $z\in[0,1]$, $A=8,\ldots,15$, $h=2^j/48$, $j=-3,\ldots,7$. These bands join at their endpoints and cover $[1/48,128/3]$. At left endpoint $a=Ah<1/6$ we may omit ranks with $(k+3)^2a\ge36$ by Section 3. The point $1/6$ is a band boundary. At $a\ge1/6$ we may omit ranks satisfying $a(\lfloor k/2\rfloor+1)^2\ge216$ by Section 2. Ranks $\ge70$ already meet one of these analytic tests throughout the bands. The program verifies every internal gap and final endpoint separately for each remaining rank.

Set $S=2^{300}$, $D=72$. Compute a lower dyadic bound on $e^{-a/64}$ from the degree-99 Taylor sum, rounded down with denominator $S$. Since $0\le a/64\le1$ and $100!>S$, the error is below $2/S$. Six squarings rounded down give a lower bound on $e^{-a}$ with error below $192/S$ since each error changes by at most $e\mapsto2e+1/S$. Multiplying by this base repeatedly with downward rounding gives $b_q\le e^{-qa}$ with error at most $193q/S<2^{21}/S$, using $q\le k^2\le69^2$. The frequency bound follows by summing squares on each sign group of mass at most $k$.

Replace the exponential by $b_q\sum_{i=0}^D(-qh z)^i/i!$. The uniform error is bounded by

$$2^{21}/S+e^{-qa}(qh)^{D+1}/(D+1)!\le2^{21}/S+A^{-(D+1)}.$$

The base error here is applied to the exact exponential in $z$, and the Taylor remainder is multiplied by $b_q$. The last inequality uses one positive term in the series for $e^{qa}$. Multiply this error, rounded upwards, by $\sum_l|[x^l]P_{s,q}|[(A+1)h]^l$ and subtract from the constant coefficient for that row. This also covers rows whose exponential base rounded to zero. With $h=u/v$ in lowest terms, all coefficients for $288 N_k$ are kept as integers with common denominator $v^{6+D} S D!$.

For each resulting lower polynomial $\sum_{j=0}^{78}a_j z^j$ check all 79 numbers

$$\beta_i=\sum_{j\le i}a_j\binom{i}{j}/\binom{78}{j}>0.$$

The Bernstein basis is nonnegative and sums to one. The program multiplies by $78!$ before comparison. It divides out $288d_k$ when recording normalized bounds. The run covers **1,964 rank-interval pairs**, with normalized lower bounds at least $2^{-88}$ on the checked cells. The smallest certified coefficient occurs at $k=69$ on $[1/6,3/16]$. This is a bound on these cells only. The analytic regions include limits where a rank-independent positive lower bound would fail.

The proof uses the exact inequalities and reproducible integer computation. [check_output.txt](../check_output.txt) records the local run. Together the five rows cover the full domain, proving the theorem.
