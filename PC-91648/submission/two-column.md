# Exact probabilities on a two-column rectangle

Consider the vertex rectangle $\{0,1\}\times\{0,\ldots,n\}$, with independent mean-one exponential weights. Every path crosses from the left column to the right column exactly once. Let $p_{n,s}$ be the probability that the maximizing path is $N^sEN^{n-s}$, for $0\le s\le n$. Set
$$q_j=\binom{2j}{j}4^{-j},\qquad j\ge0.\tag{1}$$
Then
$$p_{n,s}=q_s q_{n-s}.\tag{2}$$
This is the discrete arcsine law. We derive it here directly for the exponential model, without relying on an asymptotic or on a computational check. It is a classical law, not a claim of priority for the formula.

## Random-walk reduction

Let $A_i$ and $B_i$ be the rewards at $(0,i)$ and $(1,i)$. Relative to the path that crosses at height zero, the weight of the path crossing at $s$ changes by
$$R_s=\sum_{i=1}^s X_i,\qquad X_i=A_i-B_{i-1},\quad R_0=0.\tag{3}$$
The $X_i$ are independent, identically distributed symmetric Laplace variables with density $\tfrac12e^{-|x|}$, and their partial sums have no ties almost surely. Thus $p_{n,s}$ is the probability that $R_s$ is the unique maximum of $R_0,\ldots,R_n$.

Let $h_j(0)=\Pr(R_1\ge0,\ldots,R_j\ge0)$, with $h_0(0)=1$. Reversing the first $s$ increments, the event $R_s\ge R_i$ for every $i<s$ has probability $h_s(0)$. Negating the last $n-s$ increments gives the independent event of probability $h_{n-s}(0)$ for all $i>s$. Hence
$$p_{n,s}=h_s(0)h_{n-s}(0).\tag{4}$$

## Survival probability

For $x\ge0$ let $h_j(x)$ be the probability that a walk starting at $x$ stays nonnegative for $j$ steps. The Laplace transition kernel yields, for $j\ge1$,
$$h_j(x)=\frac12\int_0^\infty e^{-|x-y|}h_{j-1}(y)\,dy,\qquad h_0(x)=1.\tag{5}$$
For real $0<z<1$, the bounded generating function $H_z(x)=\sum_{j\ge0}h_j(x)z^j$ satisfies
$$H_z(x)=1+\frac z2\int_0^\infty e^{-|x-y|}H_z(y)\,dy.\tag{6}$$
Differentiating under the integral, or using the Green kernel of $1-\partial_x^2$, gives
$$H_z''=(1-z)H_z-1,\quad x>0;\qquad H_z'(0)=H_z(0)-1.\tag{7}$$
The bounded solution has the form $H_z(x)=(1-z)^{-1}+C e^{-\sqrt{1-z}\,x}$. The boundary condition gives
$$H_z(0)=\frac1{\sqrt{1-z}}=\sum_{j\ge0}\binom{2j}{j}\frac{z^j}{4^j}.\tag{8}$$
The power series converges for $|z|<1$, and uniqueness of coefficients proves $h_j(0)=q_j$. Equation (2) follows from (4). The normalization $\sum_{s=0}^nq_sq_{n-s}=1$ also follows by multiplying the two generating series.

## Strict corner comparison

If $s,t>0$, then
$$\frac{q_{s+t}}{q_s}=\prod_{i=1}^t\left(1-\frac1{2(s+i)}\right)
>\prod_{i=1}^t\left(1-\frac1{2i}\right)=q_t.\tag{9}$$
Therefore $p_{n,s}<q_n=p_{n,0}=p_{n,n}$ whenever $0<s<n$. The two corner paths are equally likely by reversal symmetry; for $n=1$ there is no interior crossing.

As an independent finite check, [independent_check.py](../independent_check.py) uses a forward order-ideal calculation based on exponential clocks. It reproduces (2) as exact rational numbers at every crossing height through $n=14$; see [results/independent-two-column.txt](../results/independent-two-column.txt). This check does not prove the formula for larger $n$; the preceding derivation does.
