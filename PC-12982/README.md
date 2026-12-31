# Contact counts and built-up area in Brazilian cities

Chen Zhong · Wuhan University · Physics Commons PC-12982 · Partial result

**In 26 Brazilian state capitals, the area elasticity of mean discussion-network size at fixed population is −0.078777.** Its city-level 95% interval includes zero. The survey mean is 5.0453 partners. Fitting the model's area exponent to 26, 99 and 319 cities gives predictions of 2.5611, 3.3892 and 4.8815. The comparison leaves both the size of the discrepancy and whether it is large unresolved.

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

**The size of any disagreement, including whether there is a large one, is undetermined.** The model assigns one contact number to a national urban system. The survey identifies a mean for the 26 state capitals. Those capitals allow matching to phone observations, but that match alone gives no reason to choose the capitals as the system defining β. The survey allows discussion partners anywhere, gives no reference period and may include rural respondents. Its correspondence to the model's effective close ties is an additional assumption. [Questionnaire](https://ftp.ibge.gov.br/PNS/2013/Microdados/Documentacao/Questionario_PNS_2013.pdf) · [Area model](https://arxiv.org/abs/2407.12681) · [Contact relation preceding Eq. 3](https://arxiv.org/pdf/2412.14134)

Keep the **same** equal-city PNS mean of 5.0453123 in every row. Regress log 2019 urbanized area on an intercept and log population with equal weights for municipalities, then compute the model prediction 1/(1−β) for d = 2. Differences below use unrounded estimates. Only the first row observes discussion partners for every city in the fit.

| Cities defining β | Population year | β | Prediction | Capital mean minus prediction |
|---|---:|---:|---:|---:|
| 26 PNS state capitals | 2013 | 0.609536 | 2.5611 | 2.4843 |
| 99 phone municipalities in PCR-14180 | 2010 | 0.704941 | 3.3892 | 1.6562 |
| 319 Brazilian municipalities above 100,000 residents | 2022 | 0.795145 | 4.8815 | 0.1638 |

The middle row reproduces the 2019 IBGE workbook calculation in PCR-14180, using column E of `MUNICIPIOS_2021` and excluding the ambiguous Cascavel row. The other two rows use IBGE table 8418, variable 12749. Using that table's rounded areas in the 99-city calculation gives 3.389188 versus 3.389153 with workbook precision. The 93 municipalities above 300,000 residents in 2022 give 4.4949. The published benchmark β = 0.80 gives 5.0000. The exponent that exactly matches the survey mean would be 0.801796. [Accepted fit](https://github.com/QingyunQian/OpenProblemHunter/blob/83a357280ce0ea8f27b4b32856f47b1801dabf53/problems/interdisciplinary/PC-012982-brazil-contact-area/proof.md) · [IBGE workbook](https://geoftp.ibge.gov.br/organizacao_do_territorio/tipologias_do_territorio/areas_urbanizadas_do_brasil/2019/Tabelas/areas_por_recorte_territorial_2019.xlsx) · [Baseline](results/baseline.txt)

Both membership and the population year vary in the original fits. The next table holds **each list of cities fixed** and uses the same 2019 area series from table 8418 throughout. For the 319-city list, the 100,000 cutoff is applied only in 2022. Within a column only membership varies, within a row only the population series varies. The entries are predicted contacts. [Municipal aggregates](results/level_inputs.csv) · [All coefficients and comparisons](results/level_comparison.json)

| Fixed list | 2010 population | 2013 population | 2019 population | 2022 population |
|---|---:|---:|---:|---:|
| 26 capitals | 2.4935 | 2.5611 | 2.7768 | 2.9824 |
| 99 municipalities | 3.3892 | 3.5154 | 3.7668 | 4.4081 |
| 319 municipalities | 3.7756 | 3.9111 | 4.1288 | 4.8815 |

The survey-design 95% interval [4.9333, 5.1573] covers sampling uncertainty in the capital mean alone. The central 95% range [1.4027, 3.2263] from a million resamples concerns only the first row of the original comparison. It assumes exchangeable capitals and refits both the mean and β on each draw. One draw crossed the pole at β = 1. Neither interval accounts for the choice of urban system. The two wider samples provide sensitivity checks, and their own equal-city discussion means remain unobserved here. [Joint calculation](results/pns2013_joint_uncertainty_seed20261230.json) · [Second seed](results/pns2013_joint_uncertainty_seed20261231.json)

## How much does the phone result depend on calibration?

On the 99 matched municipalities after excluding the ambiguous Cascavel row, the replicated coefficient is −0.041351. Using 27 state or Federal District clusters, a CR2 correction with Satterthwaite effective df 3.7465 gives [−0.122516, +0.039814]. The earlier work also reports several uncertainty models with different results. [CR2 calculations](results/exploratory.txt) · [Implementation](src/exploratory.py)

In a directed simple graph assume that U sampled IDs are distinct residents among N, and that the sampled graph is induced. Let L and T count sampled and whole-city arcs, d = L/U, D = T/N and q = (U−1)/(N−1). Here N is the 2010 census count. Keep the 2019 area fixed. If |D/(d/q)−1| ≤ ρ city by city, the first ρ admitting a positive population area slope for **some** sample counts compatible with nearest-hundredth rounding is 28258516533425 / 548120052069161 ≈ 0.05155534 under half-even or half-up rounding. At the breakpoint a single extra edge in Ribeirão Preto changes the maximum from just below to just above zero. Two strong completions of the same compatible sampled graphs have opposite signs. This is an existence bound under a hypothetical sampling model. [Derivation, conventions and witnesses](notes/inverse_coverage_sensitivity.md) · [Integer table](results/inverse_coverage_integer/half_even_witness.csv)

For comparison, centering directly on the sampled degree with 1/R ≤ D/d ≤ R and closed rounding endpoints yields a first possible factor 59478035694 / 58322711287 ≈ 1.01980917. This uses a different center and a reciprocal band. Both calculations optimize a linear combination of log means by the signs of h and check the adjacent integer breakpoints. An interleaved directed cycle plus unused outside arcs realizes each claimed completion while preserving the sampled graph. [Capacity proof](notes/calibration_audit_terra.md) · [Independent arithmetic](results/graph_threshold_refutation.txt)

## Reproduce

Run from the `PC-12982/` directory with assertions enabled. The offline replay used Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1 and mpmath 1.3.0.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 -B src/review_submission.py
python3 -B src/level_comparison.py
python3 -B src/pns2013/paired_compare_check.py
python3 -B src/pns2013/paired_robust_verify.py
python3 -B src/graph_threshold_refutation.py
python3 -B src/inverse_coverage_integer_verify.py
python3 -B src/inverse_coverage_half_even_verify.py
```

The first program refits both regressions, propagates the survey variance, reruns the million-draw paired comparison with seed 20261230 and checks the 99-city CR2 interval. The second recomputes the three levels and the year-by-city-set sensitivity from the published aggregates. The other commands check the paired bootstrap, deletion diagnostics and graph constructions. The archive contains aggregate estimates, code and source instructions. For a raw rebuild use a fresh working copy, install openpyxl 3.1.5, run `python3 -B src/fetch.py`, `python3 -B src/level_inputs.py`, `python3 -B src/paired.py`, `python3 -B src/exploratory.py` and `python3 -B src/calibration_audit_terra.py`, then follow the PNS and graph commands in the linked notes. Use your Python executable in place of the example environment path. Source versions are pinned by digest. [PNS reconstruction](notes/pns2013.md) · [Pairing](notes/pns_cdr_paired.md) · [Graph thresholds](notes/inverse_coverage_sensitivity.md) · [Work log](log.md) · [Verification output](check_output.txt)

This V6 problem uses expert review. The supplied checks verify the stated calculations. Original code is Apache-2.0 and original text and derived results are CC BY 4.0. External sources retain their own terms.
