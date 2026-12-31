# First two conditional moments without simulation

The uniform conditional law and collision statistic $Q$ are specified in [the main analysis](solution.md). Its 499 held-out draws resolve a corrected randomization tail down to $1/500$. We derive a separate calculation of the mean and variance, retaining competition among types for the same slots. It applies to the fixed observed totals and discovery times and any fixed partition of positions into blocks.

## A reverse sweep

Read positions from last to first. A repeat site contributes one free slot to its block. At a discovery site in block $b$, the current type has total $n$ and must take $r=n-1$ of the $m$ free slots uniformly. Here $m$ is deterministic and the counts $N_i$ of free slots per block are random. Let $K_i$ be the numbers taken, $L_i=N_i-K_i$, and $T$ the sum of the selected types' collision fractions already processed. Upon processing a new type add $cU$ to $T$, where
$$
U=\sum_i (K_i)_2+2K_b,\qquad
c=\frac{\mathbf{1}_{10\le n\le100}}{n(n-1)}
$$
for $n\ge2$. Singletons pass without changing the state. The term $2K_b$ accounts for pairs involving the fixed discovery. Parenthesized subscripts are falling factorials. For a multi-index $\alpha$ use $(N)_\alpha=\prod_i (N_i)_{\alpha_i}$.

For $p=|\alpha|$, $q=|\beta|$,
$$
E[(L)_\alpha(K)_\beta\mid N,T]
 = a_{pq}(N)_{\alpha+\beta},
\qquad
a_{pq}=\frac{(m-r)_p(r)_q}{(m)_{p+q}}.
$$
Set $a_{pq}=0$ when $p>m-r$ or $q>r$. Conditional on the past, any given ordered set of $p+q$ distinct free slots has this probability of the specified split. Counting the possible ordered sets within each block proves the formula, including when a block contributes both retained and taken slots.

## Closed recurrences

Write $F_\alpha=E[(N)_\alpha]$ and $G_\alpha=E[T(N)_\alpha]$. Keep $F$ on single blocks through order four and on two distinct blocks with orders $(1,1),(2,1),(1,2),(2,2)$. Keep $G$ on one block up to order two including order zero. Also store $E[T^2]$. All start at zero except $F_0=1$. For a new free slot in block $j$ apply the identity $(x+1)_k=(x)_k+k(x)_{k-1}$ to the corresponding moments.

At a discovery,
$$
F'_\alpha=a_{p0}F_\alpha,\qquad
G'_\alpha=a_{p0}G_\alpha+c\left(a_{p2}\sum_i F_{\alpha+2e_i}+2a_{p1}F_{\alpha+e_b}\right).
$$
For the square update use $E[(T+cU)^2]=E[T^2]+2cE[TU]+c^2 E[U^2]$, where
$$
E[TU]=a_{02}\sum_i G_{2e_i}+2a_{01}G_{e_b},
$$
$$
\begin{aligned}
E[U^2]={}&a_{04}\sum_{i,j}F_{2e_i+2e_j}
+4a_{03}\sum_i F_{3e_i}+2a_{02}\sum_i F_{2e_i}\\
&+4a_{03}\sum_i F_{2e_i+e_b}+12a_{02}F_{2e_b}+4a_{01}F_{e_b}.
\end{aligned}
$$
The diagonal corrections use $(x)_2^2=(x)_4+4(x)_3+2(x)_2$ and $x(x)_2=(x)_3+2(x)_2$. All right-hand sides use pre-draw values. Finally $Q=T/W$ for the fixed number $W$ of selected types. This accounts for correlations between type scores through the mixed moments. The moment state has $O(B^2)$ storage for $B$ blocks, with $O(B)$ work per added slot and $O(B^2)$ per discovery. The input sequence itself is stored separately.

## Held-out results

For a positive difference between the observed $q$ and the conditional mean $\mu$, let $z=(q-\mu)/\sigma$. The one-sided bound $P(Q\ge q)\le 1/(1+z^2)$ follows by applying Markov's inequality to $(Q-\mu+\sigma/z)^2$. No normal approximation or independence between words is needed.

| Held-out e-book | Conditional mean | Conditional SD | Observed difference in SDs | One-sided moment bound |
|---|---:|---:|---:|---:|
| 98 | 0.052874 | 0.000590 | 86.96 | 0.00013223 |
| 174 | 0.052727 | 0.000729 | 39.97 | 0.00062567 |
| 35 | 0.053850 | 0.001087 | 38.77 | 0.00066494 |
| 11 | 0.055428 | 0.001085 | 45.91 | 0.00047420 |
| 18 | 0.051350 | 0.000467 | 90.86 | 0.00012112 |
| 4938 | 0.056032 | 0.000576 | 68.80 | 0.00021124 |

The last column is the numerical evaluation of an upper bound, rounded upward to eight decimals. It differs from the corrected draw-based p-values. The recurrence is analytic. The full-text evaluation uses double precision. On the six held-out works the simulated-to-analytic variance ratios range from 0.884 to 1.122, and the simulation means differ from the analytic means by at most 1.18 simulation standard errors. A separate rational enumeration groups all canonical three-type sequences of lengths 5 through 10 by counts and first sites, with three block and frequency specifications. Across 3,410 nonempty groups and specifications, including 1,585 with nonconstant scores, the maximum absolute error in mean or variance is $2.23\times 10^{-16}$ or less. The checks test the formulas and implementation on those finite examples. The holdout design, source limitations and retrospective choices in the main analysis apply here too.

See [analytic output](../results/conditional_moments.txt), [full-precision values](../results/conditional_moments.json) and [exhaustive checks](../results/check_moments.txt).
