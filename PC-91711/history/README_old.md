# PC-91711 partial solution: recursively classical A flags

This repository contains a proved arbitrary-size family at the conjectured exponent alpha_W and a separate numerical falsification audit. The full arbitrary-state conjecture remains open.

The proved family consists of pure states whose A-side reduced state can be recursively block-diagonalized on one qubit at a time. At each branch the next qubit and basis may be chosen adaptively. Defining the row costs

    R_i = (sum_j E_F(rho_{A_i B_j})^alpha_W)^(1/alpha_W),

we prove sum_i R_i <= S(rho_A). The focal-qubit EOF monogamy theorem gives R_i<=1. Convexity of two-qubit EOF and Minkowski's inequality transfer all unpeeled rows to conditional pure branches, while the block-diagonal entropy chain rule pays the peeled row by its binary flag entropy. The convex-allocation inequality then gives the PC-91711 envelope.

The class includes every pure state with rho_A diagonal in a product basis, arbitrary B-side Schmidt vectors, arbitrary n, and Schmidt rank up to 2^m. The explicit 3-by-3 example has Schmidt rank four, five nonzero cross-pair EOFs with overlapping rows, and a non-factorizable four-point Schmidt spectrum, so it is outside the independent paired-product family.

## Reproduction

Use the pinned environment requested by the project. The scripts use one BLAS thread.

    cd <repository-root>
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    ~/.conda/envs/swift/bin/python -B baseline.py
    ~/.conda/envs/swift/bin/python -B example_classical_schmidt.py
    ~/.conda/envs/swift/bin/python -B submission/verify.py

The independent numerical audit can be regenerated with

    ~/.conda/envs/swift/bin/python numeric_scan.py --seed 91711 --haar 5000 --schmidt 3000 --out numeric_scan_output.json
    ~/.conda/envs/swift/bin/python numeric_grid.py

The scan is a falsification search. It is not used as a proof. Full stdout and metadata are retained in numeric_scan_stdout.txt, numeric_grid_stdout.txt and numeric_log.md.

## Files

- submission/solution.md contains the theorem, proof, scope and sources.
- submission/example_classical_schmidt.py and example_output.txt reconstruct the nontrivial high-rank example.
- submission/verify.py is an independent consistency check for alpha_W, the example, and the recorded numerical audit.
- submission/numeric_scan.py, numeric_grid.py and JSON/text outputs contain the fixed-seed scan.
- check_output.txt records the exact local verification output. This Founding problem has no official checker.
- log.md records commands, timestamps, versions, attempts, limitations and the numerical correction to floor handling.

## Sources actually opened

- Dong, Aziz, Song, Ye and Wang, Revealing Entanglement Across Multiqubit Bipartitions with Two-Qubit Measurements, arXiv:2612.28570. https://arxiv.org/abs/2612.28570
- Wootters, Entanglement of Formation of an Arbitrary State of Two Qubits, arXiv:quant-ph/9709029. https://arxiv.org/abs/quant-ph/9709029
- Dong, Song, Ye, Adesso and Wang, Entanglement Cost of an Arbitrary State of Two Qubits, arXiv:2611.40180. https://arxiv.org/abs/2611.40180

## Scope and limitation

This is a partial result. It does not prove the conjecture for arbitrary pure states, and no numerical result is presented as a proof. The only imported theorem is the alpha_W focal-qubit inequality from arXiv:2612.28570. The issue should therefore be submitted as a partial result with expert review.

