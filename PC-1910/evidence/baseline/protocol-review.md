# Independent, outcome-blind review of analysis plan A

Review initiated 2026-12-29 17:02:29 UTC. Scope is static inspection of the protocol, task and source code listed below. All numerical examples here are algebraic counterexamples constructed for the review. No empirical performance, file contents from datasets, fitted outputs, other session records or independent execution of the analysis enter the review. Line numbers refer to the source read at 17:03:10 UTC. The scoring implementation was outside the inspected file set. The tests below are falsifiable requirements for checking it.

## 1. Support and changes in membership

Write s and l for the nested small and large prefixes, and h for a binary cutoff. The implemented species restriction and identical threshold imply d_l <= d_s, including infinity for an absent center. Consequently p_l <= p_s for every row. For a fixed formula f the exact common-support condition is

    min_i p_s(i) < h <= max_j p_l(j).

Proof. A low row at s stays low at l, and a high row at l was high at s. Thus existence of these two rows implies straddling at both sizes. Conversely straddling at both supplies these witnesses. They must be distinct. This proves the endpoint identity tested in coverage_sites.py:101–108. Equivalently, only LL, HL and HH rows occur, and a common formula has at least one LL and one HH. At h=1/2 compare integers 2*poor >= N. For quarter-bin scoring use min(3, floor(4*poor/N)) so 1 belongs to the final bin. Require nonincreasing bin indices and preserve every eligible record once per bin comparison.

For an outcome z at size t write D_t(S) for its high-minus-low pooled contrast on formulas S at the time-specific membership. Let S_s and S_l be the two binary supports and F their intersection. On F, denote the fixed-row contrast by K_t = mean_t(HH) - mean_t(LL). The following exact decomposition separates three changes and requires no unobserved counterfactual predictions.

    D_l(S_l) - D_s(S_s)
    = [D_l(S_l) - D_l(F)] + [D_s(F) - D_s(S_s)]
      + [K_l - K_s]
      + [mean_l(LL) - mean_l(LL union HL)]
      + [mean_s(HH) - mean_s(HH union HL)].

The first line on the right measures formula-support changes. The second is the change on persistent rows. The last two terms are membership changes on F. Empty F leaves this decomposition undefined. The unions remain valid if HL is empty. Repeat with equal-formula means by taking the within-formula expression first, then averaging. The pooled contrast may differ from every within-formula comparison owing to unequal multiplicities. For example, formula A has outcome 0 on one low and two high rows, and formula B has outcome 1 on two low and one high rows. Both within-formula differences equal zero. The pooled difference is -1/3. Bootstrap each whole formula jointly across the relevant bins, sizes and models. A singleton formula support yields a degenerate empirical bootstrap. Report its size explicitly.

## 2. Continuous cutoff diagnostic

At an arbitrary cutoff c the persistent low row i requires c > p_s(i), and the persistent high row j requires c <= p_l(j). The admissible interval is (p_s(i), p_l(j)] when nonempty. Its measure is w_ij = max(0, p_l(j) - p_s(i)). For a formula the plan's width-weighted contrast is

    sum_ij w_ij [z_t(j) - z_t(i)] / sum_ij w_ij.

This equals the integral of the unnormalized pair sum divided by the integral of the pair count. A direct check sorts the distinct rational endpoints 0, 1, p_s(i), p_l(i). For each consecutive interval (a,b] choose c=b and form persistent sets L,H. Add (b-a) times [|L| sum_H z - |H| sum_L z] and (b-a)|L||H| to two accumulators. Divide once within each formula with positive denominator. Average the eligible formula estimates equally. Use identical weights and eligible formulas at both sizes. Exact integer cross-products decide whether a width is positive. Eligibility is equivalent to max p_l > min p_s. It need not follow from nonzero dispersion at each size separately.

Counterexample to an alternative normalization. One formula has three rows with (p_s,p_l) = (0,0), (1,1/2), (1,1) and outcomes 0,0,1. For the first half of the cutoff range two pairs have mean contrast 1/2. For the second half one pair has contrast 1. Integrated pair sums and counts give 2/3. A uniform integral of the per-cutoff means gives 3/4. The interval verifier should return 2/3 for this example. Pair counts or widths cannot replace the task's crystal-counted primary results.

## 3. Composition control and an identifiable gap diagnostic

In learn.py:40–54 the advanced indexing broadcasts every fraction vector to each distinct center, with mass equal to its fraction. Thus in exact arithmetic the output for formula f is sum_z q_z g(e_z,q,0), where q denotes fractions. It depends only on the formula. A direct check for each size, seed and ensemble is the maximum within-formula prediction range. Evaluate the effect of any observed roundoff on strict hits close to the threshold. For the graph, coalescing exactly equal float32 rows within a crystal preserves a nonlinear sitewise mean in real arithmetic, with possible summation-order effects. Compare batched and individual inference and a few fully expanded means before attributing a discrepancy to geometry.

For tolerance tau > 0 a common constant b can satisfy all selected rows exactly when max y - min y < 2*tau. The open intervals (y_i-tau,y_i+tau) have a common point precisely under this strict inequality. The midpoint of the extremes witnesses feasibility. Thus sort each eligible formula's targets and find the largest window of span strictly below 2*tau. Targets 0 and 2*tau admit only one strict success. A pair of equal targets admits two. A median gives the smallest sum of absolute deviations. Pool integer maxima over formulas before dividing by the pooled row count for a crystal-weighted bound, and average per-formula fractions for an equal-formula bound. Optimize once on the union of the compared bins for a simultaneous composition ceiling. Separate per-bin optima can rely on incompatible constants. These are in-sample diagnostic oracles.

For any two same-formula rows i,j, simultaneous strict hits imply

    |(prediction_j - prediction_i) - (y_j - y_i)| < 2*tau.

This follows by the triangle inequality. If |y_j - y_i| >= 2*tau, double success certifies a correctly oriented, nonzero predicted separation, impossible for a common composition-only prediction. A composition output with numerical variation bounded by epsilon cannot double-hit if the gap reaches 2*tau + epsilon. Count qualifying pairs and distinct formulas separately. Correlated pairs do not provide independent observations. The gap discrepancy is invariant to formula-wide reference offsets of either predictions or labels. It provides an additional check when references vary between sources. Per-structure settings still matter.

A possible extension after locking predictions is to apply the same maximum-window proof to residuals r_i = y_i - prediction_i. This gives the best possible hit fraction under a common additive recalibration within each formula, with the median residual giving its exact MAE floor. For two rows the displayed gap condition becomes sufficient for existence of such a shift. It is only necessary for the actually reported predictions. Any such oracle must stay outside prediction, selection and primary scoring.

## 4. Isolation, implementation and reproducibility risks

* The holdout in structures.py:86–95 is defined by stoichiometry and multiplicity. coverage_sites.py:51–58 checks training/development versus test formula separation and row disjointness. Development formulas can recur in training, which can affect the calibration distribution. structures.py:114–118 uses the next rows after the requested survey size. Its smaller-prefix diagnostic differs from the fixed post-55k development block used in coverage_sites.py:52,76–79. Report the latter for the actual threshold. The same formula may occur in different tasks in different roles. A 4-species record can train the 5+ model. Lock all 4-species choices before that model's outcomes influence decisions.
* Raw source readers necessarily decode mixed geometry and energy records. The inspected model path extracts supervised targets only at training indices in fit_inputs.py:16–48. The 20k prediction uses the 20k prefix of a loaded 55k training target array. learn.py:91–118,130–155 shows the optimizer and predictions use the selected prefix, and fit_inputs.py:84–99 centers the ridge on the selected prefix. A strong intervention test in a clean scratch copy would mutate only disallowed targets after parsing, then require the same predictions, thresholds, split and descriptors for the affected task and size. Compare outputs independently of cache keys. A key including the full 55k target can change when later labels change. The fixed task-level alphabet uses the entire structure snapshot. Verify the training vocabulary equals the snapshot vocabulary for each prefix, or document input-vocabulary dependence and any unseen-center infinities. Missing training centers among development sites also warrant counts.
* A concrete resume hazard exists in learn.py:121–154 as inspected. The fingerprint is shared across all sizes and seeds within a given packed run. Exchanging the 20k and 55k archives for the same model/seed and using --resume would pass its digest check. Both prediction arrays have the same shape. The larger-prefix prediction would be labeled 20k. Likewise a copied seed can silently duplicate ensemble members. Include task, model kind, size and seed in the validated archive identity and verify inference from the corresponding stored weights. The counterexample concerns misplaced archives, with no claim of an actual swap. The training-label cache validates row indices on reuse, so a clean reconstruction from pinned raw sources is an independent check of its contents.
* The periodic image bound in graphs.py:13–27 is sufficient in exact arithmetic. For wrapped fractional coordinates a displacement of length at most R has fractional component bounded by R times the norm of the corresponding inverse-lattice column. The fractional-coordinate difference before the integer image shift lies strictly between -1 and 1. Hence the absolute integer shift is strictly below that bound plus one and at most its ceiling. A site at exactly 4 Å contributes zero by taper. Test invariance under atom permutation, wrapping, rigid motions, change of lattice basis and replication of a unit cell, paying attention to threshold margins. The projected distance is Euclidean within central species and infinite across them. On physical environments it is an extended pseudometric. Two equal-distance neighbors of the same species can subtend different angles with identical central radial sums. Poor coverage has meaning relative to this representation.
* graphs.py:68 and gnome_support.py:40–43 check ID uniqueness. Different IDs can encode the same structure. Record an independent duplicate audit on the matched rows and count potential equivalents without filtering by outcomes. Formula identity, ID identity, identical radial summaries and crystallographic equivalence answer distinct questions. Consistent DFT conventions require a separate source audit. A shared source functional string alone cannot establish all per-calculation settings.

## Inspection record

All shell commands used the task working directory PC-1910/. The following commands give the full static reading scope, ordered by tool batch. Times are UTC on 2026-12-29.

- 17:03:04, cat protocol.md, rg --files scripts, cat ../datasets/physics-commons-git/tasks/PC-001910/environment/task/task.md
- 17:03:10, nl -ba scripts/coverage_sites.py, nl -ba scripts/structures.py, nl -ba scripts/fit_inputs.py, nl -ba scripts/learn.py, nl -ba scripts/graphs.py
- 17:03:19, date -u +%Y-%m-%dT%H:%M:%SZ, rg -n "^(def |class |if __name__)" scripts/gnome_support.py
- 17:03:59–17:04:00, nl -ba scripts/gnome_support.py, date -u +%Y-%m-%dT%H:%M:%SZ

The report was written with a quoted shell heredoc to evidence/baseline/protocol-review.md. A UTC timestamp was appended with date -u. The requested own-session trace export command is python3 scripts/record_tools.py protocol_review.
Review sealed 2026-12-29T17:05:18Z.
