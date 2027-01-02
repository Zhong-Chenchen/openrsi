# A second integer certificate for the compact four-mode ranges

The [independent program](independent.py) recomputes the compact part of the [four-mode proof](four-modes.md). Its only shared mathematical inputs are the character sum, the Gaussian formula, and the stated analytic ranges of that proof. It imports no production modules. The following details specify the error allowances in the code.

## Direct four-coordinate Gaussian evaluation

Start with $D(z)=\prod_{i<j}(z_i-z_j)^2$. Since $D$ is homogeneous of degree 12, the ordinary Gaussian expectation in (3) of the [main answer](solution.md) is

$$\mathbb E D(X+i\sqrt{x}\,m)
=\sum_{j=0}^6\frac{(-1)^j}{2^j j!}(\Delta_{\rm Lap}^j D)(m)\,x^{6-j}.$$

This follows by Gaussian integration of each monomial, or by applying the heat operator to $D$ at $i\sqrt{x}\,m$. Here $\Delta_{\rm Lap}$ denotes the four-dimensional Laplacian. The recursion divides exactly at each step and checks divisibility. The code enumerates nondecreasing quadruples $(a,b,c,d)$ of sum zero, with $-69\le a\le0$, $a\le b\le\lfloor-a/3\rfloor$, $b\le c\le\lfloor(-a-b)/2\rfloor$ and $d=-a-b-c$. These bounds are necessary by ordering and sufficient for the enumeration. Retain positive mass $s\le69$ including the zero vector at $s=0$, multiply by $4!$ divided by multiplicity factorials, and group by $(s,q)$. The two sign groups give $q\le s^2$. This gives 626 terms before substitution and 17,902 grouped rows. For every $0\le k\le69$ the code verifies $288N_k(0)=288d_k$ using the original binomial weights.

## Centers, truncation, and a uniform absolute error

Use $x=c+hz$, $-1\le z\le1$, with $c=Ah$, $A=13,15,\ldots,23$, $h=2^j/576$, $j=0,\ldots,10$. Each band has six adjacent cells. Their union is $[1/48,128/3]$ and $1/6$ is a cell boundary. Each left endpoint $a=c-h$ satisfies $h/a\le1/12$. The script checks adjacency and uses only the analytic exclusions in the four-mode theorem. For ranks $k\ge70$ the thresholds hold on the appropriate sides of $1/6$ by monotonicity.

Working in units $1/S=2^{-600}$, set $L=2^{288}$. The program rounds $1/(1+c/L)$ down, then squares and rounds down 288 times, obtaining $b$. For the exact unrounded value, $0\le c-L\log(1+c/L)\le c^2/(2L)$ by the elementary logarithm bounds. Both exponents are nonpositive, so the exponential has Lipschitz constant one there. Rounding the base and these squarings costs less than $2^{289}/S$ since all factors are in $[0,1]$. Thus
$$|b-e^{-c}|\le43^2/L+2^{289}/S.$$
The loose first term uses $0<c<43$. Forming the table of powers by repeated rounded products gives, for $q\le69^2$,
$$|b_q-e^{-qc}|\le E:=69^2(43^2/L+2^{289}/S+1/S).$$

If $qa>180$, use zero for the entire exponential. The error is less than $(3/8)^{180}<2^{-225}$. Otherwise $qh\le15$. Replace $e^{-qx}$ by $b_q\sum_{j=0}^{66}(-qhz)^j/j!$. The error from the multiplier is bounded by $3^{15}E$ using the sum of absolute Taylor coefficients. The Taylor remainder with the exact multiplier is bounded by
$$e^{-qa}\frac{(qh)^{67}}{67!}\le(h/a)^{67}\le12^{-67},$$
where $e^{qa}\ge(qa)^{67}/67!$ and $q=0$ is exact. The code checks by rational comparison that $3^{15}E+12^{-67}<2^{-225}$. This bound covers both signs of $z$.

For every row polynomial $P(x)=\sum P_i x^i$, subtract $2^{-225}\sum |P_i|(c+h)^i$ from the constant coefficient after multiplying by the approximate exponential. These allowances add with nonnegative binomial weights. The resulting polynomial is a pointwise lower bound for $288N_k$. For $h=u/v$ in lowest terms, all arithmetic after the exponential table is exact with common denominator $S\,66!\,v^{72}$. In particular the recurrence for order $j$ divides exactly since $v^{66-j}66!/j!$ is integral.

## Positivity on closed cells

For each degree-at-most-72 lower polynomial $p$, both
$$(1+y)^{72}p\!\left(\pm\frac{y}{1+y}\right)$$
have strictly positive coefficients. The code checks that the even-input contribution exceeds the absolute value of the odd-input contribution at every power of $y$. This covers $0\le y<\infty$ and includes each limiting endpoint $z=\pm1$ via the strictly positive leading coefficient. The run covers 1,481 rank-cell pairs, or 2,962 half-cells. Its output is in the [complete transcript](../check_output.txt). The analytic inequalities outside the compact ranges and the large-mode theorem still require mathematical review.
