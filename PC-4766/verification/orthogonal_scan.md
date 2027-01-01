# A distribution-free floor for the hard-count look-elsewhere probability

For a unit axis $w$, count a hit at $u$ if $|u\cdot w|\ge4/5$. The two caps together have area fraction $1/5$. This corresponds to $\arccos(4/5)$, customarily rounded to $36.87^\circ$. The literal rounded threshold gives slightly larger caps. The lower bound also holds at that slightly larger angle by inclusion.

For $n=64$ and threshold $k=19$, the fixed-axis isotropic binomial probability is 0.04206626075649. Section 3.5 of [Riley & Strigari](https://arxiv.org/abs/2001.11564) reports a sum of membership probabilities of 19.75 and illustrates it with the integer binomial tail at 19. This calculation concerns **integer counts** for the direction-search statistic below. A sum of measurement probabilities is a different statistic.

## Proposition

Suppose the $W_i$ are independent axes with any common probability law on the projective sphere. The law can include an arbitrarily anisotropic common survey selection. Write

$$
S=\max_u\sum_{i=1}^n 1\{|u\cdot W_i|\ge 4/5\}.
$$

Then $\Pr(S\ge k)\ge\Pr(\max(C_1,C_2,C_3)\ge k)$ for a multinomial vector with $n$ trials and cell probabilities $(1/5,1/5,1/5,2/5)$.

To see this, consider a uniformly rotated orthogonal frame of three candidate axes. The three double caps are disjoint since $2(4/5)^2>1$. Averaging over rotation gives expected covered probability $3/5$ for *every* common input law, by first fixing one input axis. Some deterministic frame therefore has covered probability $s\ge 3/5$. This frame depends on the population law and can be chosen independently of the observed sample.

For fixed $s$, the chance that all three counts stay below $k$ is maximized when the three probabilities are equal. Indeed, fix the total $m$ in a pair of cells and condition on the outside cells. The first count of the pair has the binomial law with success probability $p$ equal to the fraction of the pair mass in that cell. The allowed interval is $[m-k+1,k-1]$ intersected with $[0,m]$. It is empty, the full range, or $[a,m-a]$ with $a>0$. In the third case the derivative of its probability is

$$
m {m-1\choose a-1}
\left[p^{a-1}(1-p)^{m-a}-p^{m-a}(1-p)^{a-1}\right].
$$

It is nonnegative below $1/2$ and nonpositive above. Equalizing the two cells therefore maximizes this conditional probability and leaves the conditioning distribution unchanged. Repeatedly averaging the largest and smallest of the three probabilities converges to equality, and the probability is a continuous polynomial. Finally, in the equalized frame, independently thin each hit with factor $(3/5)/s$. Thinning can only decrease the maximum. The scan includes this frame, giving the result.

For 64 axes the lower probabilities are 0.12535053 at 19 and 0.06632875 at 20. These answer the global-tail question **at those specified thresholds**. An observed maximum exceeding 20 needs separate calibration at its actual value. The argument assumes a common distribution of independent axes and does not by itself handle common progenitors, fixed nonidentical survey strata, or uncertain membership weights. It also leaves a genuinely independent fixed-direction validation test available.

Run `python3 -B verification/orthogonal_scan.py` from the study root. Exact integer enumeration and a separate absorbing-state recursion, with equal-probability colours for the three cells and two outside colours, must agree at each threshold. [Complete output](orthogonal_scan.jsonl).
