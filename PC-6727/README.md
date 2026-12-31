# PC-6727 | City-to-city fluctuations in urban scaling

**Partial result for US metropolitan GDP, with a separate Brazil AIDS diagnostic.** Chen Zhong, Wuhan University. Research with 6.3-astra (6.1-terra as subagent). The problem asks for twelve series, including reported zeros, and for a test of linear scaling in each. [Official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-006727/) · [Prior-work search](prior_work_20261231.json) · [Work log](log.md)

For 381 US metropolitan areas, a spatial model with tilted logistic shocks estimates **β = 1.11477**, with a model-conditional basic bootstrap interval **[1.08791, 1.13848]**. Its BIC of **7204.76** improves on the strongest original continuous reference by 123.87. The model preserves the arithmetic mean exactly. The 2016 compatibility statistic evaluated on independent innovation scores gives **p = 0.2675** after 399 parametric refits. All 14 supplementary checks remain above 0.05. With β fixed to 1 the BIC rises by 133.36 and a separate 199-draw likelihood-ratio bootstrap gives p = 0.005. The inference conditions on the selected specification. [Derivation, integer comparison and caveats](metro_field.md) · [Fit and all draws](results/metro_field/logistic_500/) · [Author verification output](check_output.txt)

For Brazilian AIDS deaths, a geographic tree retains the zeros and removes the earlier arbitrary row ordering. It lowers the full-frame BIC by 97.21 against independent negative binomial counts. The refitted compatibility and spatial tests still reject this candidate. Its slope remains exploratory. [Tree construction and failure analysis](audit_tree_fit/report.md) · [Calibration](audit_tree_fit/calibration_summary.json)

[Observed GDP and refitted compatibility distribution](results/metro_field/logistic_500/metro.png)

## Check the main result offline

The compact data, reference scores, witness tables, and all simulation fits are included. Run from this directory with Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. The launcher defaults to python3. This is a V6 expert-review problem. The independent verification below produced check_output.txt.

~~~sh
sh scripts/run audit_gdp/metro_verify.py
~~~

To repeat the fits and both bootstrap experiments from the included 381-row table, run the following in order.

~~~sh
sh scripts/run scripts/metro_field.py --design logistic --radius 500 --draws 399 --workers 4 --seed 6727403
sh scripts/run scripts/metro_field.py --design logistic --radius 250
sh scripts/run scripts/metro_field.py --design logistic --radius 900
sh scripts/run scripts/metro_null.py --workers 4 --draws 199 --seed 6727404
sh scripts/run scripts/metro_controls.py
sh scripts/run audit_gdp/metro_verify.py
env MPLCONFIGDIR=.cache/mpl sh scripts/run scripts/metro_plot.py
~~~

The last command redraws the optional figure with Matplotlib 3.8.4.

The [metropolitan data table](evidence/metro_2013.csv) is the decoded US GDP file at the SHA-256 listed in [inputs.json](evidence/inputs.json). The reported GDP unit is one million current dollars. The data and coordinates come from the pinned PC-6728 materials. The extended baseline, Brazil and source audits below also need the original public inputs. The Brazil arithmetic audit uses mpmath.

## Reproduction of the reference study

All 15 positive sample sizes match. All 75 compatibility classifications and 75 linearity decisions, and all 15 winners by BIC agree with Table I. In 71 of 75 fits the slope lies within 0.005 of the printed number. The largest residual discrepancy is the Gaussian variance-proportional Brazil GDP fit (2.112596 versus 2.00). The bootstrap bars differ. See [baseline derivation and discrepancies](baseline.md), [per-fit comparison](results/baseline/fits.csv), [data audit](results/americas.json) and [independent European audit](audit_eu/log.md).

## Reproduce from this directory

Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. The launcher fixes BLAS and OpenMP to one thread. Set URBAN_PYTHON to the desired interpreter path if needed. Public inputs remain in the ignored local cache. The manifest pins decoded contents, including the two ZIP archives (hashes are sensitive to repacking). The Brazil coordinate source is mutable and guarded by SHA-256. A fresh run requires access to the source hosts. After acquisition the numerical steps work offline.

~~~sh
python3 scripts/acquire.py --download
python3 scripts/acquire.py
sh scripts/run scripts/series.py
python3 -I -B audit_eu/reproduce.py
sh scripts/run scripts/audit_americas.py
sh scripts/run scripts/baseline.py
sh scripts/run scripts/baseline.py --bootstrap --seed 6727200
sh scripts/run scripts/recheck_8638.py
~~~

[Input manifest](evidence/inputs.json) · [Dated searches and retrievals](evidence/requests.tsv) · [Work log](log.md) · [Table I transcription](evidence/table1.csv)


## Earlier spatial GDP model and calibration failure

The earlier construction used a finite-mixture spatial likelihood for the 381 positive US metropolitan GDP observations. With t_i = log x_i - mean(log x), the latent signal is

    log Y = c + beta t - psi + B U,    B = s R^(1/2),

where R = rho K + (1-rho)(I + lambda H), K is a Matern-3/2 or exponential distance kernel, and H is the symmetric normalized one-nearest-neighbor graph. A state-level Bernoulli variable changes the local variance, and an independent city-level Bernoulli variable adds a shift and excess variance. The correction psi_i = log E exp((B U)_i) is evaluated analytically, so the fitted arithmetic mean is exactly E[Y_i | x_i] = alpha x_i^beta for every fixed population and coordinate vector.

The exact density is evaluated after integrating the finite mixture over each state group. scripts/gdp_hierarchy.py fits the model and scripts/hierarchy_bootstrap.py performs deterministic parametric refits. The independent algebraic reconstruction in audit_gdp/derivation.md reproduces four saved log likelihoods within 9.10e-13, mean corrections within 2.50e-14, and the existing diagnostic rows within 2.93e-11.

The Matern free fit has beta = 1.1440438849 and BIC 7235.8497509. The exponential free fit has beta = 1.1449935975 and BIC 7236.2478163. The positive-only 2016 lognormal reference has BIC 7328.6292832, so the continuous BIC reductions are 92.7795323 and 92.3814669. The expanded beta-one fits allow both mixture probabilities above one half. Their BIC values are 7384.2286967 for Matern and 7385.4468988 for the exponential kernel. The corresponding within-family gaps are 148.3789457 and 149.1990825.

These likelihood gains are conditional continuous-measure comparisons. The refitted 200-draw calibration rejects the hierarchy as a complete absolute model under the joint diagnostics. The add-one p values are 0.004975 for the maximum over whitening orders, 0.039801 for squared I16 Moran structure, and 0.049751 for the squared-score versus population association. The fitted-model ascending K3 value has the same add-one p value of 0.004975 after refitting. The model is therefore reported as a spatial likelihood improvement with explicit calibration failures.

The integer comparison is separate. For GDP recorded in integer millions, audit_gdp/count_bound.py gives a uniform person-model BIC lower bound of 739668 for every real exponent. A mean-preserving randomized rounding channel gives feasible spatial integer BIC upper bounds 89412 for the Matern fit and 106256 for the exponential fit. Those bounds use an explicit observation channel and are not inferred from the continuous likelihood.

## Zero-count audit

scripts/counts.py keeps the full zero mask and models positive counts with a truncated negative-binomial mark distribution. Frank-copula rectangle factors preserve each city-specific marginal in an ordered nearest-neighbor product. The algebra audit checks 400 rectangles at each of seven dependence values, 500 negative-binomial margins, and 120 sequential rows with 2,000 positive mark cells. The normalization evidence is in audit_counts/normalization.csv. Empirical fits, source-coverage sensitivity, and order-sensitive PIT diagnostics are in audit_counts/fits.csv, audit_counts/pit_spatial.csv, and audit_counts/pit_seed_sensitivity.csv. A four-city enumeration through mark 20 leaves a 2.44e-7 positive-count tail, recorded in audit_counts/exact_joint_small.json.

The Brazil source reconciliation distinguishes 2,560 explicit AIDS zeros from 1,193 census municipalities with no AIDS row. The latter are zero recorded municipal deaths only when the full census frame is used. Forty-six AIDS deaths are state-only records. External causes use the full 5,565-municipality frame, with 279 explicit municipal dashes and 2,041 state-only deaths. These source categories are kept separate in the audit outputs. The completed audit is summarized in audit_counts/findings.md and results/count_comparison.csv.

## Reproduction commands

From this directory, use the project launcher and the Python versions listed above.

~~~sh
sh scripts/run scripts/joint_summary.py
sh scripts/run scripts/hierarchy_bootstrap.py --seed 6727311 --count 200
sh scripts/run scripts/gdp_sensitivity.py
sh scripts/run audit_counts/reproduce.py --stage all
sh scripts/run scripts/count_summary.py
sh scripts/run -m py_compile scripts/*.py audit_counts/reproduce.py
~~~

results/contribution_comparison.csv contains the continuous BIC comparison and results/joint_calibration.csv contains the refitted diagnostics. The exact source hashes, retrieval dates and failed requests remain in evidence/requests.tsv and log.md.

## Scope and limitations

The GDP location table supplies metropolitan coordinate proxies. The hierarchy groups a metro by its first-listed state. Roads use independently audited TIGER internal points and preserve the original FHWA response, including single-year jumps. The zero-count law has completed its likelihood, PIT, source-coverage, and order-sensitivity audit. The full AIDS spatial fit has a descriptive in-sample BIC reduction, while reversing the sequential order changes its log likelihood by 46.43 and ten additional fixed-parameter random orders change it by 11.98 to 30.14. The positive-only fits hit dependence bounds. The K3 tail values are nominal after fixed fitting, while the refitted bootstrap diagnostics include the effect of re-estimation. The model search and the integer observation channel introduce modeling choices that are documented in the corresponding audit files.

## Attribution and reproducibility

Original text and derived results are licensed under CC BY 4.0. Original code is licensed under Apache-2.0. Third-party materials retain their source terms. The 381-row input table is reproduced from the [PC-6728 materials](https://github.com/Schuture/physics-commons-solutions/tree/23dae078713656537c663ef0c25ef108db0b8428/swarm/PC-006728). See [data provenance](metro_field.md) and [source checksums](evidence/inputs.json). Use `sha256sum -c SHA256SUMS` from this directory to check the public snapshot before running the analyses.
