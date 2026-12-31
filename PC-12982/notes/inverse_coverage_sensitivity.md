# Sensitivity around inverse sampled coverage

This analysis uses the retained 99-city phone sample, 2010 population as both regression control and hypothetical graph size, and 2019 urbanized area as an exact fixed covariate. It assumes a directed simple resident graph, distinct resident sample vertices, and that the printed two-decimal `W_i` is the rounded mean of the induced sample graph. These assumptions and their limitations are detailed in `notes/calibration_audit_terra.md`. The phone observations and areas come from different years. The observable is sampled outgoing phone contacts, with a source-paper discrepancy in the 2013 call dates.

Let `d_i=L_i/U_i`, `D_i=T_i/N_i` and `q_i=(U_i-1)/(N_i-1)`. For a uniformly selected fixed-size vertex sample from a fixed graph, the mean induced-sample degree has expectation `q_i D_i`. That expectation does not imply that the realized phone sample is uniform or that `D_i=d_i/q_i`. An earlier review on #14180 already proposed the approximate `K*N/U` coverage correction and reported its regression effect. The analysis below studies additional conditional bounds and finite graph constructions around the finite-population correction `d/q`. [#14180 review](https://github.com/OpenRSI-Foundation/physics-commons/issues/14180)

## Continuous sign bound

Assume a common `C>0` and city-specific multiplicative deviations obey

    1-rho <= D_i / (C d_i / q_i) <= 1+rho,    0 <= rho < 1.

The common scale `C` cancels from an area regression with an intercept. Let `h_i` be the log-area Frisch–Waugh–Lovell coefficient weights after removing an intercept and log population, and write `H=sum_i |h_i|`. Maximizing the sample component over the closed-rounding-compatible integer `L_i` gives

    b_plus = max sum_i h_i log(d_i/q_i) = -0.1033856994719537459611731...
    H      = 2.0035593583640752664190259...

The maximum is obtained by choosing the upper compatible `L_i` when `h_i>0` and the lower one when `h_i<0`. Since the weights sum to zero, the continuous maximum over independent relative deviations is

    b_plus + H atanh(rho).

An 80-digit directed-interval calculation encloses its zero crossing between `0.0515552664688410080526491` and `0.0515552664688410080526492`. Thus no positive coefficient is possible at or below the displayed lower bound under the stated model. The bound holds without requiring a particular sample topology or integer `T_i`. The corresponding continuous reciprocal-factor band `1/R <= D_i/(C d_i/q_i) <= R` has crossing approximately `R=1.05295554678412963742`. The two bands have different lower endpoints.

These numbers concern departures from inverse coverage, whereas the earlier approximately `1.019809` factor is centered on the sample mean `d_i`. Neither factor is a measurement of actual citywise error. Adding independently verified data or graph restrictions can shrink the feasible set. The continuous bound is a necessary condition for a positive integer-graph completion.

## Sharp integer threshold with fixed C=1

Now fix `C=1`, retain the closed symmetric band and require integer `L_i` and `T_i`. The exact smallest radius at which some compatible sample-count vector has a strongly connected completion with a strictly positive area coefficient is

    rho* = 22831610843028 / 442856756569375
         = 0.051555295260469513444817291626...

For every `rho < rho*`, every compatible vector of sample edge counts, every corresponding sample topology and every completion satisfying the band have a negative coefficient. At `rho*`, there is a compatible count vector such that every choice of sample topologies with those counts admits a strongly connected positive-slope completion. The same fixed sample topologies also admit strongly connected negative-slope completions within the band. This is an existence result about the stated aggregate constraints. The phone data do not establish the sample assumptions, the calibration band or a physical-contact interpretation.

The calculation uses the 2010/2010 specification and exact decimal inputs. Write `X_i=N_i(N_i-1)L_i/[U_i(U_i-1)]`. For each positive area weight, the best possible total is bounded above by `floor((1+rho) X_i(Lmax_i))`. For a negative weight, it is bounded below by `ceil((1-rho) X_i(Lmin_i))`. Both bounds follow from monotonicity in compatible integer `L_i`, so they cover all compatible counts even when the endpoint graph itself would be infeasible. The resulting slope envelope is nondecreasing in `rho`. An independent directed-interval verifier checks all 99 next integer jumps from the last negative plateau. The unique first jump occurs in Carapicuíba, where its chosen `T` changes from 14,415,165 to 14,415,164. The envelope is approximately `-1.2454723711e-9` before the jump and `+2.4564603936e-9` at it. The latter is positive but very close to zero. The opposite-sign completion with the same sample counts has slope approximately `-0.2067713963`.

The verifier checks 297 predecessor, positive and negative city-level totals. Each has `N >= 2U`. A Hamiltonian cycle interleaves the `U` sample vertices and outside vertices without introducing sample-to-sample arcs. The remaining required arcs fit among outside-only ordered pairs. The minimum values of `N-2U`, `T-L-N` and unused outside-only capacity are 177,954, 7,161,250 and 41,257,965,252. These inequalities establish the stated attainability for any fixed compatible sample topology. The exact integer cutoff exceeds the continuous zero by approximately `2.87916e-8`. The continuous lower bound above permits arbitrary common `C>0`, whereas this exact integer threshold fixes `C=1`.

An independent release review found that the closed endpoint matters for this cutoff. Cuiabá has `U=61,216`, printed `W=4.87` and the favorable closed-endpoint count `L=298,428`, giving `L/U=4.875` exactly. Both positive half-up and decimal half-even rounding map 4.875 to 4.88, so they exclude that endpoint. Excluding only this one count while retaining the closed intervals for every other city gives an 80-digit interval upper bound of approximately `-9.1686978663e-8` at the closed-endpoint cutoff. Thus neither conventional rule can use that cutoff's positive witness. At the same cutoff, a distinct unfavorable compatible count vector has maximal coefficient approximately `-0.00410152410`. The audit checks capacity for both of these 99-city total vectors. Its input remains the same, so this is an independent refutation of an overbroad rounding claim rather than an independent data replication.

The review then reconstructed every city's integer count intervals under decimal half-even and positive half-up rounding. These two rules give identical intervals for this table, and Cuiabá's upper endpoint is the only difference from the closed envelope. Under either rule, with `C=1` and the other assumptions above, the exact first radius permitting a positive coefficient for some compatible count vector is

    28258516533425 / 548120052069161
      = 0.051555341620414538343126534830...

The maximum coefficient on the preceding integer plateau is approximately `-4.5466686287e-10`, and at the cutoff it is approximately `+1.5031856128e-10`. The only jump there is Ribeirão Preto, with `T` increasing from 32,456,884 to 32,456,885. A negative completion with the same chosen sample counts has coefficient approximately `-0.2067715809`. The two programs verify the 99 next jumps and 297 interleaved-cycle capacities using 90-digit directed intervals and exact fractions. The second program reuses the earlier covariance-verifier implementation and performs separate endpoint and jump checks. As with the closed convention, the first positive coefficient is extremely close to zero.

## Nonempty approximate integer examples

An exact equality `D_i/(C d_i)=1/q_i` can be incompatible with integer full-city arc counts for a single common `C`. The obstruction for `C` free, `eta=1` and the 2010 and 2022 graph-population choices is established in `notes/monotone_calibration.md` using just the first two cities. Approximate equality has explicit finite witnesses.

For each city and each compatible sample-count endpoint, set `C=1` and round

    N_i L_i (N_i-1) / [U_i (U_i-1)]

to the nearest integer, with ties to even, to obtain `T_i`. The retained table checks 1,386 such totals across seven specified control-year and graph-size-year combinations, with favorable and unfavorable sample-count vectors for each. Every total satisfies the capacity inequalities for a strongly connected interleaved-cycle completion preserving any fixed sample topology with the selected count. The largest exact relative discrepancy from `d_i/q_i` is `21384201/379557919057876`, approximately `5.63398e-8`. This is a mathematical construction, not a measured sampling error.

For 2010/2010, the favorable and unfavorable constructed regressions have area coefficients approximately `-0.103385703070` and `-0.107487221632`. Directed intervals certify both signs. The analogous constructed coefficient is negative in each of the other six recorded year specifications. The samples and total graph sizes in these alternative cases are hypothetical, and the areas remain the same 2019 values. A separate 80- and 120-digit Decimal implementation checked all 1,386 constructions, the exact relative errors and capacity inequalities. It used nearest-integer half-up rounding, while the first implementation used ties-to-even. None of these 1,386 rational targets is a half-integer, so the two rules agree for these witnesses. The independent code also verified that each of the 14 selected city vectors has nonincreasing `D/d` as `q` increases. Different vectors may use different nonincreasing functions.

## Reproduction

Run from the task directory with the existing Swift Python and one numerical thread. The witness writer checks an existing file for exact identity and otherwise creates it.

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_interval.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_witness.py --csv results/inverse_coverage_witness.csv
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_integer_threshold.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_integer_verify.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_rounded_verify.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_rounding_audit.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_half_even_threshold.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B src/inverse_coverage_half_even_verify.py
```

`src/inverse_coverage_interval.py` has SHA-256 `1a30dde6225cc79997eeb209969122c3b8f70fd3c28737a15d038ce83f216062`, and `results/inverse_coverage_interval.txt` has SHA-256 `38ec766d7374faa0f928cf8e073943db390ae18f1a1d6bd50068d240db4b0ed5`. `src/inverse_coverage_witness.py` has SHA-256 `ee489108acd6c21410ba0f362946709c3ba227afa709b73c52b51e23dddc7ee2`, its output has SHA-256 `9513132cbe7e8d279e64e6085bab3f7002ae48b67b577dfa20c08cc7016daa72`, and the city table has SHA-256 `d357867c2899371af59fe969f7a3f4cb4baa2e93c8ba07214849f0f5fae3dabd`. The input witness table has SHA-256 `bfd75d0ea3a0284552194d4f27d6392430e4387f2a17bd284afd50839117b4f3`. No random numbers are used.

The integer-threshold source has SHA-256 `75419485aea494280f75c8fe70e36c88de77c3b0f3939137b427a0f986378a6b`, and its independent verifier has SHA-256 `9f19ff55ec19385213b866598daccd3ecd33ed64567b0c44e7f227926997cffa`. Their saved `results/inverse_coverage_integer/witness.csv` and `bisection.csv` have SHA-256 values `668333d2be7592e9350b3d4dc03e2497e69fe87c22b8efe740dacf7469b783c5` and `fc9c7b841e4d476a3fcdeb3fe776d534aa1e50318ae5d52eaca5c1f36ab95088`. The independent rounded-witness verifier has SHA-256 `ac7df236d1e79e24562ac16c1b7d314110f61f54ecc44a4bb1e38c62cdd45175`. Its city table has SHA-256 `db5ff9bf2d67712f29d8f78d3519dc1325e9bb76fad5cf4eb4a3aa4ab3c10c3e` and its replay output has SHA-256 `d1a71be79640937b5ca7585dc559851b6ce4033b76dc77b9dcbeb9da5e4f6476`. The threshold and rounded scripts verify any existing witness before writing and refuse to replace different files. The portable versions adapt output paths and write behavior from independent agents' original programs, retained with their command records and failures in `research_agents/inverse_coverage_threshold/` and `research_agents/approx_power_verify/`.

The rounding-audit source has SHA-256 `02887e4b88534a77a2e69e6c38a201bc1f21c89a72a1a35a53d1a76cd667f0cf`, and `results/inverse_coverage_integer/rounding_audit.txt` has SHA-256 `11f2fc8b9c7b46d546a356996b62edf1317c1c34b7292cf232188230935cc58d`. The refutation was identified independently in `research_agents/inverse_release_review/` and replayed using the portable threshold module.

The portable half-even threshold and verifier sources have SHA-256 values `b5ad2fa7ee2cb284808971d4c9798af7f31412e0f28df0593c748d8c72536691` and `4ba779cd859e388c99529ad1f8d582136ddf18ce0757ef33c73df05d545b9232`. The half-even witness table has SHA-256 `3afed4f369cb2898f71918484a55c213d0053cf71fcc646568c68532366e867a`, and the verifier replay output has SHA-256 `c28974198418a0845c6ece6e797e020a19dda8a20be0d73c06f95f8805ae182e`. The portable threshold verifies an existing table before writing. The original programs, report, commands and results remain in `research_agents/inverse_release_review/`.
