# A necessary leakage scale for an edge occupation limit

Consider the vertex-reinforced nearest-neighbour walk and weight assumptions of [PC-91704](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/). Write
\[
L_n(i)=1+\sum_{k=0}^n {\bf1}_{\{X_k=i\}},\quad
\ell(n)=\exp(\log n/\log\log n),\quad
W(m)=\sum_{j=1}^{m-1}\frac1{w(j)}.
\]
For a fixed edge $\{i,i+1\}$ define
\[
D_i(n)=\max_{\lceil\sqrt n\rceil\le t\le n}
 \frac{L_t(i-1)+L_t(i+2)}{t}.
\]

**Proposition.** Almost surely, simultaneously for every fixed $i$, on the event that the two sites $i,i+1$ receive $n-o(n)$ visits,
\[
D_i(n)\ge(1-o(1))\frac{\log\log\log n}{\log\log n}. \tag{1}
\]
Consequently, $\limsup_{n\to\infty}\frac{\log\log n}{\log\log\log n}\frac{L_n(i-1)+L_n(i+2)}{n}\ge1$. In particular, an edge limit requires the two weak neighbours together to reach this occupation scale somewhere in every interval $[\sqrt n,n]$. This preliminary estimate is used as background for the subsequent [balance](balance.md) and [exclusion](exclusion.md) arguments.

This is an edge-specific necessary condition under the original assumptions, with no hypothesis on the rate of convergence of $w(k)\ell(k)/k$ and no appeal to the proposed full solution in [#18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689). That submission lists uniform edge occupation as a possible limiting law. The unconditional leakage estimate in [#18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611) concerns the best triple and has scale $n/(\log n)^{\log2+o(1)}$. The restriction above concerns the two sites adjacent to a putative occupied edge and is much larger, albeit only at some time in each stated window.

## Proof

Translate $i$ to $0$ and abbreviate
\[
a=L(-1),\quad x=L(0),\quad y=L(1),\quad b=L(2),\quad H(n)=\log\log n.
\]
On the edge event $x_n/n,y_n/n\to1/2$ and $a_n,b_n=o(n)$. The equality of the two central shares follows by alternation of crossings of the edge and the negligible number of visits elsewhere.

For any directed edge $j\to k$, let $Y_{j,k}(n)$ be the sum of $1/w(L_t(k))$ over its traversals before time $n$. The difference of the two outgoing clocks at any fixed vertex is an almost surely convergent martingale. Its squared increments sum to at most $2\sum_{r\ge1}w(r)^{-2}<\infty$, since destination arrival indices do not repeat. Comparing the incoming clocks with $W$ gives, uniformly in $n$,
\[
\begin{aligned}
W(x_n)-W(b_n)&=Y_{-1,0}(n)-Y_{3,2}(n)+O(1),\\
W(y_n)-W(a_n)&=Y_{2,1}(n)-Y_{-2,-1}(n)+O(1).
\end{aligned} \tag{2}
\]
All $O(1)$ terms in this proof may depend on the sample path. These are the standard two-sided clock identities used in #18611 and #18689.

We use the elementary asymptotics
\[
W(n)\sim\ell(n)H(n),\qquad
W(n/\log^\varepsilon n)/W(n)\to e^{-\varepsilon},\qquad
W(\sqrt n)=o(\ell(n)). \tag{3}
\]
They follow from comparison with the integral of $\ell(t)/t$, or by differentiating $\ell(t)\log\log t$.

First we establish the scale of each weak neighbour. For every $\epsilon>0$, at all large $t$ we have $a_t+b_t\le\epsilon t$ and $x_t,y_t\ge(1/2-\epsilon)t$. Partial summation bounds the two positive clocks on the right of (2) by $O(\epsilon W(n))$ plus a finite random constant. Thus each is $o(W(n))$. Since $W(x_n),W(y_n)\sim W(n)$, (2) and monotonicity imply
\[
W(a_n)\sim W(b_n)\sim W(n). \tag{4}
\]
Equation (3) implies that, for every fixed $\varepsilon>0$, eventually $a_n,b_n\ge n/(\log n)^\varepsilon$. Consequently
\[
\frac{\ell(a_n)}{\ell(n)},\ \frac{\ell(b_n)}{\ell(n)}\longrightarrow1. \tag{5}
\]
Uniformly between either weak local time and either central local time, $1/w(k)=(1+o(1))\ell(n)/k$. Hence
\[
\begin{aligned}
W(x_n)-W(b_n)&=(1+o(1))\ell(n)\log(x_n/b_n),\\
W(y_n)-W(a_n)&=(1+o(1))\ell(n)\log(y_n/a_n).
\end{aligned} \tag{6}
\]
The logarithms are eventually positive.

Set $\delta=D_0(n)$. It tends to zero on the edge event. For $t\in[\sqrt n,n]$, the cumulative number $M(t)$ of departures from $-1$ or $2$ is at most $a_t+b_t+O(1)\le\delta t+O(1)$. At all sufficiently large times, $\min(x_t,y_t)\ge(1/2-\epsilon)t$. By summation by parts, the contribution to $Y_{-1,0}+Y_{2,1}$ from these times is at most
\[
(2+o_\epsilon(1))\delta W(n)+o(\ell(n)), \tag{7}
\]
where the coefficient can be made arbitrarily close to $2$ by taking $\epsilon$ small. Explicitly, use the decreasing function $f(t)=1/w(\lfloor(1/2-\epsilon)t\rfloor)$ and $M(t)\le\delta t+O(1)$ to bound the late sum by $\delta[nf(n)+\sum_{t\le n}f(t)]+o(\ell(n))$. Here $nf(n)=O(\ell(n))$ and $\sum_{t\le n} f(t)\sim W(n)/(1/2-\epsilon)$. Contributions before $\sqrt n$ are $O(W(\sqrt n))+O(1)=o(\ell(n))$ by (3), using the same central lower bound after a finite time. Taking $\epsilon\downarrow0$ yields
\[
Y_{-1,0}(n)+Y_{2,1}(n)
 \le (2+o(1))\delta\ell(n)H(n)+o(\ell(n)). \tag{8}
\]

Add the two inequalities obtained from (2) by dropping the nonnegative remote incoming clocks. At time $n$, $a_n+b_n\le\delta n$, so $a_nb_n\le\delta^2n^2/4$, while $x_ny_n=(1+o(1))n^2/4$. Using (6) and (8) gives
\[
2(1-o(1))\log(1/\delta)
 \le (2+o(1))\delta H(n)+o(1). \tag{9}
\]
Since $\delta\to0$, this implies $\log(1/\delta)\le(1+o(1))\delta H(n)$. Solving this elementary inequality, for instance with the inverse of $z\mapsto ze^z$, yields
\[
\delta\ge(1-o(1))\frac{\log H(n)}{H(n)},
\]
which is (1). A maximizing integer time in each window gives the limsup statement because $H(t)=H(n)+O(1)$ uniformly for $\sqrt n\le t\le n$. Finally take the intersection of the probability-one clock events over the countably many fixed edges. ∎

## Scope and verification

The argument allows an edge limit. It gives neither a pointwise lower bound at every time nor the limiting ratio of the two weak populations. The asymptotic constant 1 is a consequence of the displayed inequalities, not a claim that the bound is sharp. The proof relies on elementary clock martingales and summation by parts, not on a numerical test. No machine checker is provided for the open problem.
