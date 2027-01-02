# PC-91711 · Comparing optimized marginal tests

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

The main incremental result is the [exact Bell-diagonal optimization](submission/comparison_18659.md). It identifies an open region separating three specified tests. The underlying conditional inequality also appears in [#18659](https://github.com/OpenRSI-Foundation/physics-commons/issues/18659).

For a pure multiqubit state, independently measure all other A qubits with any rank-one POVM for each A qubit. If the sum of the alpha_W powers of the resulting mean conditional entropies is at most the PC-91711 entropy envelope, the conjectured inequality follows. A simpler sufficient condition is that the sum of those mean entropies is at most the global A entropy. The proof and exact hypotheses are in `submission/solution.md`.

This yields full-Schmidt-rank open sets on every m-by-n cut with m>=2 and n>=m. An explicit 2-by-3 example has nonclassical correlations on both A qubits, Schmidt rank four, an active B3 and an exact rational certificate of its information gap. The unrestricted conjecture remains open. Numerical searches are falsification checks, not proofs.

## Comparison with submission #18659

The later submission #18659 §6 already states the row-wise conditional entropy bound and its A-side sum criterion. Its displayed bound also immediately implies our power criterion. Both earlier Bell-diagonal examples satisfy its sum criterion. The all-product-basis separation from #18638 below remains valid, and #18659 independently gives a separate balanced high-entropy separation from #18638.

`submission/comparison_18659.md` gives exact optimizations for every two-qubit Bell-diagonal marginal and identifies a strict open region where the power test holds, the A-side sum test fails for every POVM, and the #18638 B <= 1 test fails in every product basis. This is a comparison of these particular tests. The power conclusion follows from #18659's stated inequality, and the comparison does not exclude its other conditions or a B-side sum test. An exact rational certificate and separate numerical basis check run as follows:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/comparison_18659_check.py > /tmp/pc-91711-comparison-18659-output.txt
cmp submission/comparison_18659_output.txt /tmp/pc-91711-comparison-18659-output.txt
```

## Comparison with submission #18638

A new exact example separates the criteria on an open set of pure five-qubit states. Its A marginal has least eigenvalue 29/160, so the weighted Gram-minor quantity B of #18638 satisfies B >= 841/800 in every local product basis. A fixed four-outcome nonprojective rank-one POVM on each complementary A qubit satisfies our sufficient condition with margin above 0.024 bits. The states have full Schmidt rank, nonclassical A correlations and a nonfactorizable Schmidt spectrum. An explicit purification also has three numerically verified nonzero cross-pair concurrences. The proof, scope of the comparison and exact checks are in `submission/separation.md`.

Run the new check separately from the PC-91711 directory, using Python 3.10.15 and NumPy 2.0.1:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/separation_check.py > /tmp/pc-91711-separation-output.txt
cmp submission/separation_output.txt /tmp/pc-91711-separation-output.txt
python3 -B submission/separation_independent.py > /tmp/pc-91711-independent-output.txt
cmp submission/separation_independent_output.txt /tmp/pc-91711-independent-output.txt
```

## Reproduce the checks

Run from the study directory with Python 3.10.15 and NumPy 2.0.1. Other versions can produce different floating-point output, so the exact recorded-output comparison is pinned to these versions and the saved BLAS environment.

```sh
PYTHON=/path/to/python ./check.sh
```

For the original scan, which is not rerun by `check.sh`, run the following from the study directory with a single BLAS thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B submission/numeric_scan.py --seed 91711 --haar 5000 --schmidt 3000 --out numeric_scan_output.json
python -B submission/numeric_grid.py
```

The scan output includes timestamps and platform metadata, which vary across runs. Its original output and detailed parameters are retained in `submission/numeric_scan_output.json`, `submission/numeric_scan_stdout.txt`, `submission/numeric_grid_stdout.txt`, and `numeric_log.md`.

`check.sh` regenerates and compares both example outputs, runs an exact rational entropy-gap certificate and checks Wootters concurrence with an independent spin-flip singular-value calculation. Complete output from the pinned environment is in `check_output.txt`. This expert-reviewed problem has no official checker. Exact output comparison can be sensitive to BLAS implementation and floating-point libraries.

## Files

- `submission/solution.md` gives the theorem, proof, examples, limitations, and opened sources.
- `submission/example_*`, `submission/certificate.py`, `submission/independent_check.py`, and `submission/verify.py` reconstruct and verify the examples.
- `submission/numeric_*` and `numeric_log.md` document the separate numerical audit.
- `log.md` preserves the development record, including corrections and failed approaches. `history/` preserves superseded drafts and outputs and is not part of the final claim.
- [Submission summary](issue.md) gives the prior work and scope.

The official problem and source papers are public references identified in the solution. No external source material is required to run the local checks.

## Comparison at publication

Kuang [#19351](https://github.com/OpenRSI-Foundation/physics-commons/issues/19351) treats large symmetric or low-spin-deficit registers. Here we optimize the specified marginal tests on two-qubit Bell-diagonal states and prove strict separation on an open set.
