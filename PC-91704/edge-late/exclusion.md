# A fixed edge has probability zero of carrying the limiting occupation

**Theorem.** Under the original assumptions of [PC-91704](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/), almost surely no pair of sites receives \(n-o(n)\) visits through time \(n\).

The argument needs only a hypothetical edge limit. In particular it makes no assumption of a global classification. [Denis Titov, #18689, §§3–6](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/b5a309aeb0a06c5f5f13a55ebd66474d2c36f4fe/pc-91704/proof.md) introduced the local synchronization and the ordered jump accounting used here in an argument about **separated** components. Its proposed classification leaves an adjacent pair as an alternative. On one occupied edge the weak neighbours have vanishing shares, so transfer across that edge must be estimated at a different scale. The ingredients here are a two-sided estimate for the weak shares, a comparison of just **two fixed paths**, and unbounded amplification on a log-time interval of length \(\log\log n\).

## 1. Consequences of a putative edge limit

Nonadjacent sites cannot carry asymptotically all visits by nearest-neighbour counting. Fix an edge, translate it to \(\{0,1\}\), and allow a fixed translated starting point \(z\). Use
\[
 H(t)=\log\log t,\quad \ell(t)=\exp(\log t/H(t)),\quad
 b(k)=1/w(k),\quad J(k)=b(k)-b(k+1)\ge0,\quad W(m)=\sum_{1\le k<m} b(k).
\]
Write \(a(n)=L_n(-1)\), \(b_{\rm out}(n)=L_n(2)\), \(a_0(n)=a(n)\), \(a_1(n)=b_{\rm out}(n)\). Each central site has share tending to \(1/2\). The [balance lemma](balance.md), with its [preliminary clock estimates](proof.md), gives on a probability-one set restricted to this event, for \(i=0,1\),
\[
 \begin{split}
 a_i(n)&=n/H(n)^{1+o(1)},\qquad L_n(-2)+L_n(3)=o(n/(\log n)^p)
          \quad\text{for each fixed }p>0,\\
 \int_v^{v+\log v}\frac{2 a_i(\lfloor e^u\rfloor)}{\lfloor e^u\rfloor}\,du
       &\sim\log\log v.                                             \tag{1}
 \end{split}
\]
The last quantity is \(\log H(n)\) for \(v=\log n\). We need the integral estimate, since pointwise exponents alone allow an appreciable loss.

For \(m\) departures from central site \(i\), let \(k_i(m)\) count those to its weak neighbour (\(-1\) at 0, 2 at 1). The physical time of the \(m\)-th departure is \((2+o(1))m\). Visits to the weak neighbour not coming from \(i\) are at most the far-site count plus a constant. Thus
\[
 k_i(m)=m/H(m)^{1+o(1)},\qquad k_i(m)\ge (1-o(1))a_i(m).            \tag{2}
\]
The second bound uses monotonicity, since the time of the last arrival caused by the \(m\)-th departure is at least \(m\). Only a bounded shift of the time argument is needed when counting the initial visit.

For a large integer \(M\), put \(H=H(M)\) and \(m_j=2^jM\) for \(1\le j\le\lfloor H/\log 2\rfloor\). Equations (1)–(2) give for each side
\[
 \sum_j k_i(m_j)/m_j\ \ge\ c\log H.                                \tag{3}
\]
Indeed, on the time range from \(m_j/2\) to \(m_j\) the integrand in log-time is bounded by a constant times \(a_i(m_j)/m_j\). The omitted end of length less than \(\log 2\) costs \(O(1)\).

## 2. Two ordered paths and their clock differences

Use the paused exponential construction and the monotonicity lemma of Tarrès as given by [Basdevant, Schapira and Singh, §3.3, Lemma 3.2, pp. 7–9](https://arxiv.org/abs/1201.0658v2), with weight on visit counts \(m\mapsto w(m+1)\). Each directed edge has a list of independent mean-one exponentials \(\xi_{ij}(k)\), indexed here from 1. At vertex \(i\), the \(k\)-th loaded clock towards \(j\) has duration \(\xi_{ij}(k)b(L(j))\). It runs only while at \(i\). Its destination count cannot change before it rings, by the line geometry. Racing the clocks gives the prescribed chain. We use recurrence from [Qin, Theorem 1.1, condition (3)](https://arxiv.org/abs/2612.44698v1), since \((\log n)/\log\log n\) dominates each \((\log n)^\beta\), \(0<\beta<1\).

Suppose the edge event has positive probability. Condition on all exponentials except the first \(0\to1\) exponential. By Fubini there is a realization with two distinct positive choices giving recurrent, tie-free paths \(X,Y\) both satisfying (1)–(3), the smaller exponential in \(Y\). We can impose the following almost sure estimates for the four directed lists leaving 0 and 1. Among their first \(4m\) entries, individual values are \(O(\log m)\), and every consecutive segment of length at least \(\sqrt m\) has sum between half and twice its length, for all large \(m\). Use exponential tails and a union bound over \(O(m^2)\) segments, then Borel–Cantelli. Changing a single finite value has no effect on the resulting bounds, or one may include both bounds in the full-measure event before conditioning.

Let \(R_i^P(m),Q_i^P(m)\) count right and left departures in the first \(m\) departures at \(i\) for path \(P\). All such prefixes exist. Monotonicity at the next visit gives
\[
 d_i(m)=R_i^Y(m)-R_i^X(m)=Q_i^X(m)-Q_i^Y(m)\ge0 .
\]
For a path \(P\), let \(U^P_{ij}(r)\) be the sum of durations of the first \(r\) clocks towards \(j\) from \(i\). At the \(s\)-th visit to a site \(i\), the number of arrivals there from its right is
\(R_i^P(s-1)+{\bf1}_{z>i}\), and from its left is \(Q_i^P(s-1)+{\bf1}_{z<i}\). This follows by alternating crossings, also when the first visit is the initial one. Thus at a fixed arrival index from the left the destination's visit number is weakly larger in \(Y\), and from the right it is weakly smaller. The pre-arrival local time at the \(s\)-th visit equals \(s\).

With \(r=R_i^X(m), l=Q_i^X(m)\), set
\[
 D_i(m)=(U^X_{i,i+1}-U^Y_{i,i+1})(r)
        +(U^Y_{i,i-1}-U^X_{i,i-1})(l).
\]
All summands are nonnegative, including the first modified clock. Hence \(D_i\) is nondecreasing, and \(D_0\) is eventually bounded below by a positive constant from the modified clock. Also
\[
 D_i(m)\le C\log(m)\,W(m+1)\le C'\ell(m) H(m)\log m .             \tag{4}
\]
In fact the \(k\)-th clock in a directed list has destination count at least \(k\).

## 3. A lower bound for the displacement of the directional counts

For the rest of the proof, \(k_i=k_i^X\). Define
\[
 \rho_i(m)=1+\left|\log\frac{k_i^X(m)}{k_i^Y(m)}\right| .
\]
Both paths satisfy (2), so \(\rho_i(m)=o(\log H(m))\). If \(D_i(m)\) is eventually bounded away from zero, then for all sufficiently large \(m\),
\[
 d_i(m)\ge c\,\frac{D_i(m) w(k_i(m))}{\rho_i(m)} .                 \tag{5}
\]
This bound allows the two paths' weak counts to have an unbounded ratio.

To prove it, abbreviate \(d=d_i(m)\). After a local prefix the two consumed clock sums differ by at most the duration of the next clock on the lagging side, because its next ring has yet to occur. Equivalently, evaluate at the following visit when both clocks are available. Subtract these inequalities for \(X\) at \((r,l)\) and \(Y\) at \((r+d,l-d)\). Then
\[
 D_i(m)\le
 U^Y_{i,i+1}(r+d)-U^Y_{i,i+1}(r)
 +U^Y_{i,i-1}(l)-U^Y_{i,i-1}(l-d)+o(1).                            \tag{6}
\]
The terminal errors are \(O(\log(m)/w(k_{\min}))=o(1)\), where \(k_{\min}=\min(k_i^X(m),k_i^Y(m))=m^{1-o(1)}\). Each list involved has index at least \(k_{\min}\) up to an immaterial shift. Even the crude individual exponential bound in (6) thus forces \(d\ge m^{1-o(1)}\). In particular the segment estimates of §2 apply.

If \(d\le k_i(m)/2\), every term in (6) has index at least \(k_i(m)/2\), so its two sums together cost at most \(C d/w(k_i(m))\). If \(d>k_i(m)/2\), the strong direction costs \(O(d/w(\lfloor m/2\rfloor))=O(\ell(m))\). For the weak direction the indices run between \(k_{\min}\) and \(k_{\max}=\max(k_i^X,k_i^Y)\). Split them into dyadic ranges starting at \(k_{\min}\). On each such range the sum of the exponentials is at most a constant times its lower endpoint, by extending to a full range for the final piece. The cost per range is \(O(\ell(m))\), using \(1/w(j)\le C\ell(m)/j\) for these indices. Thus \(D_i(m)\le C\rho_i(m)\ell(m)+o(1)\). Since \(\ell(k_i(m))/\ell(m)\to1\) by (2), we have \(w(k_i(m))\ell(m)\sim k_i(m)\). This gives (5) also in the second case.

## 4. Transfer across the central edge

Let \(i\) be a central site, \(j=1-i\). At the \(s\)-th visit to \(i\), the two arrival counts from \(j\) differ by \(d_i(s-1)\). For each of the intervening directional indices in the list \(j\to i\), one path's destination visit number is at most \(s\) and the other's is larger. Expanding the difference in \(b\) as a sum of nonnegative jumps, this contributes \(J(s)\) times the exponential at that index to \(D_j\), once the base prefix at \(j\) includes the index. For the single modified right exponential one uses its smaller value, since
\(\xi_X b_X-\xi_Y b_Y=(\xi_X-\xi_Y)b_X+\xi_Y(b_X-b_Y)\).
Even if an exponential occurs at several \(s\), the jump indices in its expansion are distinct. This is the ordered jump accounting of #18689 §5. It permits summing the contributions over \(s\).

All indices for the visits \(m<s\le2m\) are at most \(2m\). They are included by the first \(4m\) departures from \(j\) in \(X\) since its strong count is \((1-o(1))4m\). For \(i\) with a positive lower bound on \(D_i\), (5) makes the contributing segments long enough to have sum at least \(d_i(s-1)/2\) eventually. For an integer \(M\) set
\[
 M'=\lceil 4M e^{H(M)}\rceil,\qquad
 \rho(M)=\max_{i=0,1}\ \sup_{M\le l\le M'}\rho_i(l)=o(\log H(M)).
\]
The little-oh is uniform because \(H(l)=H(M)+o(1)\) on this range. For each dyadic \(m=m_j\) of §1 (using the dyadic index there independently of the site label), the contributions to \(D_{1-i}(M')\) from \(m<s\le 2m\) are at least
\[
 \frac{cD_i(M)w(k_i(m))}{\rho(M)}
        \sum_{m<s\le 2m}J(s)
 \ \ge\ \frac{c'D_i(M)}{\rho(M)}\,\frac{k_i(m)}m .               \tag{7}
\]
Indeed the jump sum is \(b(m+1)-b(2m+1)\sim 1/(2w(m))\), and \(w(k_i(m))/w(m)\sim k_i(m)/m\). This use of the whole dyadic interval tolerates arbitrary plateaus in the nondecreasing weights.

Apply (7) first at \(i=0\) to seed a positive lower bound at site 1. Now both sites satisfy (5). For either direction, sum the disjoint blocks in (7) and apply (3) to get
\[
 D_{1-i}(M')\ge c'\frac{\log H(M)}{\rho(M)}D_i(M).
\]
The multiplier diverges, whereas \(\ell(M')/\ell(M)\to e\), by the mean value theorem applied to \(v/\log v\). Hence along the iteration \(M\mapsto M'\), \(\min_i D_i(M)/\ell(M)\) at least doubles at each step for sufficiently large starting \(M\). This contradicts (4). Indeed, if \(v_j=\log M_j\), then \(v_{j+1}\le v_j+2\log v_j\) eventually, so \(v_j=O((j+C)^2)\) by induction and \(H(M_j)\log M_j=v_j\log v_j\) grows at most polynomially.

We have ruled out the two choices provided by Fubini. The edge event therefore has probability zero. A countable union finishes the proof. No claim that some fixed triple captures the walk is used to exclude the pair. The latter existence claim is the subject of #18689.
