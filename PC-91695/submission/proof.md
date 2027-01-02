# Translated Reed–Muller branches at finite error rates

## Theorem and scope

Let the fifteen independent phase-error rates be a permutation of `(q,p,...,p)` with `0 <= q <= p < 1/2` and `p > 0`. Consider the standard fifteen-input Reed–Muller (RM) map, preceded by an arbitrary fixed pattern of input Z gates, followed optionally by output Z, and averaged uniformly over permutations of the inputs. Every branch with nonzero translated syndrome has strictly greater conditional T-state infidelity than ordinary RM. The zero-syndrome output-flipped branch is also strictly worse. This remains true for any mixture of the worse branches, even when their acceptance probabilities differ.

Consequently, for every `0 < δ <= 1/7` and every finite `r >= 1`, RM minimizes the worst-case ratio in the family of arbitrary random mixtures of input-permuted, input-Z-translated and output-Z-flipped copies of this RM map. An unmixed, unshifted RM map attains equality. Any mixture giving positive weight to a nonzero-syndrome or output-flipped branch has strictly larger worst-case ratio. This is a partial result for PC-91695, whose allowed protocols include arbitrary finite adaptive stabilizer operations. In particular, this family is not claimed to contain all stabilizer branches. Yang already proves a different broad result for zero-syndrome triorthogonal maps.

## Exact branch calculation

Label the inputs by the nonzero elements of `F_2^4`. The syndrome is the XOR of labels at faulty sites. A fixed input-Z pattern translates the accepted syndrome, and its parity together with an optional output Z decides whether odd or even physical fault parity is harmful. Define `c_s(w)` as the number of weight-`w` fault patterns of syndrome `s`. Enumerating all 32768 patterns gives

```
c_0 = [1,0,0,35,105,168,280,435,435,280,168,105,35,0,0,1]
c_1 = [0,1,7,28,84,189,315,400,400,315,189,84,28,7,1,0].
```

All fifteen nonzero syndromes have spectrum `c_1`. This also follows from the transitive action of `GL(4,2)` on nonzero labels.

Put `t=p/(1-p)` and `l=q(1-p)/(p(1-q))`, so `0<t<1` and `0<=l<=1`. Omitting the common positive factor `(1-q)(1-p)^14/15`, define

```
A_s(t,l) = sum_w c_s(w) t^w (15-w+w*l)
O_s(t,l) = sum_{w odd} c_s(w) t^w (15-w+w*l).
```

These are acceptance and accepted odd-error masses after averaging the exceptional site's position. The branch conditional errors are `O_0/A_0`, `O_1/A_1`, and `(A_1-O_1)/A_1`. All denominators are positive. Write

```
D_odd  = O_1 A_0 - O_0 A_1
D_even = (A_1-O_1) A_0 - O_0 A_1.
```

The following polynomial identities are verified by `check.py` using exact integers. Let

```
U = t^4 + 6t^2 + 1
V = t^8 + 28t^6 + 70t^4 + 28t^2 + 1
P = 2(35t^12 + 546t^10 + 2145t^8 + 2860t^6
      + 1365t^4 + 210t^2 + 7)
Q = 14t^16 + 420t^14 + 2730t^12 + 5720t^10
      + 4290t^8 + 1092t^6 + 70t^4
R = t^6 + 35t^4 + 63t^2 + 13
S = 13t^8 + 63t^6 + 35t^4 + t^2.
```

Then

```
D_odd  = 15t(1-t^2)^6 [ (1-l)P + l*15(1-t^2)(1+t^2)UV + l(1-l)Q ]
D_even = 105t^2(1-t^2)^6(1+t^2)U
         * [ (1-l)R + l*15(1-t^2)(1+t^2)U + l(1-l)S ].
```

Every displayed factor is nonnegative in the domain, and both bracketed expressions are strictly positive. Thus both differences are positive. Similarly, `A_0-2O_0` is affine in `l`. At `l=0` it is

```
15(1-t)^6(7t^6 + 14t^5 + 35t^4 + 28t^3 + 21t^2 + 6t + 1),
```

and at `l=1` it is

```
15(1-t)^7(t^8 + 7t^7 + 28t^6 + 49t^5 + 70t^4
             + 49t^3 + 28t^2 + 7t + 1).
```

Both are positive. Thus the zero-syndrome output flip is strictly worse as well. Conditional infidelity of a probabilistic mixture is the acceptance-weighted average of the component infidelities, even when branch acceptance is arbitrarily small.

## From symmetrized branches to worst-case loss

For any allowed, possibly unsymmetrized mixture, average its joint acceptance and joint error over the fifteen placements of `q` in the batch `(q,p,...,p)`. For each component, this produces exactly the symmetrized masses above, regardless of its prior input permutation. The ratio of the averaged masses is an acceptance-weighted average of that mixture's conditional errors on those fifteen batches. Therefore at least one batch has error at least the averaged ratio. If a worse branch has positive mixture weight, it has positive acceptance on these full-rank inputs and the averaged ratio is strictly above RM.

Choose `p=δ` and `q=δ/r`. All fifteen batches obey the promise and have the same `p_min=q`. Yang's Eq. (S75) states that for `δ<=1/7` the unshifted RM worst-case loss is attained at this batch. The averaged-ratio comparison therefore proves the theorem. This argument neither requires the original mixture to be symmetrized nor imposes a lower acceptance floor.

## A sufficient exclusion test for general branches

For a nonzero arbitrary postselected map averaged over input permutations, let `a_w` and `b_w` denote the average joint acceptance probability and accepted infidelity over fault masks of weight `w`, and set `M=max_w a_w>0`. These are nonnegative and `b_w<=a_w`. Denote the RM conditional error at the all-`p` batch by `E_RM(p)`. For any `w` in `0,...,14`, if

```
b_w / M > E_RM(p) / [binom(14,w) p^w (1-p)^(15-w)],
```

then the branch has greater conditional error than RM at every `(q,p,...,p)`, `0<=q<=p`, at `p=1/100`. Indeed, weight-`w` faults on the fourteen `p` sites and no fault on the `q` site contribute at least `b_w binom(14,w) p^w (1-p)^(15-w)` to the joint error. The acceptance is at most `M`, and the RM error is maximized over this interval at `q=p`. The latter follows from the endpoint cross product checked in `baseline.py`. This condition is sufficient, and no claim is made that all non-RM stabilizer branches satisfy it. At `p=1/100`, the thresholds for `w=0,1,2,3` are approximately `0.00004195957608`, `0.0002967141451`, `0.004519184672`, and `0.1118498206`. The exact fractions are in the full check output.

A mixture of branches satisfying the test retains the comparison by acceptance weighting. The test may be applied to arbitrary stabilizer branches and does not require clean acceptance, but it is not a classification of such branches.

## Sources and reproducibility

- S. Yang, *Distilling Magic States from Heterogeneous Inputs*, Appendix S2 and Eqs. (S73)–(S75), including the separate triorthogonal result. https://arxiv.org/abs/2612.45627
- J. Gao, X. Yuan and Y. Yao, *Tight Bounds for Magic T-State Preparation*, Theorem 3 and Supplement XIV. Their cubic classification is part of the problem's stated prior work and is not used to establish the theorem above. https://arxiv.org/abs/2612.10263
- PC-91695 proposal and exact problem statement. https://github.com/OpenRSI-Foundation/physics-commons/issues/16489

`check.py` requires Python 3 and SymPy. Its exact polynomial identities are the certificate for the full parameter range. `baseline.py` uses the Python standard library only and independently checks the one-percent endpoint expressions and threshold fractions. The two programs generate their own count data and need no external input. See the README for commands and `check_output.txt` for the complete recorded output.

## Comparison with #18640 and #18655 and a larger uniform small-cap interval

Qian's independently submitted [#18640](https://github.com/OpenRSI-Foundation/physics-commons/issues/18640) gives an exact reduction of the unrestricted minimax question to finitely many permutation-averaged pure stabilizer Choi branches on the single batch `(δ/r,δ,...,δ)`, and derives the all-protocol sufficient cap `2^-64`. The reduction gives a quadratic sign test for each branch, but does not enumerate the family at `δ=1/100`. Our translated-syndrome identities above apply on the much larger interval `δ<=1/7`, but only to mixtures of the specified RM branches. Denis Titov's [#18655](https://github.com/OpenRSI-Foundation/physics-commons/issues/18655) obtains the same single-batch criterion and reports a one-percent certificate for accepted branches whose surviving contraction paths have fixed-mark support dimension at most four or satisfy its short marked-Pauli criterion, including mixtures and adaptive protocols with such a refinement. Its 5,301,093,920-case enumeration and special dimension-five example are reported by that submission and have not been rerun here. It also proves, using the classification, an all-protocol cap on **odds** `δ/(1-δ)<=2^-55`, equivalent to the **probability** cap `δ<=1/(2^55+1)`. It derives the first-acceptance bound `j<=7`, which we use below. The translated-RM result above covers every cap through `1/7` for our narrower specified family. Neither result resolves the unrestricted one-percent problem. The following combines Titov's bound with our overlap estimate and strengthens the uniform cap under the classification used in the problem statement.

**Claim.** Assuming the cubic branch classification and the 14-input exclusion stated in PC-91695, standard RM is minimax among all finite adaptive stabilizer protocols in the problem for every `0<δ<=2^-50` and every finite `r>=1`. No success-probability floor is assumed. More precisely, the proof applies whenever `δ<=1/(1+48*2^48*c^16)`, with `c=cos^2(π/8)`. The simpler cap is four times our previous `2^-52`, and exceeds Titov’s probability cap by the factor `(2^55+1)/2^50`.

Write `c=cos^2(π/8)=(1+1/√2)/2`. We first prove that the squared overlap of an arbitrary pure `n`-qubit stabilizer state with any product of the magic states `|T>`, `Z|T>` and their complex conjugates is at most `c^n`. Induct on `n`. Every one-qubit stabilizer marginal is pure or maximally mixed. In the pure case the state factors, and its first-site overlap is at most `c`. In the mixed case, measure the first qubit in the X basis. Its two equiprobable conditional states are pure stabilizer states. Each magic factor has X-basis amplitude magnitudes `cos(π/8)` and `sin(π/8)`. The triangle inequality and induction bound the overlap amplitude by

```
( cos(π/8) + sin(π/8) ) / sqrt(2) * c^((n-1)/2) = c^(n/2).
```

This also covers conjugate and flipped magic factors. For a normalized 16-qubit stabilizer Choi vector, let `b_S` be its squared overlap with the product state obtained from input pattern `S` and the bad output state. The Pauli expansion gives `2^24 b_S` in `Z[√2]`. Its Galois conjugate replaces each transverse magic-state expectation by its negative and is therefore another physical 16-qubit stabilizer/product overlap, `b'_S`. If `b_S>0`, the algebraic norm is a positive integer, so `b_S b'_S >= 2^-48`. The overlap bound gives the sharper floor `b_S >= 2^-48/c^16`. As a simpler relaxation, by `c<7/8`,

```
b'_S <= c^16 < (7/8)^16 < 1/8,   hence   b_S > 2^-45.
```

Now take a nonzero refined branch, normalized to unit Hilbert–Schmidt Choi norm. Let `a_S` and `b_S` be its acceptance and bad-output masses, and let `j` and `k` be their first nonzero weights. The input magic patterns form an orthonormal basis, so `sum_S a_S=1`. Following #18655, `j<=7`. Indeed, any input with pure single-site stabilizer marginal factors from the Choi state and has nonzero overlap with its clean magic input, so fix all such sites clean. Each remaining input marginal is maximally mixed. In the normalized distribution of accepting sign patterns on those remaining sites, each sign is therefore one with probability `1/2`. If there are `m` remaining sites, the mean weight is `m/2<=15/2`, so some nonzero accepting pattern has integer weight at most seven. A harmful pattern has weight `k<=14`. To see this, contract the Choi vector with the bad output. This contraction cannot vanish, since a single-qubit stabilizer marginal is either maximally mixed or a pure stabilizer state. If weight 15 were the only harmful pattern, the nonzero contraction would be a product of 15 magic states. However the kernel of the two-bit restriction map from the 16-dimensional stabilizer group to the output Pauli group contains at least 14 independent stabilizers. These act trivially on the output and stabilize the contraction. A magic product is not an eigenvector of any nonidentity Pauli, a contradiction.

For `k>j`, prefix a minimum accepting pattern. Its clean acceptance is positive and its error order is at least `k-j`. The stated 14-input exclusion rules out order four or greater, since replacing one input by the maximally mixed state produces a 14-input protocol with positive clean acceptance and cubic suppression. At order three, the stated classification gives an RM error rule. If `j>0`, an RM harmful triple through a prefixed site maps back to an original harmful pattern of weight at most `j+1`, a contradiction. Thus every non-RM branch satisfies `k-j<=2`. The classified `j=0`, order-three branches have the RM error rule. These conclusions are used with exactly the finite-protocol and postselection assumptions in the problem statement.

Set `z=δ/(1-δ)`, `x=(δ/r)/(1-δ/r)`, `t=x/z`, and `f_w=(15-w+w t)/15`. At the symmetrized batch the common probability factor cancels, and

```
A = sum_w A_w z^w f_w,     B = sum_w B_w z^w f_w,
```

where `A_w=sum_|S|=w a_S` and `B_w=sum_|S|=w b_S`. For `j<k`, `k-j<=2` and `j<=7`, monotonicity of `f_w` gives `A<=z^j f_j`, and `B >= (2^-48/c^16) z^k f_k`. Also `f_k/f_j >= (15-k)/(15-j) >= 3/4`. If `k<=j`, the same comparison gives an even larger lower bound. Thus every lower-order branch satisfies

```
B/A >= (3*2^-48/(4*c^16)) z^2.
```

This holds for all finite `r`, including arbitrarily small `t>0`, without a lower bound on branch acceptance. RM has denominator at least one in odds coordinates and odd enumerator `35z^3+168z^5+435z^7+280z^9+105z^11+z^15`. For `z<=1/99`, its error is less than `36z^3`. Whenever `z<=1/(48*2^48*c^16)`, `36z <= 3*2^-48/(4*c^16)`, so each lower-order branch is strictly worse at the symmetrized batch because the RM upper bound is strict. This odds inequality is equivalent to the exact probability bound in the claim. The check uses `c<427/500`, proves the required rational inequality, and thereby includes `δ<=2^-50`. Every classified order-three branch has the RM rule. The conditional error of any finite mixture is the acceptance-weighted average of its branches. As in #18640, finite-loss protocols have zero bad mass on clean input in each positive-weight branch, and symmetrizing over input permutations cannot increase worst-case loss. Yang's worst-batch result then establishes the claim. Refining adaptive measurements, discards and classical choices into pure Choi branches keeps arbitrary postselection and does not impose a uniform acceptance floor.

`small_cap_check.py` independently enumerates the RM odd counts and checks the rational inequalities, including the factor `3/4`, the rational upper bound on `c`, and the probability cap `2^-50`. Its output is in `small_cap_output.txt`. These checks do not verify the cited cubic classification or replace the proof above.
