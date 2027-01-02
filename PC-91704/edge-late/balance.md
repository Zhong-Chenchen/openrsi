# Necessary balance on a hypothetical occupied edge

Consider the vertex-reinforced nearest-neighbour walk in PC-91704, with positive nondecreasing weights $w(k)\sim k/\ell(k)$, where
\[
\ell(t)=\exp\!\left(\frac{\log t}{\log\log t}\right),\qquad
W(m)=\sum_{k=1}^{m-1}\frac1{w(k)}.
\]
Local times include the initial unit, as in the problem statement. For a fixed edge, translate it to $\{0,1\}$ and suppose that these two sites receive $n-o(n)$ visits. Put
\[
a_n=L_{-1}(n),\quad b_n=L_2(n),\quad x_n=L_0(n),\quad y_n=L_1(n),
\quad H(n)=\log\log n.
\]
All conclusions below hold almost surely simultaneously for all fixed edges, on their respective edge-occupation events. In particular, they are conditional and do not assert that such an event occurs.

For $v$ large let
\[
h(v)=\frac v{\log v},\quad n(v)=\lfloor e^v\rfloor,\quad
\alpha(v)=\frac{2a_{n(v)}}{n(v)},\quad
\beta(v)=\frac{2b_{n(v)}}{n(v)}.
\]
For a fixed sufficiently large deterministic $v_0$, define
\[
G_a(v)=\int_{v_0}^v e^{h(u)-h(v)}\alpha(u)\,du,\qquad
G_b(v)=\int_{v_0}^v e^{h(u)-h(v)}\beta(u)\,du.
\]
Changing $v_0$ adds only $O(e^{-h(v)})$ to either function.

**Theorem.** On an occupied-edge event,
\[
\log\frac1{\beta(v)}\sim G_a(v),\qquad
\log\frac1{\alpha(v)}\sim G_b(v),\qquad
G_a(v)\sim G_b(v)\sim\log\log v.                         \tag{1}
\]
Consequently, with $H=H(n)$,
\[
a_n=nH^{-1+o(1)},\qquad b_n=nH^{-1+o(1)},               \tag{2}
\]
and, for $v\to\infty$,
\[
\int_v^{v+\log v}\alpha(u)\,du\sim\log\log v,
\qquad
\int_v^{v+\log v}\beta(u)\,du\sim\log\log v.           \tag{3}
\]
Equation (3) gives each integral separately. The interval has length $\log v=H(e^v)$.

## 1. Preliminary estimates

Edge alternation gives $x_n,y_n\sim n/2$, while $a_n,b_n=o(n)$. The outgoing inverse-weight clock at each fixed site has an almost surely convergent difference between its two directions. Indeed its actual squared increments sum to at most $2\sum_k w(k)^{-2}<\infty$. Writing $Y_{i,j}$ for the clock from $i$ to $j$, the incoming-clock identities give
\[
\begin{aligned}
W(x_n)-W(b_n)&=Y_{-1,0}(n)-Y_{3,2}(n)+O(1),\\
W(y_n)-W(a_n)&=Y_{2,1}(n)-Y_{-2,-1}(n)+O(1).  \tag{4}
\end{aligned}
\]
The initial units and a possible endpoint contribute bounded terms.

We recall a short proof that
\[
W(a_n)\sim W(b_n)\sim W(n).                              \tag{5}
\]
Since $a_t+b_t=o(t)$ and $x_t,y_t\ge t/3$ eventually, summation by parts gives $Y_{-1,0}+Y_{2,1}=o(W(n))$. For instance, if $a_t\le\epsilon t$ after a fixed time, then the $-1$ clock is at most a constant plus $O(\epsilon W(n))$. Drop the negative clocks in (4), use $W(x_n),W(y_n)\sim W(n)$, and finally let $\epsilon\downarrow0$. We use the standard estimates
\[
W(n)\sim\ell(n)\log\log n,\qquad
\frac{W(n/(\log n)^p)}{W(n)}\to e^{-p}                  \tag{6}
\]
for fixed $p>0$. It follows from (5) and (6) that for every fixed $p>0$ eventually
\[
a_n,b_n\ge n/(\log n)^p,\quad
\ell(a_n)/\ell(n),\ \ell(b_n)/\ell(n)\to1.             \tag{7}
\]
In particular $\log(n/a_n),\log(n/b_n)=o(H(n))$.

We also need the distance-two exterior populations. On the occupied-edge event,
\[
L_{-2}(n),L_3(n)=o\!\left(\frac n{(\log n)^p}\right)
\quad\text{for every fixed }p>0.                          \tag{8}
\]
This follows by the local common-clock estimate proved in §3, equations (14a)–(15), of [leakage.md](../submission/leakage.md), whose derivation is local and does not require the triple hypothesis. For completeness, we spell out its use. In any fixed finite box containing $-3$ through $4$, a linear population at 0 and the outgoing-clock compensator imply $L_j(n)=n^{1-o(1)}$ for every fixed $j$. On each dyadic window $[u,2u]$, put $a_j(t)=w(L_j(t))$. There is a common increasing clock $T$ for which, uniformly on subintervals,
\[
\Delta W(L_j)=\int(a_{j-1}+a_{j+1})\,dT
                         +O(u^{-1/2+o(1)}).             \tag{9}
\]
The proof synchronizes $\sum 1/[a_i(a_{i-1}+a_{i+1})]$ across adjacent edges using alternating traversals and square-summable martingale errors, then uses summation by parts. For $j=-2$ versus $j=0$, the numerator $a_{-3}(t)+a_{-1}(t)=o(w(u))$ uniformly on the window, whereas $a_{-1}(t)+a_1(t)\sim w(t/2)$ uniformly for $u\le t\le2u$. Thus $\Delta W(L_{-2})\le o(1)\Delta W(x)+O(u^{-1/2+o(1)})$. Summation over dyadic windows gives $W(L_{-2})=o(W(n))$. Compare $W(n/(\log n)^p)$ with $W(n)$ using (6). For $j=3$ compare with $j=1$ in exactly the same way.

## 2. The two weighted-clock convolutions

All errors below are on a fixed path in the probability-one event above. We first show that the remote return clocks in (4) are $o(\ell(n))$. Choose fixed $0<q<p$. From (7), on a dyadic interval $[u,2u]$ the central weak count $b$ is at least $u/(\log u)^q$, and hence
\[
\frac1{w(b_t)}=O\!\left(\frac{\ell(u)(\log u)^q}{u}\right).
\]
By (8) the number of jumps $3\to2$ in this window is $o(u/(\log u)^p)$, so its clock contribution is $o(\ell(u)/(\log u)^{p-q})$. Summing dyadic blocks and using
\[
\sum_{2^j\le n}\frac{\ell(2^j)}{j^r}
  =O\!\left(\frac{\ell(n)H(n)}{(\log n)^r}\right)       \tag{10}
\]
for fixed $r>0$ yields $Y_{3,2}(n)=o(\ell(n))$. The other remote clock is identical. Estimate (10) follows by comparison with $\int^{\log n} e^{t/\log t}t^{-r}\,dt$ and differentiation of its endpoint approximation.

Let $S_a(n)$ be the sum of $1/w(x_t)$ over departures from $-1$ through time $n$. Every such departure goes either to 0 or to $-2$. The weighted cost of the latter departures is $o(\ell(n))$, by (8), $x_t\sim t/2$ and the same dyadic summation. Thus
\[
Y_{-1,0}(n)=S_a(n)+o(\ell(n)).                          \tag{11}
\]
The difference between this departure sum and the sum over arrivals at $-1$ is bounded: each arrival is followed immediately by the corresponding departure, with $x$ unchanged between them, apart from at most one unfinished visit and finite initial terms. Uniform regular variation at $x_t\sim t/2$ gives
\[
S_a(n)=(1+o(1))\,2\int_{t_0}^{n}\frac{\ell(t)}t\,da_t+O(1), \tag{12}
\]
where $a_t=a_{\lfloor t\rfloor}$ and the integral is a Stieltjes sum. The relative error is justified by first discarding a fixed finite initial segment, then taking its starting time arbitrarily large. The floor changes in what follows are negligible.

Writing $n=\lfloor e^v\rfloor$ and integrating by parts in (12) gives
\[
\frac{2}{\ell(n)}\int_{t_0}^{n}\frac{\ell(t)}t\,da_t
 =\alpha(v)+\int_{v_0}^v e^{h(u)-h(v)}\alpha(u)(1-h'(u))\,du
       +o(1).                                             \tag{13}
\]
Here $h'(u)=(\log u-1)/(\log u)^2\to0$. The floor of $e^u$ only changes the integral by $o(1)$: the relative difference between $e^u$ and $\lfloor e^u\rfloor$ is $O(e^{-u})$, and $a_t=O(t)$. The finite initial contribution is $o(1)$ after division by $\ell(n)$.

By (7), $\ell(k)/\ell(n)\to1$ uniformly for $b_n\le k\le x_n$, and $w(k)\sim k/\ell(k)$ uniformly on this range. Hence
\[
\frac{W(x_n)-W(b_n)}{\ell(n)}
 =(1+o(1))\log(x_n/b_n)
 =(1+o(1))\log(1/\beta(v)).                             \tag{14}
\]
The last logarithm tends to infinity. Combining (4), (11)–(14), $\alpha(v)\to0$, and positivity of the integrands proves
\[
G_a(v)\to\infty,\qquad \log(1/\beta(v))\sim G_a(v).     \tag{15}
\]
Reflection gives the second relation in (1), and $G_b(v)\to\infty$. By (7), both $G_a,G_b=o(\log v)$.

## 3. Balancing the two convolutions

The functions $G_a,G_b$ are locally absolutely continuous and, for almost every $v$,
\[
G_a'=\alpha-h'G_a,\qquad G_b'=\beta-h'G_b.             \tag{16}
\]
Fix $\delta>0$. On all sufficiently late times with $G_a\ge(1+\delta)G_b$, (15) and its reflection imply
\[
\frac{\alpha}{\beta}\ge 2\frac{G_a}{G_b}.              \tag{17}
\]
Indeed the logarithm of the left side is $(1+o(1))G_a-(1+o(1))G_b$, which is bounded below by a positive multiple of $G_a$. Since $G_a\to\infty$ and $G_a/G_b\le G_a$ eventually, exponentiation implies (17).

On this region, (16) and (17) give
\[
(\log(G_a/G_b))'>0,\qquad
(\log G_b)'\le\tfrac12(\log G_a)'-\tfrac12h'            \tag{18}
\]
almost everywhere. If the ratio reaches $1+\delta$ sufficiently late, apply this derivative bound with $\delta/2$ on the larger open region where the ratio exceeds $1+\delta/2$. By absolute continuity it must keep increasing there and hence can never leave. Integrating (18) from such a time $v_1$ would give
\[
\log G_b(v)\le \tfrac12\log G_a(v)-\tfrac12h(v)+O_{v_1}(1),
\]
contrary to $G_b\to\infty$, $G_a=o(\log v)$ and $h(v)\to\infty$. It follows that eventually $G_a<(1+\delta)G_b$. Interchanging $a,b$ and then sending $\delta\downarrow0$ proves
\[
G_a/G_b\to1.                                            \tag{19}
\]

Let $H_v=\log v$. Equations (15) and (19) imply
\[
\alpha(v)=\exp(-(1+o(1))G_a(v)),\qquad
\beta(v)=\exp(-(1+o(1))G_b(v)).                          \tag{20}
\]
Also $h'(v)\sim1/H_v$. We compare $G_a$ with the barriers $(1\pm\delta)\log H_v$, for arbitrary fixed $0<\delta<1$. Above the upper barrier, (20) implies $\alpha=o(1/H_v)$ while $h'G_a\ge c\log H_v/H_v$. Thus $G_a'\le-c\log H_v/H_v$ there for large $v$. This forces an eventual crossing of the increasing upper barrier, and prevents a later upward crossing.

Below the lower barrier, (20) gives $\alpha\ge H_v^{-1+c}$ for some $c>0$, while $h'G_a=O(\log H_v/H_v)$. Hence $G_a'\ge\tfrac12 H_v^{-1+c}$ there, which exceeds the derivative of the lower barrier and forces an eventual upward crossing. It cannot cross downward afterwards. Therefore $G_a\sim\log H_v=\log\log v$. The same follows for $G_b$ from (19), establishing (1) and (2).

Finally integrate (16) on $[v,v+H_v]$. The first conclusion in (1) is uniform over this moving interval in the usual eventual sense, and $\log u\sim H_v$ there. Consequently
\[
\int_v^{v+H_v}h'(u)G_a(u)\,du\sim\log H_v.
\]
The boundary increment $G_a(v+H_v)-G_a(v)=o(\log H_v)$, since both endpoints are asymptotic to $\log H_v$. Thus $\int_v^{v+H_v}\alpha(u)\,du\sim\log H_v$. The $b$ calculation is the same. This proves (3).

The [ordered two-path argument](exclusion.md) uses these necessary conditions to exclude the edge event.
