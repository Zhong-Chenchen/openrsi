# PC-6299 · A bridge for the classical planar Coulomb liquid

The [cross-coupling result](submission/transfer.md) uses a positive-grid fit at Γ=10 and frozen Ewald tests at N=64 and N=100. At N=64, the bridge cuts g RMSE from 0.07544 to 0.03249 at Γ=20 and from 0.18012 to 0.07872 at Γ=60. The independent N=100 chains give g RMSE 0.07724 to 0.02760 at Γ=20 and 0.17221 to 0.06962 at Γ=60. S RMSE drops from 0.10042 to 0.05423 and from 0.24789 to 0.14429 at N=64, and from 0.10071 to 0.04841 and 0.24649 to 0.12394 at N=100. Every measured block improves for each observable under the exact spline audit. The comparison covers all convex weightings of the measured blocks at each fixed dataset. Infinite-system identification and quantum closures remain open.

## Supporting finite-system checks

PIMC tables contain two unpolarized 2D electron-gas states with the same naive
thermal coupling Γ = r_s/Θ = 1 but different reported static structure
factors. At q/k_F=2.41545, the (r_s,Θ,N)=(1,1,14) value is 0.947743, and
the linearly interpolated (4,4,54) value is 0.909191321, giving a difference
of **0.038551679**. This challenges a prediction depending on Γ alone for
these finite data. The particle numbers differ and neither the interpolation
bias nor the first state's finite-size error is bounded, so this is not a
thermodynamic-limit disproof. A second size for the latter state and an
interpolation sensitivity check are provided.

The supporting work reproduces 39 published quantum HNC/STLS/RPA curve-error
rows, solves the classical 2D 1/r HNC equations, and checks a genuinely
two-periodic Ewald/Monte Carlo implementation. The constrained OZ inversion is retained with its unsuccessful and model-dependent attempts. A subsequent SLSQP rerun imposes g(r)≥1e-8 on the fit grid and reaches min(g)=1.0000018e-8 for λ=0.1. An independent paired-block OZ audit excluding k<2 reports a 0.202 RMSE disagreement with the operational bridge over 1.5≤r≤4.0. We therefore report a reproducible cross-Γ transfer improvement while withholding a determined classical bridge claim, a first 2D bridge extraction claim, and an improved quantum closure claim.

The full argument and limitations are in [submission/solution.md](submission/solution.md).
Detailed provenance, source-caption inconsistencies and overlapping curves are
in [literature/FINDINGS.md](literature/FINDINGS.md); the independent
Decimal-based numerical audit is in [quantum/independent/](quantum/independent/).
The [classical HNC](baseline/README.md), [simulation](simulation/README.md),
and [exploratory inversion](inversion/README.md) directories contain methods,
parameters, commands, raw block outputs, unsuccessful attempts, and results.
The chronological research record is [log.md](log.md).

## Reproduction

Use Python 3.10 or later with NumPy 2.x and SciPy, and a C++17 compiler. Set
OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, and MKL_NUM_THREADS=1. The
38 third-party figure tables and two record metadata documents are not
bundled: download and verify them from RODARE using the pinned manifest, or
point the verification script at an existing local copy:

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B quantum/fetch_inputs.py download --dir quantum/inputs
python3 -B quantum/fetch_inputs.py verify --dir quantum/inputs
python3 -B quantum/compare_published.py --input-dir quantum/inputs --output quantum/reproduced_metrics.csv
python3 -B quantum/independent/check_mapping.py --input-dir quantum/inputs --manifest quantum/manifest.json --baseline quantum/baseline_metrics.csv --output-dir quantum/independent/reproduced
PYTHON=python3 sh simulation/run_checks.sh
PYTHON=python3 sh replay.sh quantum/inputs
PYTHON=python3
PYTHONPATH=inversion "$PYTHON" -B inversion/predict_frozen_n100.py --out inversion/results/frozen_n100/report.json
PYTHONPATH=inversion "$PYTHON" -B inversion/check_transfer.py inversion/results/frozen_n100 --predictions report.json
~~~

The downloader checks the deposited sizes and MD5 values plus independently
recorded SHA-256 hashes. It permits changes in mutable metadata such as
download counters only if the pinned file list and checksums remain unchanged.
Complete production-run commands, seeds, block data, HNC and inversion
regeneration commands are in the respective directories.

The comprehensive offline replay described in [check_output.txt](check_output.txt)
uses a verified local input directory and freshly compiled source; it is an
author check, **not** an official Physics Commons checker verdict. This
Founding Collection problem requires expert review. The January 1, 2027 status check at 16:05 UTC found the problem open with no prior submission for this number.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
