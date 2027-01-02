# Five fixed sites suffice, with no quantitative rate

**Theorem.** Use the nearest-neighbour vertex-reinforced walk of [PC-91704](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/). The weights are positive and nondecreasing, with $w(k)\sim k/\ell(k)$ and $\ell(k)=\exp(\log k/\log\log k)$ for large $k$. Almost surely, simultaneously for all fixed integer intervals of five sites, the following implication holds. If the number of visits outside the interval through time $n$ is $o(n)$, some fixed consecutive triple in that interval receives $n-o(n)$ visits. More precisely, the limiting occupation measure is either uniform on an edge or $(1/4,1/2,1/4)$ on a consecutive triple.

For each five-site interval its concentration event equals, up to a null event, the union of the concentration events of its three consecutive triples. Taking a countable union, existence of a concentrated five-site interval is equivalent almost surely to existence of a concentrated three-site set. We do not prove either event has probability one. We also leave open whether the edge alternative occurs.

**Relation to earlier work.** Feng-Yuan Kuang's [submission #18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611), [pinned manuscript](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91704/README.md), proves the implication assuming $O(n/(\log n)^a)$ exterior visits for some $a>0$. We use its two-sided clocks, doubling method and level-crossing idea. Two changes remove the rate. In the positive-centre case the adverse return flux is estimated by exchange at the *outer* vertex, and the contraction tracks the ratio to the growing centre. In the vanishing-centre case weighted crossings of the two central edges rule out a persistent split of the mass. No claim is made here to the unconditional lower bound on leakage in #18611.

## 1. Notation and estimates

Translate the interval to $[-2,2]$. Use $L_n(j)=1+\sum_{i=0}^n{\bf1}_{X_i=j}$ and write
\[
 (D,B,m,A,C)=(L(-2),L(-1),L(0),L(1),L(2)).
\]
A subscript denotes time. With $F_n$ the number of visits outside the interval, work throughout on $F_n=o(n)$. Parity and nearest-neighbour counting give
\[
 A+B=n/2+o(n),\quad D+m+C=n/2+o(n),\quad
 C\le A+F_n+O(1),\quad D\le B+F_n+O(1).                 \tag{1}
\]
Indeed arrivals at 2 come from 1 or 3, and similarly on the left. The start can be any fixed site.

Write $W(k)=\sum_{j=1}^{k-1}1/w(j)$. For fixed positive $\alpha,\beta$ and fixed $b>0$,
\[
 W(n)\sim\ell(n)\log\log n,\quad
 \frac{\ell(n/(\log n)^b)}{\ell(n)}\to e^{-b},\quad
 W(\lfloor\beta n\rfloor)-W(\lfloor\alpha n\rfloor)
   =\ell(n)(\log(\beta/\alpha)+o(1)).                    \tag{2}
\]
The first follows by comparing the sum to the integral of $\ell(x)/x$ and differentiating $\ell(x)\log\log x$. The second follows by expanding $\log\ell$ at $\log n$. The last follows by a harmonic sum, uniformly over compact subintervals of positive ratios. For $U\ge u/(\log u)^b$, $U=O(u)$ and $1\le R\le K$ fixed in range, this also gives
\[
 W(U)-W(\lceil U/R\rceil)
  \ge \ell(u)(e^{-b}\log R-o(1)).                        \tag{3}
\]
Here and below a bounded change of a local time contributes $O(1)$.

Let $Y_{ij}$ sum $1/w(L_k(j))$ over jumps from $i$ to $j$ at steps $k\to k+1$. The two outgoing $Y$ clocks from any fixed site differ by a convergent martingale. Its actual squared increments sum to at most $2\sum_{k\ge1}1/w(k)^2<\infty$, giving bounded second moments by orthogonality. Also $W(L(j))$ is the sum of the two incoming clocks up to its initial value. Thus, on every interval of steps,
\[
 \Delta W(L(j+2))-\Delta W(L(j))
 =\Delta Y_{j+3,j+2}-\Delta Y_{j-1,j}+O(1).              \tag{4}
\]
This is the clock identity of #18611, with uniform-in-time bounded errors. Reflected versions always apply. Directed counts minus their predictable sums are $o(n)$ almost surely by the bounded-increment martingale strong law. In particular their interval errors on $[u,2u]$ are uniformly $o(u)$. Counts in opposite directions across the same edge differ by at most one on any interval, by alternation. All probability-one facts here can be taken simultaneously at all fixed sites.

## 2. A local contraction on intervals

Consider five consecutive locations $j-1,j,j+1,j+2,j+3$, with local times $Q,P,R,U,V$, respectively. Throughout a late interval $[s,t]$ suppose $P_k,Q_k,R_k\ge\eta k$ for a fixed $\eta>0$, and $V_k=o(k)$ uniformly as $s\to\infty$. Assume also that for every complete doubling $[u,2u]\subset[s,t]$ the gain of $P$ is at least $\eta' u$ for some fixed $\eta'>0$. We prove, with constants depending only on these fixed bounds, that for some $\kappa<1$, $b>0$,
\[
 \frac{U_{2u}}{P_{2u}}\le \kappa\frac{U_u}{P_u}
                                +O((\log u)^{-b}).       \tag{5}
\]
For a partial doubling $u\le v\le 2u$ in the interval we have
\[
 U_v\le K U_u+O(u/(\log u)^b).                            \tag{6}
\]

**Return estimate.** On any segment in $[u,v]$, the number of jumps from $j+3$ to $j+2$ is at most
\[
 1+w(V_v)\big((U_v+1)/w(\lfloor\eta u\rfloor)+O(1)\big). \tag{7}
\]
Indeed reverse the crossings with cost at most one, use the largest possible destination weight $w(V_v)$, and exchange the two outgoing clocks at $j+2$. The clock towards $j+1$ is bounded using $R\ge\eta u$ and the number of departures. Since $w(V_v)=o(w(u))$ by monotonicity and regular variation, and $w(u)=o(u/(\log u)^b)$ for every fixed $b$, (7) is $o(U_v)$ if $U_v\ge u/(\log u)^b$. On a final segment with $U_k\ge U_v/K'$ for fixed $K'$, its contribution to $Y_{j+3,j+2}$ is then $o(\ell(u))$ by (2) and monotonicity. This step uses just a vanishing share at the site $j+3$.

**Full doubling.** Write $r=P_{2u}/P_u$. There are constants $1<r_0\le r\le r_1<\infty$. The gain of $Y_{j-1,j}$ is at least $c\ell(u)$ for some $c>0$. Indeed among at least $\eta'u-O(1)$ departures from $j$, the probability of choosing $j-1$ is bounded below uniformly by regular variation. The count estimate and alternation give a linear number of jumps back, each contributing at least $1/w(2u+2)$. The gain of $W(P)$ is $(\log r+o(1))\ell(u)$. Using incoming clocks at $j$ and exchanging at $j+1$, the gain of $Y_{j+1,j+2}$ on the whole doubling is at most $(\log r-c+o(1))\ell(u)$.

Choose $\kappa<1$ close to one and $b>0$ small enough that $\kappa r_0>1$ and
\[
 e^{-b}\log(\kappa r)>\log r-c/2 \qquad (r_0\le r\le r_1).
\]
If $U_{2u}\ge u/(\log u)^b$ and $U_{2u}>\kappa r U_u$, consider the final segment starting at level $\lceil U_{2u}/(\kappa r)\rceil$. Its gain of $W(U)$ is at least $(e^{-b}\log(\kappa r)-o(1))\ell(u)$ by (3). Its two incoming contributions are at most the whole-doubling bound just proved and $o(\ell(u))$ from (7). The contradiction proves (5). For (6) the gain from the near side is at most $(\log r_1+o(1))\ell(u)$, enlarging $r_1$ to bound every partial ratio. Use the same final segment with a constant $K$ satisfying $e^{-b}\log K>\log r_1$.

**Summation.** On any such interval starting with $U_s/s=o(1)$,
\[
 \Delta Y_{j+2,j+1}=o(\ell(t))                           \tag{8}
\]
uniformly as $s\to\infty$. Indeed put $u_i=2^i s$ and $z_i=U_{u_i}/P_{u_i}$. Iterating (5) first gives
\[
 z_i\le\kappa^i z_0+O\left(\sum_{h=0}^{i-1}\kappa^{i-1-h}(\log u_h)^{-b}\right).
\]
Since $\eta u_i\le P_{u_i}\le u_i+2$, this gives $U_{u_i}/u_i=O(\kappa^i U_s/s+(\log u_i)^{-b})$. For the convolution, split prior indices at $i/2$ and use geometric decay on the older half. By (6), the contribution on a complete or final partial block is at most a constant times $\ell(u_i)(\kappa^i U_s/s+(\log u_i)^{-b})$. The geometric terms sum to $o(\ell(t))$. The terms with $u_i\le\sqrt t$ sum to $O((\log t)\ell(\sqrt t))=o(\ell(t))$. The remaining sum is $O(W(2t)/(\log t)^b)=o(\ell(t))$ by (2) and dyadic comparison. Without any smallness of $U_s/s$, the proof gives the more general upper bound
\[
 \Delta Y_{j+2,j+1}\le K_1\ell(t) U_s/s+o(\ell(t))        \tag{9}
\]
with the little-oh uniform for late starting times.

## 3. If the centre has positive upper density

Suppose $\limsup m_n/n>0$. We first show $\liminf m_n/n>0$. Choose $K>1$ large so that $\max(C,D)/m\le K$ at arbitrarily late times. If this ratio can subsequently reach $2K$, take a first such crossing after a late starting time. Assume the right side wins at $t$, and take the last $s$ before $t$ with $C_s/m_s\le K$. By (1), $m_k\ge c_0 k$ up to this crossing, and $C_k\ge c_1 k$ on $[s,t]$, allowing bounded rounding errors at the ends. Also $A_k\ge c_2 k$ by (1).

On every full doubling inside this interval, $m$ gains at least a fixed positive multiple of $u$. In fact the number of departures from $\pm1$ is $u/2+o(u)$ by (1), with probabilities of going to 0 bounded below. Then $A$ also gains at least a fixed positive multiple of $u$ from departures at 0, as $A$ is macroscopic. Apply Section 2 **centred at 1**, with $(Q,P,R,U,V)=(m,A,C,L(3),L(4))$. Both $L(3),L(4)$ are $o(n)$. Equation (8) gives $\Delta Y_{3,2}=o(\ell(t))$. By (4), $W(C)-W(m)$ can increase by at most $o(\ell(t))$ across this interval. Its initial value is at most $(\log K+o(1))\ell(s)$, while the final value is at least $(\log(2K)+o(1))\ell(t)$. Since $\ell$ is eventually increasing this is impossible. Reflection gives the same conclusion on the left. Hence $m_n\ge c_0 n$ eventually.

### Macroscopic endpoints

For every $\eta>0$, at times $n$ with $A_n,B_n\ge\eta n$ we have
\[
 C_n+D_n=o(n),\qquad m_n=n/2+o(n).                       \tag{10}
\]
We give the fluid argument of §4 of #18611 to specify exactly where the weaker hypothesis suffices. On such a subsequence take a uniformly convergent further subsequence of the five interpolated functions $L_{\lfloor ns\rfloor}/n$, $0\le s\le1$, using boundedness and their common Lipschitz bound. Use the same letters for the limits. For $s>0$,
\[
 A+B=m+C+D=s/2,\quad m\ge c_0s,\quad
 \frac A{A+B}m'=\frac m{m+C}A',\qquad C'=\frac C{m+C}A'
\]
almost everywhere, with mirrored equations for $B,D$. Indeed the first differential equation counts both directions across the edge $0,1$, and the second counts arrivals at 2. Arrivals from 3 have $o(n)$ total. On each compact interval away from zero the probabilities converge uniformly because $w(\max(1,\lfloor nz\rfloor))/w(n)\to z$ uniformly for bounded $z\ge0$ by monotonicity and the continuous limit. The compensator sums then converge to the corresponding integrals against the local-time functions, since the cumulative departure counts converge uniformly and the limit integrands are continuous. Count errors are uniformly $o(n)$ through time $n$.

Since $A'+B'=1/2$, adding the two central in-flows bounds $m'$ below by a positive constant. On each compact subinterval of $(0,1]$, each of $A,B,C,D$ satisfies a scalar equation $y'=g(s)y$ with bounded coefficient. Thus $A,B$ stay positive by their terminal values, and $C,D$ each stay positive or vanish identically. For positive terms,
\[
 \frac{d\log C}{d\log m}=\frac A{A+B},\qquad
 \frac{d\log D}{d\log m}=\frac B{A+B},\qquad
 \frac{d\log(A/B)}{d\log m}=\frac{C-D}{A+B}.
\]
If $C,D>0$, then $CD/m$ is a positive constant, impossible as $s\downarrow0$. If $C>0,D=0$, then $C/m$ is nonincreasing forward and bounded below by its positive terminal value. Thus $(C-D)/(A+B)$ has a positive lower bound, so $A/B\to0$ backwards. But $A\ge C$ by (1), and $C/(A+B)$ has a positive lower bound. The reflected case gives the same contradiction. This proves (10) by compactness.

### Selecting the triple

On intervals $[s,t]$ where $A_k,B_k\ge\eta k$, apply Section 2 centred at 0 in both directions. The required increase of $m$ on each full doubling follows from the departures from $\pm1$ as above. Now $V=L(\pm3)=o(n)$, and $U_s/s=o(1)$ by (10). Using (8) twice and exchanging outgoing clocks at 0 gives
\[
 \Delta(W(A)-W(B))=o(\ell(t))                            \tag{11}
\]
uniformly as $s\to\infty$.

Set $r_n=A_n/(A_n+B_n)$. Its steps tend to zero. If it has distinct lower and upper limit, choose two interior levels strictly between them on the same side of $1/2$. There are arbitrarily late traversals from the level nearer $1/2$ to the farther one, staying between these levels up to vanishing overshoots. On these intervals (2) gives $W(A)-W(B)=\ell(n)(\log(r_n/(1-r_n))+o(1))$. Its absolute value must grow by at least a fixed multiple of $\ell(t)$, contrary to (11). If the limit is interior, fix a sufficiently late starting time in (11), send $t$ to infinity and then send the starting time to infinity. This gives $W(A)-W(B)=o(\ell(n))$, so the limit is $1/2$. Equation (10) yields the central balanced profile. If $r_n\to1$, then $B=o(n)$ and $D=o(n)$ by (1), giving the triple $0,1,2$. If $r_n\to0$ the reflected triple works.

## 4. If the centre has vanishing density

Suppose now $m=o(n)$. Arrivals from the centre or from outside the interval account for $o(n)$ visits to the two outer edges. Alternation gives $C=A+o(n)$ and $D=B+o(n)$.

We first record a lower bound on $m$ to simplify the weighted counts. Put
\[
 T=\max(0,Y_{3,2}-Y_{-1,0},Y_{-3,-2}-Y_{1,0}).
\]
By (4) this equals $\max(W(m),W(C),W(D))-W(m)+O(1)$ at every time. If it increases at a step, an increasing maximizing term at the new time must correspond to a jump from 3 to 2 or its reflection. In the first case $W(C)$ is within a bounded additive error of the largest of the three potentials. By (1) the largest local time is at least $n/7$ eventually, and $W(\lfloor n/7\rfloor)-W(\lfloor n/8\rfloor)\to\infty$ by (2). Thus this jump has weight at most $1/w(\lfloor n/9\rfloor)$ eventually, and likewise on the left. Summing only positive increments, and charging each to its preceding exterior visit, gives $T=o(W(n))$. Indeed a doubling $[u,2u]$ costs at most $O(F_{2u+1}/w(\lfloor u/10\rfloor))=o(\ell(u))$, and the sum of the $\ell(u)$ over dyadic blocks is $O(W(2n))$ by (2). The initial finite contribution is harmless. Consequently
\[
 W(m_n)\sim W(n),\quad m_n\ge n/(\log n)^a
       \text{ eventually for every }a>0,\quad
 w(m_n)/w(n)\sim m_n/n.                                 \tag{12}
\]
For the middle conclusion compare with $W(\lfloor n/(\log n)^a\rfloor)/W(n)\to e^{-a}$. For the last, squeeze $\ell(m_n)/\ell(n)$ between $e^{-a}+o(1)$ and $1+o(1)$ for every $a>0$.

Consider any late interval $[s,t]$ with $r_k$ in a fixed compact subinterval of $(0,1)$. All four outer local times are bounded below by a fixed multiple of $k$. We claim
\[
 \begin{aligned}
 \Delta\log A &= \sum_{k=s}^{t-1} r_k\,(\log m_{k+1}-\log m_k)+E_A,\\
 \Delta\log B &= \sum_{k=s}^{t-1} (1-r_k)\,(\log m_{k+1}-\log m_k)+E_B,\\
 |E_A|+|E_B|&\le \epsilon_s(1+\Delta\log m+\Delta\log A+\Delta\log B),
                 \qquad\epsilon_s\to0 .                  \tag{13}
 \end{aligned}
\]
To see this, count crossings of $0,1$ in both directions with weight $1/m_k$. Alternation and monotonicity of the weights bound the difference on every such interval by $1/m_s$. For each direction, replacing counts by conditional expectations incurs $o(1)$ error uniformly on late intervals. Indeed the weighted count minus its compensator is a convergent martingale, since the actual squared weighted counts sum to at most $\sum_{j\ge1}j^{-2}$ in each direction. Outgoing crossings from 0 use distinct departure local times, and incoming ones distinct pre-arrival local times.

For $0\to1$ the conditional probability when at 0 is $r_k+o(1)$ by uniform regular variation. For $1\to0$ the conditional probability when at 1, divided by $m_k$, is
\[
 \frac{w(m_k)}{m_k(w(m_k)+w(C_k))}=\frac{1+o(1)}{A_k}
\]
by (12), $m_k=o(k)$ and $C_k=A_k+o(k)$. Summing $1/A_k$ over departures from 1 gives $\Delta\log A+O(1/A_s)$ by the harmonic sum, allowing a single end discrepancy. For departures from 0 replace $1/m_k$ by $\log(m_k/(m_k-1))$ at cost $O(1/m_s)$ upon summation. These logarithmic increments occur one step before departure, so shifting $r_k$ back one step and handling the two ends costs at most $o(1)(1+\Delta\log m)$ because its steps vanish. This proves the first equation, and reflection gives the other. Every relative approximation here holds uniformly over late times in the chosen band.

Adding the equations lets us absorb the errors to obtain $|E_A|+|E_B|\le o(1)(1+\Delta\log m)$ uniformly. On any band $r\ge1/2+\delta$ bounded away from 1,
\[
 \Delta\log(A/B)\ge (2\delta-o(1))\Delta\log m-o(1).
\]
Thus arbitrarily late crossings inwards across two distinct levels in this band are impossible. The reflected inequality applies below $1/2$. As in Section 3, nonconvergence would give such crossings. If the limit were interior, adding (13) on a terminal interval would imply $\log A_n+\log B_n\sim\log m_n$. This contradicts $A_n,B_n$ both linear and $m_n\le n+2$. Therefore $r_n\to0$ or $1$, and one outer edge receives $n-o(n)$ visits.

## 5. Conclusion

Sections 3 and 4 give a consecutive triple in the original five-site interval. For any such triple, centre a five-site window on its middle site. The middle site has density $1/2$ by parity. Apply Section 3 in this shifted window. The endpoint shares converge either to equality, giving the balanced profile, or to an extreme, giving an edge. All statements used hold simultaneously over integer centres by countability. Conversely any consecutive triple lies in a fixed interval of five sites. For an arbitrary disconnected set of three sites, each isolated site has at most one plus the number of outside visits, since its arrivals come from outside. Thus concentration on such a set forces an adjacent pair to carry $n-o(n)$ visits. This proves the event equivalence and the profile assertion.
