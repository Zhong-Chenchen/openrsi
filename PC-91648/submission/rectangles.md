# Rectangular roots and a scalar reduction for three rows

Use the exponential vertex model of [the main argument](solution.md). Width and height count steps, so a rectangle of height two has three rows of vertices.

## A square computation contains all smaller rectangular roots

For any $1\le w,h\le n$, consider a completed ideal in the square of side $n$ whose uncompleted vertices form the top-right translate of the full $w$-by-$h$ rectangle. Only its lower-left vertex is enabled. The exponential clock rule on this remainder is exactly that of the fresh rectangle. Predecessors outside the rectangle have already completed and can never be the last predecessor when an internal one exists. Equivalently the recurrence only asks which of the remaining predecessors have completed. No probability of reaching this particular ideal is included.

Fire the unique initial vertex and prescribe the east step. Both east and north successors were newly unlocked, and the east successor is the bottommost mark. At the resulting shape read the two boundary entries from [the layered recurrence](layers.md). The first is the outward lower bound for the east-first corner. The second is an upper bound for every east-first path forced to deviate later. No averaging or extra rounding is needed at the initial vertex, which had only one clock. Subsequent steps stay within the same translated rectangle. A surviving boundary mark is again bottommost, and the special first-step exclusion in the square code only occurs at zero area, which no subsequent state can reach.

In top-to-bottom row order, the shape after this initial firing has $h$ rows of length $n-w$, then one of length $n-w+1$, then $n-h$ full rows of length $n+1$. Its area is $(n+1)^2-(w+1)(h+1)+1$. The routine `read_rectangles` in [layered.cpp](../layered.cpp) constructs that mask directly, queries the same layer, and checks that exactly two marks exist. Interchanging $w,h$ handles all north-first paths. The two corner probabilities in the original rectangle agree by rotating the environment through $\pi$ and reversing the path order. Consequently, with the four integer numerators in the output, the simultaneous test is
$$
\max(L_E,L_N)>\max(U_E,U_N).
$$
For $w=h=1$ both noncorner classes are empty and their upper bounds are zero. A path with a particular first step has its original unconditional probability here, because the marked recursion prescribes that step rather than conditioning on a random geodesic's choice.

## A three-row comparison using only corner probabilities

Let $P_r$ denote the corner probability on the $r$-by-$2$ rectangle and $q_t=\binom{2t}{t}4^{-t}$. Define $P_0=1$. Every path takes the form
$$
E^a N E^b N E^c,\qquad a+b+c=r.
$$
If $a=0$, the path is the north-first corner for $b=0$. If $b>0$, interchange axes in [the strip comparison](strip.md), with strip parameters $m=2,n=r,s=b$, to give strict inferiority. Reversing the path after a half-turn handles $c=0$.

For $a,c>0$ we have the general estimate
$$
p(E^a N E^b N E^c)\le \min(q_a P_{r-a}, q_c P_{r-c}). \tag{R1}
$$
Indeed optimality requires the initial segment to $(a,1)$ to be optimal inside the $a$-by-one rectangle. Its probability is $q_a$ by [the two-column law](two-column.md). This event is independent of optimality of the suffix **from $(a,0)$**, including both north steps. The prefix comparisons cancel the common endpoint $(a,1)$; for the competing crossings at positions $i<a$, their differences involve only the bottom weights at positions $1,\ldots,a$ and middle weights at $0,\ldots,a-1$. The suffix comparisons cancel $(a,0)$ and use only bottom weights strictly to its right and upper weights at horizontal indices at least $a$. Thus the compared random variables are disjoint. The suffix is either a corner or a path from the preceding $a=0$ case. Its probability is at most $P_{r-a}$. This gives the first estimate, and rotation and reversal give the second.

In particular the following **scalar sufficient condition** handles every noncorner path on that rectangle, with no induction on a conjecture about shorter rectangles:
$$
 P_r>\max_{1\le t\le \lfloor r/2\rfloor} q_t P_{r-t}. \tag{R2}
$$
Use $t=\min(a,c)$ in (R1). The maximum of an empty set of nonnegative bounds is taken to be zero here. The scalar right-hand side bounds the paths with $a,c>0$ only; the two edge classes have their own strict proof.

## Computing the scalar sequence by three clocks

Measure time from completion of the origin. For the north-first corner, let $x$ be the independent waiting time of the initial middle vertex. The bottom row advances at rate one from time zero, while the middle row clock for this first vertex runs. At time $x$ the count $k$ of bottom completions, stopped at $r$, has probabilities $2^{-k-1}$ for $0\le k<r$ and $2^{-r}$ at $k=r$. This follows by successive fair exponential races.

After $x$, write $(a,b,c)$ for the remaining numbers of bottom, middle and top **clock firings** required. Start from $(r-k,r,r)$. For the top row we require completion of vertices at horizontal coordinates $0,\ldots,r-1$. For the other two rows we count the still-needed completions among $1,\ldots,r$. The terminal top vertex has no bearing on which path wins. Each successful top firing must find the middle vertex one column ahead already complete. This is exactly the condition for the next top vertex to have the current top vertex as its maximum-time parent. A first failure leaves the prescribed corner with zero chance.

For $0\le a\le b\le c$ the bottom clock runs when $a>0$, the middle when $b>a$, and the top always when $c>0$ and the corner is still alive. The top firing is fatal when $c=b$. By memorylessness, the survival probability $f$ therefore obeys $f(0,0,0)=1$ and, for $c>0$,
$$
f(a,b,c)=\frac{
 \mathbf 1_{a>0} f(a-1,b,c)
 +\mathbf 1_{b>a} f(a,b-1,c)
 +\mathbf 1_{c>b} f(a,b,c-1)}
 {1+\mathbf 1_{a>0}+\mathbf 1_{b>a}}. \tag{R3}
$$
Terms with a false indicator are omitted. Even when fatal, the top clock is counted in the denominator. Finally, $p_0=f(0,r,r)$ and $p_j=(p_{j-1}+f(j,r,r))/2$ for $1\le j\le r$ give $P_r=p_r$ by the geometric weights above.

[thin.cpp](../thin.cpp) sweeps $c$, then $b$, then $a$, all increasing. At a fixed pair $(b,a)$ it reuses the preceding $c$ layer's value before overwriting it. This takes quadratic space and cubic work for all lengths up to a prescribed maximum. Both directions of (R3) and each geometric average are rounded outwards using integer units $2^{-58}$. At most three terms and two rounding units are added in 64 bits. The upper bound for $q_j$ uses $q_j=q_{j-1}(2j-1)/(2j)$, with upward division. All products with $q_j$ and the ratio updates use unsigned 128-bit arithmetic: the former are at most $2^{116}$ and the latter less than $2^{72}$ in the supported range. Upper bounds never exceed one. Only the lower corner bound and the upper scalar product enter the comparison.

[thin_check.py](../thin_check.py) checks the cuts with binomial coefficients and a single upward rounding for each $q_j$. For the small cases it also reruns full fixed paths as exact rational growth sums with an independently written column representation. The [three-row theorem](three-row-theorem.md) proves (R2) for every length by a separate integral formula. Its finite part needs only the first 64 lengths.

## Recorded results

* The [embedded-root table](../results/rectangles17.txt) passes in all 153 cases up to exchange of axes, covering 289 ordered positive side pairs. The smallest numerator gap is 21,993 at $(17,17)$ in units of $2^{-31}$. All 17 diagonal rows agree with the earlier square runs. An independent exact computation in both orientations checks the 58 rectangles with $w+h\le14$ or $\min(w,h)\le2$ within this table. When $w+h\le9$ it also checks every fixed path by a forward calculation. See [rectangle_check.py](../rectangle_check.py) and [its output](../results/rectangle-exact-full.txt).
* All comparisons (R2) pass for $1\le r\le4096$. The [three-row output](../results/thin-full.txt) has 4,096 rows. Its last lower and upper corner numerators are 57,718,536,944,928 and 57,718,536,944,942, respectively, with interior-path upper numerator 28,866,286,219,374. The denominator here is $2^{58}$. The [independent check](../results/thin-verify-full.txt) tests all 4,194,304 cuts and uses exact forward path probabilities through $r=32$. The three-row calculation extends the previous table at 4,079 additional lengths, giving 4,232 different rectangles in total up to exchange of axes. Only the square cases directly extend the square conjecture.

The integer comparisons certify strict separation in these finite ranges. A second large-scale evaluation of the same layered recurrence is a replay. The separate exact algorithms cover the smaller ranges stated above.
