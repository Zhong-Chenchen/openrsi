# Can adding a constant at each H site account for the reversal?

The last readout of a mean-pooled graph network has a direct mechanistic control. Add the same scalar to every H site before averaging over sites. The per-atom prediction changes by that scalar times $Z$, the fraction of atoms that are H. This experiment tests the resulting law for observable crystal predictions. Atom-level DFT energies play no role. [Analysis plan](fraction-plan.md) · [Earlier fixed-size work using target labels for calibration](prior-audit.md)

For the recovered 13,863 H-containing structures, $Z$ has 278 distinct values, mean 0.4371868022 and population SD 0.1964605359. Counts at $3/5,1/4,2/3,1/3,1/2$ are respectively 2557, 2056, 1751, 1132, 949. Thirty-five structures have $Z=1$. We use the explicit species arrays, including cells with discrepant metadata site counts. Historical comparisons require the same marginal distribution of $Z$ in the historical runs. This is stronger than matching the test count alone. [Empirical frequencies](../results/h_fractions.json) · [Structure-only calculation](../scripts/h_fractions.py)

## Two questions

Let $X_b=f_b-Y$ be the residual of a randomly selected b-scale fit on a uniformly drawn target structure, and $A_b=E|X_b|$. Take $d=Ef_b-Ef_a$ on the unlabelled population, as in the common-shift test. Evaluate the fixed rule $f_b-(d/EZ)Z$ over **all** ordered pairs, including identity tests. Its signed bias equals $EX_a$ because $Y$ has the same marginal at both scales. A common $d$ and $kZ$ with $k=d/EZ$ have equal mean effects and different MAE effects. For the second question, allow any $k$ and even an additional H-presence intercept $c$. If $f_b-f_a=c+kZ$ for all fit–crystal comparisons in a coupling, then $E|X_b-c-kZ|=A_a$. A lower bound strictly above $A_a$ rules out that mechanism, even if every unobserved match is chosen to favor it. Equivalently, by the triangle inequality any excess over $A_a$ bounds the residual mean absolute change unexplained by the hypothesized law.

## Exact gain envelopes from the marginal plots

For any $u\le v$ and $r\le s$ the inequality $|u-r|+|v-s|\le |u-s|+|v-r|$ follows since $|x-r|-|x-s|$ is nondecreasing in $x$. Swapping inversions gives the least absolute deviation under equal ordering and the greatest under reverse ordering. The proof applies to a rational weighted population by splitting its weights into equal small units. It extends to limits by continuity when first moments are finite. The calculation permits **every** assignment of Z to the residual histogram. Enforcing common per-run crystal identities could tighten it.

For $k\ge 0$ write the gain on one observation as

$$
 h(x,kz)=|x|-|x-kz|=-kz+2\min\{(x)_+,kz\}.
$$

This function is nondecreasing in $x$. Sort all bin lower endpoints with their known weights, placing unbounded unknowns first at $-\infty$. This gives rank-by-rank lower bounds on the ordered residuals. Sorting the upper endpoints, with unbounded unknowns last at $+\infty$, gives upper bounds. An unresolved in-window group may use the whole interval from the first unresolved lower edge to the last unresolved upper edge. The counting modes take unbounded mass equal to the inferred outside fraction. The 90% mode allows all mass beyond its guaranteed floor to be unbounded. Combine the lower rank bounds with descending $Z$ for the lower gain and the upper rank bounds with ascending $Z$ for the upper gain. For $k<0$ replace $X$ by $-X$ and $k$ by $-k$.

On either sign half-axis the resulting envelopes are concave in $|k|$. Their minima on a closed interval are at its ends. The maximum of the upper envelope occurs at a weighted median of $(x)_+/z$ with weights $p z$ over the common rank refinement, clipped to the interval. Indeed, the slope contribution of each cell changes from $p z$ to $-p z$ there. An upper unknown at $+\infty$ stays on the increasing branch. For the deployable rule take the interval of $d$ from the first-moment bounds divided by $EZ$. For the completely unrestricted slope it suffices to search $|k|\le2A_b^+/EZ$, since $E|X_b-kZ|\ge |k|EZ-A_b$. All operations after plot readout use rational arithmetic with reported bounds rounded outward. [Program](../scripts/fraction_bounds.py) · [Full ordered tests](../results/fraction_bounds.json)

| Historical move | Single-bin gain | Endpoint gain | 90% retention gain |
|---|---:|---:|---:|
| 1% → 33% | [−0.073302, 0.672990] | [−0.032455, 0.639534] | [−0.285944, 0.710182] |
| 1% → 100% | [−0.150282, 1.411789] | [−0.041789, 1.332244] | [−0.300597, 1.530508] |
| 33% → 100% | [0.072755, 1.088913] | [0.224724, 0.895119] | [−0.102589, 1.212189] |

Each entry is in eV/atom. The single-bin count calculation certifies a gain for the last pair. The first two gain intervals straddle zero. A straddling outer interval alone leaves the sign open. All three reversed comparisons worsen MAE for these three information models. All self-comparisons give exactly zero gain.

For the largest model this first calculation gives a lower bound on the MAE for **any** per-H shift of 0.231349 with the single-bin mask, and 0.311322 with the endpoint mask. The second value exceeds the raw 1% error even at 0.29292284. Its extra assumption concerns four double-width flat spans of the full histogram. The calculations use the same S19 tolerance as the common-shift analysis. [Readout of the plots](baseline.md) · [Primary assumptions](drift.md)
