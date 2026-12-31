# Contact counts and built-up area in Brazilian cities

Chen zhong · Wuhan University · Physics Commons PC-12982 · Partial result

**Across 26 Brazilian state capitals, the estimated association between built-up area and discussion partners is weakly negative.** A fixed-capital analysis can resolve the negative slope given the estimated survey error alone. Allowing for variation between cities makes the interval wide enough to include zero. The city-average discussion network has 5.0453 people. Applying the proposed formula to the area exponent fitted in these same capitals gives 2.5611.

The accepted result by Qingyun Qian studies the average degree of users of one operator, with sensitivity to a power of sampled coverage. This analysis adds a population survey, compares both measures on the same cities, and bounds the city-specific departures from a coverage correction that could reverse the sign of the area coefficient. The 99-municipality phone regression is a replication. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-012982/) · [PCR-14180](https://openrsi.foundation/openrsi-physics/commons/r/PCR-14180/) · [Accepted derivation](https://github.com/QingyunQian/OpenProblemHunter/blob/83a357280ce0ea8f27b4b32856f47b1801dabf53/problems/interdisciplinary/PC-012982-brazil-contact-area/proof.md) · [Challenge #14501](https://github.com/OpenRSI-Foundation/physics-commons/issues/14501)

## Elasticity at comparable population

The 2013 Brazilian National Health Survey (PNS) asks adults how many relatives and nonfamily friends they feel comfortable discussing almost everything with. Sum M014 and M015 for each selected adult and calculate the weighted mean in each capital using V00291. We used 25,206 completed interviews across the 26 state capitals, excluding the distinct Federal District domain. The phone measure counts distinct outgoing same-city contacts among sampled operator users. We matched all 26 by IBGE municipality code. The survey fieldwork spanned August 2013 to February 2014. The phone window covered about one month in 2013. Both regressions pair 2013 population with 2019 IBGE urbanized area. [Paired table](results/pns_cdr_paired/paired_capitals.csv) · [Survey design and sources](notes/pns2013.md) · [Phone study](https://arxiv.org/abs/2503.00550) · [IBGE inputs and SHA-256](inputs.tsv)

Fit an equal-city regression of log mean contacts on an intercept, log population and log urbanized area. Write r for the residual of log area after regression on an intercept and log population, and h = r/(rᵀr). The estimated area elasticity is hᵀ log(contacts). Subtract the two log outcomes before regression to preserve pairing in the contrast.

| Outcome | Area elasticity | City HC3 95% interval, t(23) |
|---|---:|---:|
| Discussion partners | −0.078777 | [−0.394367, +0.236812] |
| Outgoing phone contacts | −0.087360 | [−0.179400, +0.004680] |
| Discussion minus phone | +0.008583 | [−0.264199, +0.281366] |

For these **fixed** capitals, propagate only the PNS mean covariance V. For city means m, the derivative of the survey slope is gᵢ = hᵢ/mᵢ and its approximate standard error is √(gᵀVg) = 0.037074. A normal 95% interval is [−0.151441, −0.006114]. This conditions on the populations, areas and city set. For inference across cities, the HC3 interval above includes zero. A 10,000-draw paired city bootstrap gives [−0.205493, +0.226855] for the slope difference. The data leave considerable uncertainty about a common density effect across cities. [Paired results](results/pns_cdr_paired/results.json) · [Design covariance](results/pns2013_design_covariance.csv) · [Independent checks](notes/pns_paired_robust.md)

## Does the measured level agree with the area prediction?

For d = 2, the proposed relationship is n_c = 1/(1−β). In the **same 26 capitals**, log urbanized area regressed on log population gives β = 0.609536. The resulting 2.5611 is 2.4843 below the equal-city survey mean of 5.0453 (approximate survey-design 95% interval [4.9333, 5.1573]). In a million resamples of whole city triples, recomputing both quantities gives a central 95% range of [1.4027, 3.2263] for the difference. This resampling assumes exchangeability of the observed capitals. One draw crossed β = 1, where the formula has a pole. Deleting each city in turn gives positive gaps from 2.2504 to 2.6870. [Joint calculation](results/pns2013_joint_uncertainty_seed20261230.json) · [Second seed](results/pns2013_joint_uncertainty_seed20261231.json)

The national benchmark β = 0.80 quoted in the problem gives five. Agreement with that number depends on the choice of urban system. The survey allows partners anywhere, with no reference period. The result quantifies a discrepancy for a specified discussion network. Its interpretation as a test of the model's effective close-contact count depends on whether those definitions coincide. The capital domain can include rural residents and the area product postdates the survey. [Questionnaire](https://ftp.ibge.gov.br/PNS/2013/Microdados/Documentacao/Questionario_PNS_2013.pdf) · [Area model](https://arxiv.org/abs/2407.12681) · [Contact relation preceding Eq. 3](https://arxiv.org/pdf/2412.14134)

## How much does the phone result depend on calibration?

On the 99 matched municipalities after excluding the ambiguous Cascavel row, the replicated coefficient is −0.041351. Using 27 state or Federal District clusters, a CR2 correction with Satterthwaite effective df 3.7465 gives [−0.122516, +0.039814]. The earlier work also reports several uncertainty models with different results. [CR2 calculations](results/exploratory.txt) · [Implementation](src/exploratory.py)

In a directed simple graph assume that U sampled IDs are distinct residents among N, and that the sampled graph is induced. Let L and T count sampled and whole-city arcs, d = L/U, D = T/N and q = (U−1)/(N−1). Here N is the 2010 census count. Keep the 2019 area fixed. If |D/(d/q)−1| ≤ ρ city by city, the first ρ admitting a positive population area slope for **some** sample counts compatible with nearest-hundredth rounding is 28258516533425 / 548120052069161 ≈ 0.05155534 under half-even or half-up rounding. At the breakpoint a single extra edge in Ribeirão Preto changes the maximum from just below to just above zero. Two strong completions of the same compatible sampled graphs have opposite signs. This is an existence bound under a hypothetical sampling model. [Derivation, conventions and witnesses](notes/inverse_coverage_sensitivity.md) · [Integer table](results/inverse_coverage_integer/half_even_witness.csv)

For comparison, centering directly on the sampled degree with 1/R ≤ D/d ≤ R and closed rounding endpoints yields a first possible factor 59478035694 / 58322711287 ≈ 1.01980917. This uses a different center and a reciprocal band. Both calculations optimize a linear combination of log means by the signs of h and check the adjacent integer breakpoints. An interleaved directed cycle plus unused outside arcs realizes each claimed completion while preserving the sampled graph. [Capacity proof](notes/calibration_audit_terra.md) · [Independent arithmetic](results/graph_threshold_refutation.txt)

## Reproduce

Run from the `PC-12982/` directory with assertions enabled. The offline replay used Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1 and mpmath 1.3.0.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 -B src/review_submission.py
python3 -B src/pns2013/paired_compare_check.py
python3 -B src/pns2013/paired_robust_verify.py
python3 -B src/graph_threshold_refutation.py
python3 -B src/inverse_coverage_integer_verify.py
python3 -B src/inverse_coverage_half_even_verify.py
```

The first program refits both regressions, propagates the survey variance, reruns the million-draw paired comparison with seed 20261230 and checks the 99-city CR2 interval. The other commands check the paired bootstrap, deletion diagnostics and graph constructions. The archive contains aggregate estimates, code and source instructions. For a raw rebuild use a fresh working copy, install openpyxl 3.1.5, run `python3 -B src/fetch.py`, `python3 -B src/paired.py`, `python3 -B src/exploratory.py` and `python3 -B src/calibration_audit_terra.py`, then follow the PNS and graph commands in the linked notes. Use your Python executable in place of the example environment path. Source versions are pinned by digest. [PNS reconstruction](notes/pns2013.md) · [Pairing](notes/pns_cdr_paired.md) · [Graph thresholds](notes/inverse_coverage_sensitivity.md) · [Work log](log.md) · [Verification output](check_output.txt)

This V6 problem uses expert review. The supplied checks verify the stated calculations. Original code is Apache-2.0 and original text and derived results are CC BY 4.0. External sources retain their own terms.
