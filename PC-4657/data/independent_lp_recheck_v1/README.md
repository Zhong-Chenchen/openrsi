# Independent terminal LP and key-frequency sensitivity

This result was generated at the UTC times in `summary.json` using the command
below from the `PC-4657` directory. Set `PYTHON` to a Python interpreter with
NumPy and SciPy installed; the original run used Python 3.10.15, NumPy 2.0.1
and SciPy 1.14.1.

```sh
PYTHON=python3
PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" src/independent_lp_recheck.py \
  --terminals data/multibody_M9_K3000_strict_v2/terminal_records.npz \
  --runs data/multibody_M9_K3000_strict_v2/runs.csv \
  --out data/independent_lp_recheck_v1
```

`records.csv` contains both LP statuses, increments and primal residuals for
each unrounded terminal configuration. `summary.json` aggregates the four
sample/mode groups, raw negative-gap thresholds, retries and numerical nullity.
`key_frequency_sensitivity.csv` reports each final-radius band separately for
each sample and mode under all starts, successful unmodified terminal LP,
both paired LPs successful, both paired preparations retry-free, and observed
full rank. `stdout.txt` retains the full command output.

The geometry of the inequality matrix was rebuilt independently without
importing the original LP code, although both calculations use the same SciPy
HiGHS library. The LP bounds each coordinate displacement by 0.35 and sets
the primal and dual feasibility tolerances to 1e-9. The clipped calculation
replaces each negative gap by zero; it does not physically move a particle or
repair its radius. All 12,000 clipped LPs have increments below 5e-8, while
the unmodified LP is reported infeasible for 3 and 8 no-pair endpoints in
samples 0 and 1, respectively. These are floating-point, bounded tangent-LP
results, not certificates of physical jamming.

Rank is the numerical rank of an approximate near-contact normal matrix, with
gap threshold 2e-5 and singular-value threshold 1e-6. A rank-deficient matrix
exposes first-order candidate degrees of freedom and may include rattlers; it
does not prove a finite nonlinear motion. The four-decimal position/contact
keys can split a continuous family, so their frequency variances and singleton
counts are diagnostics for the chosen key, not exact attraction-basin volumes.
Full-rank filtering changes the population and is a sensitivity check, not a
correction for sampling bias.
