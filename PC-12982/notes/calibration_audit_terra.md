# Calibration thresholds under integer graph completions

Audit on 2026-12-30 in the PC-12982 directory, using the cached public inputs listed and hashed in inputs.tsv. This is a mathematical sensitivity analysis conditional on the graph and rounding assumptions below. A calibration error within a bound permits the witness, while the actual citywide calibration is not measured here.

The 99-city equal-weight regression uses an intercept, log population and log IBGE 2019 urbanized municipal area. The response in the graph examples is log citywide mean directed degree. Area is held at its published value throughout this note. Population is a regression covariate, a hypothetical graph vertex count, or both, as indicated. The observable W is the published sample mean rounded to two decimal places and U is the reported number of phone IDs. L and T denote, respectively, the number of sampled directed edges and the number of citywide directed edges.

The source describes a call from i to j as an outgoing contact and its sample-level Eq. (3) defines a sampled user's contacts with other sampled users in the same city. Appendix A says that records are for outgoing calls from one operator, the destination ID and operator are recorded, and the destination's location cannot be inferred directly from that incoming record. The published tables contain no user-level adjacency matrix or reconstruction code. Consequently this analysis additionally assumes one graph vertex per resident or ID as appropriate, a directed simple graph without loops, that U IDs identify U distinct city residents, and that L/U is the mean degree of the exact subgraph induced by those U vertices. The handling of inter-operator destinations, ID-to-person multiplicity, recipients' home locations and sample inducedness was not independently verified. A different data-generating definition need not satisfy these bounds. The preprint's main text and Appendix A give different 2013 dates for the month of calls. [Alencar et al. preprint](https://arxiv.org/abs/2503.00550)

## Integer and strong-connectivity assumptions

If W is obtained by nearest-hundredth rounding, the closed uncertainty interval admits integer counts

    ceil[U(W - .005)] <= L <= floor[U(W + .005)].

The code computes these endpoints using exact integer arithmetic. The closed interval includes both half-cent ties, so it is an outer convention if the original tie rule is unknown. The only city whose closed count interval differs under open endpoints or round-half-to-even is Cuiabá, code 5103403, with W = 4.87. Its upper count changes from 298428 to 298427. The corresponding primary threshold changes from approximately 1.01980916835835647 to approximately 1.019809229230548. The other population specifications are in the output.

For a given compatible L, N > U and a directed simple graph without loops,

    L <= T <= L + N(N-1) - U(U-1).

With strong connectivity, every outside vertex has at least one outgoing arc and there must be at least one arc from the sampled vertices to the outside. These are disjoint sets of arcs, so

    T >= max[N, L + N - U + 1].

This is a necessary bound even for a non-Hamiltonian strongly connected graph. A four-vertex bidirectional star is a counterexample to the assertion that every strongly connected digraph has a Hamiltonian cycle. In this dataset L > U-1 for every compatible count. For each such L, place the U sampled vertices consecutively on an N-vertex directed Hamiltonian cycle, add any L-(U-1) missing sampled-to-sampled arcs, and then add outside arcs one by one. This realizes every integer T from L+N-U+1 to L+N(N-1)-U(U-1). The CSV records L and T and the construction is a compact, deterministic recipe for a graph, rather than a multi-gigabyte edge list.

These endpoints optimize over all sample topologies compatible with L. A known, fixed sample topology can require more outside arcs. For example, U=4 and N=5 with sampled arcs 0→1, 0→2, 0→3, 1→0 requires at least three outside arcs, even though the aggregate lower bound requires two. The cycle construction establishes attainability for a compatible topology.

The calibration witnesses below satisfy a stronger condition for any already-fixed sampled topology H with L arcs. If 2U≤N, an N-vertex directed Hamiltonian cycle can interleave sampled and unsampled vertices and use no sampled-to-sampled arc. It adds N arcs disjoint from H and includes exactly N−2U arcs between unsampled vertices. The remaining total can be filled entirely with additional unsampled-to-unsampled arcs whenever

    L+N <= T <= L+N + (N-U)(N-U-1) - (N-2U).

The checker confirms this sufficient condition for every witness count. The 8,316 checks have minimum N−2U of 177954, minimum T−L−N of 546753, and minimum remaining capacity of 40291591690. The same arbitrary fixed H can therefore be retained in each comparison with a common L.

## Calibration criteria

Write d=L/U, D=T/N and fix c>0. The factor R criterion is

    1/R <= D/(c d) <= R  for every city, with R >= 1.

The alternative relative-error criterion fixes c=1 and imposes

    1-rho <= D/d <= 1+rho  for every city, with 0 <= rho < 1.

They are different constraints. Replacing R by 1+rho does not make their lower endpoints equal. Setting c=1 tests closeness to the sample mean. An unknown common c changes the level but cancels from the area slope, because the regression includes an intercept. For all specifications below, the c=1 threshold for the graph-constrained R criterion is the same for free directed simple graphs and strongly connected simple graphs. The unconstrained count optimum is an upper bound for all graph completions, and the listed witness attains it with a strongly connected completion.

Residualize log area against an intercept and the chosen log population covariate. Let h be that residual divided by its squared norm. For the upper slope envelope choose each L at its rounding-compatible upper endpoint when h>0 and at its lower endpoint when h<0. Let b_plus be the resulting area slope of log(L/U), and H=sum(abs(h)). With integer L but continuously variable T/N, the sharp threshold is

    R_cont = exp(-b_plus/H)
    rho_cont = tanh(-b_plus/H).

If L/U is also relaxed to any real value in the W±0.005 interval, use those real endpoints instead. These formulas use the fixed reported areas, the closed rounding interval, the 99-city sample and an intercept. They do not cover uncertainty in the reported areas or population values.

For integer T, the upper slope at any feasible R is obtained using floor(N L c R/U) where h>0 and ceil(N L c/(U R)) where h<0, subject to graph feasibility. The expressions are monotone in L, so no interior L can improve on the endpoint. The analogous rho expressions use 1+rho and 1-rho. The program checks that the resulting endpoint counts obey both the calibration and strong-connectivity constraints. It uses exact rational bisection and exact integer breakpoints, then checks the immediately preceding and threshold counts. Thus every smaller R has a strictly negative maximal slope in the specified set, while the threshold itself has a positive witness. A discrete count-constrained graph with exactly zero slope has not been established. The continuous relaxation reaches exactly zero.

## Numerically sharp thresholds

The following table uses c=1, the closed rounding interval, integer L and T, and simple graphs. Strong connectivity is attained in every witness. R is the first factor at which a positive slope is feasible. rho is the corresponding first symmetric relative-error bound, expressed as a fraction.

| Population control | Graph vertices | R, approximately | rho, approximately |
|---|---|---:|---:|
| 2010 | 2010 | 1.01980916835835647 | 0.019612975926294 |
| 2013 | 2010 | 1.021067915907286 | 0.020846031256273 |
| 2013 | 2013 | 1.021067895265042 | 0.020846022968756 |
| 2019 | 2010 | 1.023111203893061 | 0.022844184909734 |
| 2019 | 2019 | 1.023111119385619 | 0.022844138072460 |
| 2022 | 2010 | 1.025697179341169 | 0.025367119391123 |
| 2022 | 2022 | 1.025697127695991 | 0.025367123371489 |

With both population roles fixed to 2010, the exact R breakpoint is 59478035694/58322711287. The maximum slope immediately before it is approximately −8.4502083×10⁻⁹ and at it is +7.9964937×10⁻⁹. The positive witness differs from its immediate predecessor by one total edge in Anápolis, code 5201108. Fixing the same favorable L and an arbitrary compatible H in every city, a second set of total counts at the same R gives slope −0.0786006758486. Both graphs are strongly connected by the interleaved construction. The earlier adverse-L negative witness has slope −0.0827021388. The corresponding exact symmetric-error breakpoint is 47278503/2410572632. These examples show which coordinated city-specific errors can change the sign. They do not show that such errors actually occurred or that every error configuration of this magnitude changes the sign.

The retained original `results/calibration_audit_terra.txt` prints its R values after binary floating-point conversion. The exact fraction above expands as 1.0198091683583564673657..., so its correctly rounded 17-decimal approximation is 1.01980916835835647. The all-count fraction below expands as 1.0218989836278004796323..., giving 1.02189898362780048. The historical stdout and log remain unchanged as records of the earlier display. Independent rational and directed-interval checks are retained with the graph-quantifier audit.

## A threshold for every compatible sample count and topology

The preceding minimum allows each compatible L to be selected favorably. A different question asks for the smallest R under which a positive graph completion exists for every possible vector of L values in the rounding intervals and every fixed topology H with those counts. The following thresholds answer that question with c=1. They apply to strong simple directed graphs and use the same interleaved construction. The analogous rho bounds use symmetric relative errors about one.

| Population control | Graph vertices | R for every L and H, approximately | rho for every L and H, approximately |
|---|---|---:|---:|
| 2010 | 2010 | 1.02189898362780048 | 0.021659265396405 |
| 2013 | 2010 | 1.023162469611526 | 0.022894242702521 |
| 2013 | 2013 | 1.023162467885456 | 0.022894276754075 |
| 2019 | 2010 | 1.025213974442186 | 0.024896158735901 |
| 2019 | 2019 | 1.025213911322407 | 0.024896157268297 |
| 2022 | 2010 | 1.027809946481457 | 0.027423409011336 |
| 2022 | 2022 | 1.027809958046222 | 0.027423397623470 |

The 2010 exact R fraction is 8945234229/8753540587. Its least favorable compatible L vector has maximal slope −2.5281960×10⁻⁹ immediately before the breakpoint and +3.1105025×10⁻⁹ at it. The rho fraction is 16068615119/741881814776. A bound R below the table value cannot guarantee positive feasibility for every compatible L because that least favorable vector still has a negative maximal slope even without requiring strong connectivity.

For the upper-slope completion in each city, T(L) is floor(NRL/U) for h>0 and ceil(NL/(UR)) for h<0. Both T(L) and T(L)−L are nondecreasing on the full integer interval whenever N/(UR)>1, which the scripts verify exactly. Thus the lower and upper interleaved-capacity inequalities for every L follow from checking both endpoint values. The scripts also check that the allowed T interval has width at least one at L_min, so the floor or ceiling lies inside the calibration interval for every intermediate L. In exact integers for R=p/q these checks include Nq>Up and N L_min(p²−q²)≥Upq. For rho=p/q, they include N(q−p)>Uq and 2N L_min p≥Uq. Since the attainable upper slope is nondecreasing in L for h>0 and nonincreasing in L for h<0, the unfavorable endpoints give the smallest attainable upper slope over all vectors of compatible counts. These monotonicity and capacity facts establish the entire interval, not just the endpoints.

For 2010 the continuous-W threshold is 1.019806172235184 and the integer-L, continuous-T threshold is 1.019808907246217. Integer T increases the c=1 threshold to the value in the table. When the common center c is allowed to vary, the integer-L, continuous-T expression provides a lower bound on the minimum possible R. A valid strong-graph witness with c=1000 gives an upper bound. For the 2010 specification that bracket is [1.019808907246217, 1.019808907492342]. This construction is only a mathematical existence bound. It does not posit that the empirical citywide mean degree is 1000 times the sample mean.

Using 2013 as a control while keeping 2010 graph vertices and using 2013 for both purposes answer different hypothetical questions. Neither identifies the actual population of the 2013 phone graph. The same distinction applies to 2019 and 2022. The tabulated area remains the 2019 municipal product, so the differences across rows cannot establish a time trend.

## Independent checks and relationship to earlier work

The separate src/calibration_audit_terra_check.py script reloads the public workbook and IBGE aggregates, rebuilds the three-column regression by high-precision matrix solution, and validates each CSV row. It checks the exact rational calibration inequalities, both graph capacities, favorable and unfavorable endpoint L, all next-breakpoint fractions and both signs immediately around each cutoff. It also checks the sufficient inequalities for the full count intervals, including the same-L opposite-sign witness. An independent 55-decimal directed-rounding interval computation encloses all area-weight signs and every reported predecessor, threshold and opposite-witness slope away from zero. Exhaustive enumeration of all directed graphs through N=4 confirms the strong-graph count interval for all sample sizes and L≥U-1, and exhibits the non-Hamiltonian example. The compact proof above covers the real city sizes.

The published issue #14180 already reports the same −0.04135 IBGE point estimate and a 2013 MapBiomas result. Issue #14501 already discusses the unverified sample-to-city extrapolation and the distinction between population and per-capita exponents. Issue #14176 concerns contact-degree tails and GDP. The descriptions inspected do not state the integer thresholds above. This audit does not establish priority over the full contents of the materials linked from those issues. [#14180](https://github.com/OpenRSI-Foundation/physics-commons/issues/14180) [#14501](https://github.com/OpenRSI-Foundation/physics-commons/issues/14501) [#14176](https://github.com/OpenRSI-Foundation/physics-commons/issues/14176)

## Reproduction and retained artifacts

The commands below run in PC-12982. Python 3.10.15, NumPy 2.0.1, openpyxl 3.1.5 and mpmath 1.3.0 were used. Cached source hashes are verified by the main script. The historical runs 6 and 7 produced byte-identical stdout, witness CSV and thresholds CSV. Those historical CSV files used CRLF line endings. The tracked generator now emits LF line endings, so compare the historical and current CSVs after newline normalization. Both stderr files and the checker's stderr are empty. Measured maximum resident memory was 101592 KiB for the main run and 98700 KiB for the independent check. Wall times were 8.38 and 4.78 seconds, respectively, with one BLAS/OpenMP thread.

    mkdir -p .cache/calibration_terra
    env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 TMPDIR="$PWD/.cache/calibration_terra" /usr/bin/time -f "wall=%e seconds user=%U seconds sys=%S seconds max_rss=%M KiB" -o .cache/calibration_terra/run7.resources python3 -B src/calibration_audit_terra.py > .cache/calibration_terra/run7.stdout 2> .cache/calibration_terra/run7.stderr
    env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 TMPDIR="$PWD/.cache/calibration_terra" /usr/bin/time -f "wall=%e seconds user=%U seconds sys=%S seconds max_rss=%M KiB" -o .cache/calibration_terra/check5.resources python3 -B src/calibration_audit_terra_check.py > .cache/calibration_terra/check5.stdout 2> .cache/calibration_terra/check5.stderr
    cmp .cache/calibration_terra/run6.stdout .cache/calibration_terra/run7.stdout
    diff -u --strip-trailing-cr .cache/calibration_terra/witness_run6.csv results/calibration_audit_terra_witness.csv
    diff -u --strip-trailing-cr .cache/calibration_terra/thresholds_run6.csv results/calibration_audit_terra_thresholds.csv

Full values and exact fractions are in results/calibration_audit_terra.txt and results/calibration_audit_terra_thresholds.csv. The 693 witness rows in results/calibration_audit_terra_witness.csv include L, T immediately below and at the R and rho thresholds, same-L negative-slope counts, universal-L witnesses, and the c=1000 witness. results/calibration_audit_terra_check.txt contains the independent checks. Individual commands and their outputs are retained in the conversation trajectory, and run files are retained under .cache/calibration_terra/.

During the audit, a brace-expression ls command failed under sh, two exploratory rg expressions failed from malformed regular-expression quoting, and two tool-level patch attempts had JavaScript syntax errors. No source data were altered by those failures. The later commands above succeeded. The initial run predates the later witness columns and independent interval checks, and its stdout is retained as run1.stdout.
