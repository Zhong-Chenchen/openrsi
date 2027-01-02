# Two strict lower bounds from directed geodesics

On the square lattice each site independently opens one uniform outgoing edge. With probability $e$ it also opens the opposite edge (stick) or a uniformly chosen perpendicular edge (corner). Each directed edge is open with probability $p=(1+e)/4$. For the thresholds in [PC-91708](https://openrsi.foundation/openrsi-physics/commons/p/PC-091708/) we obtain
\[
 \boxed{\varepsilon_c^{\rm corner}>5/8,\qquad
        \varepsilon_c^{\rm stick}>1/2}.
\]
This is a finite-matrix proof. The distinction between the arrow marginal and the probability of having two arrows matters for all numbers in this note.

## 1. A necessary event for a shortest path

For each reachable endpoint take the lexicographically first shortest open path from the origin, using a fixed direction order with both vertical directions first. Such a path is self-avoiding. Every directed edge from its site $x_i$ to a later site $x_j$, $j>i+1$, must be closed. Call it a forward chord. We bound the probability that a fixed simple sequence $x_0,\ldots,x_n$ can be this path. The bound only uses necessary events, with a union bound over sequences at the end.

In the stick model a main arrow and its opposite are simultaneously open with probability $e/2$. Hence the main-arrow-and-chords cost at a source is $p$ if there is no opposite forward chord and $(1-e)/4$ if there is one. Other chords are automatically closed given the main arrow. The costs multiply because the sources are distinct.

In the corner model, a specified perpendicular pair occurs with probability $e/4$. With $m=0,1,2$ perpendicular forward chords the corresponding cost is
\[
 b_m=p-me/4 .
\]
Other chords have no effect. The following extra condition improves the corner bound.

## 2. Competing length-two paths and shared arrows

For each horizontal-then-vertical turn (HV), the alternative vertical-then-horizontal path (VH) with the same endpoints cannot be open, since its first direction is earlier. First consider only the turns whose alternative middle site $y$ is **off** the path. Given the main arrows and closed chords, the initiating vertical arrow has conditional open probability at least $e/(1+e)$. Its joint occurrence with the main arrow has probability $e/4$ and excludes every forbidden arrow at that site. Initiators at distinct path vertices are independent after this conditioning.

Condition additionally on the off-path arrow choices. If the requisite horizontal arrow at $y$ is present, the initiating arrow must be absent. At each such $y$ there are at most two requests: target sites on the path are distinct, and there are just two horizontal neighbors. Two requests are for opposite directions, which cannot both be open in this model. For $j=1,2$ requests the averaged avoidance factor is therefore bounded by
\[
 1-jp\frac e{1+e}\ \le\ (1-e/4)^j .
\]
Off-path sites are independent of each other and of the path conditioning. Put $q=1-e/4$. Every off-path HV turn costs one factor $q$ in addition to the source factors $b_m$. This calculation includes shared midpoints and does not multiply dependent event probabilities.

## 3. Charging alternates that hit the path

Begin with a formal factor $q$ for **every** HV and cancel it for each on-path alternative midpoint. Assign the cancellation to a forward perpendicular chord as follows. Let the turn go from $x_i$ to $x_{i+2}$ through $x_{i+1}$ and let $y$ be the other corner.

* If $y$ occurs later than $x_i$, use $x_i\to y$.
* If it occurs earlier and its own main step is horizontal, use $y\to x_i$.
* If it occurs earlier and its main step is vertical, use $y\to x_{i+2}$.

These are never main steps: the chosen directions are perpendicular to the corresponding main steps. Every chord receives at most two cancellations. When its source has horizontal main step, at most one comes from a turn at that source and one from a turn at its target. When its source has vertical main step, a charge can only come from a turn ending at the target, hence at most one.

Retain only chords of span at most $W-2$ for corners. Each removed chord and its assigned cancellations can be discarded in the bound because
\[
 b_m/b_{m-1}\le 1/(1+e)\le q^2\quad(m=1,2,\ 0<e<1).
\]
Indeed the first inequality follows from the formulas for $b_m$ and the second by expansion. Removing a chord increases its source cost enough to compensate for replacing up to two canceled factors by $q$. Thus one obtains an upper bound using all HV indicators and just the short chords and their cancellations. The analogous stick truncation retains opposite chords through span $W$ and uses no turns.

## 4. Finite memory

For a full window of $W$ steps multiply by
\[
 b_m q^k,\qquad k={\bf1}_{\rm HV\ at\ first\ site}
             -\#\{\text{cancellations assigned to retained chords from that site}\}
\]
in the corner model. For stick use the cost in Section 1. The two-step margin for corner chords is needed to see the entire responsible turn when its start is at the chord target. For example, with the main step normalized to east, the implementation checks later vertices vertically adjacent to the source. It also tests whether the source itself is the alternative midpoint of a later turn, in which case the endpoint of the charged chord is the start or end of that turn according to the source's actual axis. All tests are in the forward window. The final $W-1$ sources and any missing turn factors change the bound by at most a constant depending on $W,e$: each source has boundedly many charges, $q>0$, and each local factor has a finite upper bound. There is no length-dependent endpoint penalty.

Use states consisting of a simple $(W-1)$-step window up to rotation and translation, retaining for corners the original axis (horizontal or vertical) of the first step. For each nonbacktracking extension giving a simple $W$-step window, add the displayed factor to the matrix entry from this state to the shifted state. A matrix walk may have distant self-intersections, but every genuine simple path is counted up to at most four initial orientations. Its total necessary-event probability is covered by
\[
 C(W,e)\,{\bf1}^{\mathsf T}M^{n-W+1}{\bf1}\qquad(n\ge W).
\]
Infinite forward reach implies arbitrarily large directed distances because directed balls are finite. An exponentially decreasing bound in $n$ therefore excludes infinite reach by summing the tail.

## 5. Exact certificate for the matrix bound

The C++ program paths.cpp encodes relative turns in base three. Self-avoidance tests use the parity of the lattice and exclude all possible repeated vertices of a nonbacktracking walk. A stride of 64 represents a coordinate pair injectively on every tested window, including neighbor checks. The largest word count is $3^{17}$ before filtering. At $W=18$ the calculated data are

| model | $e$ | states | transitions | first certified iterate |
|---|---:|---:|---:|---:|
|corner|625/1000|23,233,338|62,329,366|29|
|stick|500/1000|11,616,669|31,164,683|28|

Write $e=a/d,\ H=4d,\ Q=H-a$. For the corner coefficients, use $B=d+(1-m)a$. For stick, $B=d+(1-2m)a$ with $m=0,1$ and $k=0$. The integer entry numerator and common denominator are
\[
 B Q^{2+k}H^{1-k},\qquad H^2Q^2,\qquad -2\le k\le1.
\]
The lower endpoint for $k$ follows from the geometry: at a horizontal source only one charge can arise at the source and at most two at targets, with a compensating HV indicator if a source charge occurs. At a vertical source at most two charges arise. Each exponent is also checked by assertion. Since $d\le10000$ the denominator and each numerator are at most $40000^4<2^{62}$. At most three products with unsigned 64-bit vector entries plus the rounding offset fit in the unsigned 128-bit accumulator. The range of each new coordinate is checked before narrowing.

Start at $v_0=2^{41}{\bf1}$ and compute $v_{j+1}=\lceil Mv_j\rceil$ componentwise. At the listed iterate the number of **positive** new coordinates greater than or equal to their predecessors is zero. The maximum has not dropped below the initial scale. For $v=v_{j-1}$ this gives $Mv\le\lambda v$ for some $\lambda<1$, including $Mv=0$ at every zero coordinate. Since $M^{j-1}v_0\le v$, all subsequent powers acting on $v_0$ are bounded by $\lambda^t v$. Thus the spectral radius is below one even if $v$ has zero components.

The two matrices have a fixed finite graph and continuous weights near the tested values. Contraction therefore persists on a right neighborhood. Coupling extra arrows by a common uniform random variable gives monotone reachability. This proves the strict lower bounds. They do not separate the two thresholds.

See the [independent finite-path audit](../review/review.md) for a separate implementation of the geometry through length 12 and exact small-event probabilities through length 9. The finite family of local checks is supplementary to the all-length argument.
