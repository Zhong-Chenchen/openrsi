# A strict comparison for all heights in the outer two columns

Chen Zhong, Wuhan University · PC-91648

**Proposition.** On the vertex rectangle $\{0,\ldots,m\}\times\{0,\ldots,n\}$, $m\ge2$, $n\ge1$, with independent mean-one exponential weights, let $\Gamma$ be the up-right maximum-weight path. For every $1\le s\le n$,
$$
\Pr(\Gamma=E^{m-1}N^s E N^{n-s}) < \Pr(\Gamma=E^m N^n).
$$
The reflected and end-reversed comparisons follow by the symmetries of the rectangle (with axes exchanged when appropriate). This supplies an unbounded family of exact comparisons for the square problem. No asymptotic approximation or finite-size extrapolation is used.

## 1. The strip and the transform

Let $A_j,B_j$ denote the vertex weights in columns $m-1,m$ at height $j$. Only the $2s$ entries $A_1,\ldots,A_s$ and $B_0,\ldots,B_{s-1}$ will be changed. Write
$$
a_i=\sum_{j=1}^i A_j,\quad b_i=\sum_{j=1}^i B_{j-1},\quad
r_i=a_i-b_i,\quad M_i=\max_{0\le j\le i}r_j,
$$
with zero initial sums. Write $T=a_s$ and $S=b_s$. If the proposed path is optimal, then $q=r_s=T-S$ is the strict maximum of $r_0,\ldots,r_s$: crossing from the penultimate column to the last at height $k<s$ would lose exactly $r_s-r_k$. Equalities, including ties among any of these partial sums, have probability zero. Set $c=q-M_{s-1}>0$.

Make new cumulative weights $u_i=\sum_{j=1}^i A'_j$ and $v_i=\sum_{j=1}^i B'_{j-1}$ by setting $u_0=v_0=0$ and
$$
u_i=a_i-M_i,\qquad v_i=b_i+c+M_{i-1}\qquad(1\le i\le s).
$$
Take successive differences to define the new vertex weights. These are positive: when the maximum increases the increment of $u$ is at least the positive increment of $b$, and otherwise it is the increment of $a$. The increments of $v$ are positive directly. We have $u_s=S$ and $v_s=T$, so the total of the altered weights is unchanged. The new corner path has exactly the old proposed path's weight.

For $1\le i\le s$,
$$
v_i-u_i=c+M_{i-1}+M_i-r_i,\qquad
L_i:=\min_{i\le j\le s}(v_j-u_j)=c+M_{i-1}.
$$
For the second identity all subsequent values are at least the right-hand side, and the first new record at or after $i$ gives equality. Such a record exists by the strict maximum at $s$.

This is an injection preserving Lebesgue volume. The inverse on the image is
$$
c=L_1,\quad M_{i-1}=L_i-L_1,\quad M_s=v_s-u_s,\quad
a_i=u_i+M_i,\quad b_i=v_i-L_i.
$$
Indeed the forward formulas and these inverse formulas are piecewise linear with integer coefficients, with finitely many pieces. On each full-dimensional linearity region the forward map has a left inverse because the map is injective there, hence its matrix is nonsingular. Subdividing by inverse regions gives an integer inverse matrix, so the determinant has absolute value one. Cumulative sums and successive differences also have unit absolute determinant. Preservation of the total weight now proves preservation of the joint exponential density, including when all exterior weights are held fixed.

## 2. Every competitor is controlled

An arbitrary competitor first enters column $m-1$ at some row $t$ and crosses to column $m$ at some $k\ge t$. Keep its exterior prefix fixed. If $t=0$ the prefix is forced. For $1\le k\le s$ the new competitor then loses $v_k-u_k>0$ to the new corner. For $k>s$ it loses $q+\sum_{j=s+1}^k(B_{j-1}-A_j)>0$, since the sum is the old proposed path's advantage over crossing at $k$ with entry at row zero.

If $1\le t\le s$, compare to the **old competitor with this same exterior prefix** and crossing at $s$. For $t\le k\le s$, subtract the new competitor's weight from the weight of that old competitor. The difference is
$$
(T-a_{t-1})-\big[(u_k-u_{t-1})+(T-v_k)\big]
    =v_k-u_k-M_{t-1}\ \ge\ c.
$$
For $k>s$ the difference is $q-M_{t-1}+\sum_{j=s+1}^k(B_{j-1}-A_j)$, again at least $c$. Old optimality therefore bounds all these new competitors strictly below the new corner. Finally when $t>s$, no changed entry is visited, and the competitor is bounded by old optimality directly.

## 3. Strictness

For every image point, every competitor entering at $1\le t\le s$ loses at least $c=\min_{1\le i\le s}(v_i-u_i)$. Give every corner vertex weight 10, all remaining vertices weight 1 except $(m-2,1)$ which gets 18. Every competing path that visits this exceptional vertex loses at least two corner vertices and can regain only 17 above the all-ones off-corner comparison. Paths avoiding it lose at least 9. The path going east to $(m-2,0)$, north once, east twice and then north to the target loses exactly 1. It enters the strip at $t=1$ while $c=9$. This configuration has a neighborhood of positive probability on which the corner is optimal and the image constraint fails. Together with the measure-preserving injection this gives the strict inequality.

## Scope and references

The same comparison applies for the square after reflection or simultaneous path reversal and rotation by $\pi$. Paths with earlier departures from the bottom row can have competitors entering the strip below the proposed entry point, which this proof does not control. The argument is for exponential vertex weights. For background on the modal-path problem and the different small-Bernoulli monotonicity theorem, see [Alberts and Cator](https://arxiv.org/abs/1907.00407) and [McKeown and Nakajima, Theorem 3](https://arxiv.org/abs/2608.11378v2).
