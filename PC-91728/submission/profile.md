# The worst four-mode signal and its minimizing variance

Write $x=\sigma^2$ and $E_k(x)=\varepsilon_k(4;\sqrt{x})$ in the variance-one convention of [PC-91728](https://openrsi.foundation/openrsi-physics/commons/p/PC-091728/). Let

$$
n=k+3,\qquad A=\frac{\pi^5}{8},\qquad
B=\frac{2\pi^5\coth^2(\pi/2)}{(1-e^{-2\pi})^3},\qquad
u_*=\frac12\log(B/A).
$$

**Theorem.** As $k\to\infty$,

$$
\min_{x\ge0} E_k(x) \sim 2\sqrt{AB}\, n^{1/4} e^{-\pi n},
\qquad
n^2 x_{\min}=\pi n-\tfrac14\log n+u_*+o(1).
$$

The second conclusion holds for every minimizing variance, and even for sequences with ratio to the infimum tending to one. Uniformly on each bounded interval of real $u$, the crossover profile is

$$
\frac{E_k((\pi n-\frac14\log n+u)/n^2)}
     {n^{1/4}e^{-\pi n}}
\longrightarrow Ae^u+Be^{-u}.                                      \tag{P}
$$

[Qian #19225](https://github.com/OpenRSI-Foundation/physics-commons/issues/19225) and [Kuang #19340](https://github.com/OpenRSI-Foundation/physics-commons/issues/19340) together with the earlier [four-mode note](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/trureturing2026guefourmodes.html) cover positivity at every strength. We address the size and location of the smallest signal. We use the [character normalization](solution.md) and the analytic estimates of [our four-mode derivation](four-modes.md), abbreviated FM. The asymptotic argument uses only large ranks and is independent of the finite interval certificates.

## 1. The completed sum near the minimum

Put $t=xn^2$ and $Y=\pi^2/x$. Throughout §§1–2, $t=\pi n-\tfrac14\log n+u$ with $u$ in any fixed compact interval. Thus $xn\to\pi$ and $Y=\pi n+\tfrac14\log n-u+o(1)$ uniformly. Write $N_k=d_k E_k$ with $d_k=(2k+3)(k+1)^2(k+2)^2/12\sim n^5/6$. By FM (8),

$$N_k=C_k-\sum_{j\ge0}\binom{j+2}{2}S_{n+j}.$$

In the completed sum use the replacement of FM §2 with $L=\lceil 6/x\rceil$ (eventually larger than $\lfloor k/2\rfloor$). The absolute error in FM (7) is bounded by a polynomial in $1/x$ times $e^{-24/x}$, negligible relative to $x^{-11/2}e^{-Y}$. In FM (4) the constant, linear and diagonal quadratic terms are bounded in absolute value by a polynomial in $1/x$ times $R_4+R_3$. Indeed a single convolved coordinate leaves three pins, including when convolved twice, and $\|F\|_\infty\le (L+1)^2$. We have $R_3\le \operatorname{poly}(1/x)e^{-4Y}$ by FM (2). The same upper bound holds for $R_4$. For the latter, pin four lifts at a common phase. Their centered values are $2\pi(l_i-\bar l)/\sqrt x$ with $l_1=0$ and all four integers distinct by the Vandermonde factor. The Gaussian cost is $2Y\sum_i(l_i-\bar l)^2\ge10Y$, minimized by consecutive integers. The quadratic form is positive definite on $l_1=0$, so the sum with its polynomial Vandermonde factor is $O(\operatorname{poly}(1/x)e^{-10Y})$ by factoring out $e^{-10Y}$ and summing the remaining Gaussian at $Y=1$.

For any ordered off-diagonal term the remaining two pins have a difference $2\pi l/\sqrt x$, $l\ne0$. The unweighted contribution at this lift to $R_2$ is

$$
\frac{\sqrt{\pi/x}}{288} e^{-l^2Y}\,4l^2Y\,
\mathbb E\!\left[(X_1-X_2)^2\prod_{i=1}^2(l^2Y-(X_i-Z)^2)^2\right],
$$

where $Z\sim N(0,1/2)$ and $X_1,X_2$ are independent standard Gaussians, all independent. This is the conditioning calculation of FM §1 with pinned variables $Z\pm l\sqrt Y$. In the convolution insert $\prod_{i=1}^2 F(\sqrt x(X_i-Z)-l\pi)$ inside the expectation, as follows by integrating the two free phase coordinates against $F$ under probability Haar measure. Lifts $|l|\ge2$ contribute at most a polynomial in $1/x$ times $e^{-4Y}$ even after this insertion.

For $|l|=1$ both arguments approach $\pi$ modulo $2\pi$. The average of the two adjacent kernels in (5) of the character note satisfies

$$
F(\theta)=\frac{1-\cos((2L+1)\theta/2)\cos(\theta/2)}{2\sin^2(\theta/2)}.
$$

Consequently $F(\pi+\delta)=1/2+O(|\delta|)$ for $|\delta|\le\pi/2$ uniformly in $L$. The event $\max_i |X_i-Z|>\pi/(2\sqrt x)$ contributes exponentially little to the expectation after division by $Y^4$, by the Gaussian tail, Cauchy–Schwarz and the polynomial bound on $F$. On its complement the scaled integrand is dominated by a fixed Gaussian-integrable polynomial. The scaled expectation therefore tends to $2/4$ with the kernels, and to $2$ without them. This proves

$$
R_2\sim \frac{\pi^{21/2}}{18}x^{-11/2}e^{-Y},\qquad
C_k\sim \frac{12}{8}\cdot\frac14 R_2.
$$

There are twelve ordered off-diagonal terms, each with coefficient $1/8$. After division by $d_k$ and by $n^{1/4}e^{-\pi n}$ the first summand of $N_k$ tends to $Ae^u$.

## 2. The cutoff at the first omitted shell

Use the two-free part $D_s$ of FM §3.1. For fixed $j\ge0$ put $s=n+j$, $p=s\sqrt x$ and write $v=(v_1,v_2)\in\mathbb Z^2$ for the fixed coordinates. The leading monomial in the shifted Gaussian expectation is $-8p^{10}$. Every other monomial $p^h(\sqrt x|v_1|)^a(\sqrt x|v_2|)^b$ in the two sign cases has $h-a-b\le8$, as given by the expansion in FM §3.1. Dividing by $n^5$ therefore gives $-8\pi^5+o(1)$ for fixed $j,v$. The exponential factor divided by $e^{-t}$ tends to

$$e^{-2\pi j-\pi(|v_1|+|v_2|)}.$$

The limits pass through both sums uniformly on compact $u$-intervals. Indeed $xn\ge2$ eventually, so $x(s^2-n^2)\ge4j$ and $xs\ge2$. The extra quadratic in $v$ in FM §3.1 is nonnegative in the cost. After division by $n^5$ the polynomial is bounded by a constant times $(1+j+|v_1|+|v_2|)^{12}$ by the monomial inequality and $x\asymp1/n$. Multiplying by $\binom{j+2}{2} e^{-4j-2(|v_1|+|v_2|)}$ gives a summable majorant. FM (10) bounds the entire weighted remainder $S_s-D_s$ by a polynomial in $n$ times $e^{-Y-t/2}$ after summation, using $xs^2-t\ge4j$ again. This is $o(n^5 e^{-t})$.

Thus the second summand of $N_k$ is asymptotic to

$$
\frac{12\cdot8}{288}\,(\pi n)^5 e^{-t}
  \left(\sum_{r\in\mathbb Z}e^{-\pi |r|}\right)^2
  \sum_{j\ge0}\binom{j+2}{2}e^{-2\pi j}
=\frac{(\pi n)^5 e^{-t}\coth^2(\pi/2)}{3(1-e^{-2\pi})^3}.
$$

With both normalizations this tends to $Be^{-u}$, proving (P).

## 3. Locating the global minimum

Write $a_n=n^{1/4}e^{-\pi n}$ and $t_c=\pi n-\tfrac14\log n$. The value at $t_c+u_*$ is $(2\sqrt{AB}+o(1))a_n$. We show that the sublevel $E_k\le(2\sqrt{AB}+1)a_n$ lies in $|t-t_c|\le M$ for a fixed sufficiently large $M$ and all large $n$.

* At $t\le36$ the shifted ball of FM §4 gives $E_k\ge e^{-36}/6$ for large $n$, including $E_k(0)=1$. At $x\ge1/6$ the direct inequality of FM §2 on $[1/6,40]$ and the noncentral tail estimate of FM §1 on $[40,\infty)$ give $E_k\ge c n^{-5}$ with $c>0$ independent of $n,x$.
* For $36\le t\le t_c-M$, we have $t\le Y$ and $x\le\pi/n$. The ratio bound in FM §3.3 is $O(x^{-2}e^{-9/(2x)})=o(1)$ uniformly in this range. Hence $-S_n\ge t^5e^{-t}/200$ by FM (9)–(10). Other shells through $xs^2\le Y$ help, and the adverse tail costs at most half the completed lower bound. Since $t^5e^{-t}$ decreases for $t\ge36$, division by $d_k$ gives $E_k/a_n\ge c_1 e^M$ for large $n$.
* For $t\ge t_c+M$ and $x\le1/6$, FM §§2–3 give $N_k\ge50x^{-11/2}e^{-Y}$. This function of $x$ is increasing there since $Y>11/2$. Evaluation at $x=(t_c+M)/n^2$ gives $E_k/a_n\ge c_2 e^M$ for large $n$.

The constants $c_1,c_2>0$ can be chosen independently of fixed $M$ since $(t_c\pm M)/n\to\pi$ for each such $M$. Take $M$ large first. The finite character sum gives continuity, so a minimum is attained for all sufficiently large ranks. The compact uniform limit in (P) has the unique minimizer $u_*$ and minimum $2\sqrt{AB}$, proving both claims.

## Numerical check

Run `python3 -I -B submission/profile_check.py` from the study directory. The [full output](profile_output.txt) compares the original finite Fourier sum with (P) at five ranks and three offsets at two Decimal precisions. This is a check of normalization and scale. The limit follows from the estimates above.
