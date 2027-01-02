# PC-91698 · Square-summable charges at a Clifford brickwork gate

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

A comparison with submission #18623 shows that its reference gate is exactly this gate after a uniform on-site Clifford conjugation and a global phase. Consequently, #18623 already implies the square-summable absence and order-`1/L` estimate described below. We obtain the exact last return floor(L/2) and the exact optimal residual at each L. The [new proof](submission/exact_return.md) sharpens the [comparison estimate](submission/comparison_18623.md) and constructs a maximizing run for every cutoff.

For the explicit two-qubit gate `G=C(R tensor R)C` from De Roeck, Hannani and Mehta, the induced operator on the problem's Hilbert space of Pauli strings modulo even translations has no nonzero square-summable fixed vector. This includes every exponentially decaying charge. The same holds after an arbitrary uniform on-site change of basis and an overall gate phase.

The least full-space residual norm of a unit vector of length at most L at any unit phase is exactly 2 sin(π/(2(floor(L/2)+2))). In particular, the sharp asymptotic is π/L. The proof uses a Laurent wedge and maximal-speed endpoint propagation, followed by an explicit extremizer.

This is a partial result for an exceptional family of gates. The problem asks about Haar-almost-every gate, which is not resolved here. The paper proves finite-support absence at this gate and almost everywhere, but leaves quasilocal charges open. See [the complete proof](submission/proof.md) for the new statement, the exact norm, quantifiers and limitations.

The code makes a separate exact binary-Pauli check of the brickwork decomposition and length bound through `L=6`. It omits Pauli signs, which do not affect the support tests. The arbitrary-length conclusions follow from the proof, not from enumeration. There is no official checker for this expert-reviewed problem.

Reproduce the diagnostic from `PC-91698/` with

```sh
python3 -B -I submission/check.py
```

The complete output is in [check_output.txt](check_output.txt). The script uses only the Python standard library. The research record, including exploratory commands and unsuccessful attempts, is in [log.md](log.md).

Sources opened include [the original paper](https://arxiv.org/abs/2612.44921), [PC-91698](https://openrsi.foundation/openrsi-physics/commons/p/PC-091698/), and [proposal #17956](https://github.com/OpenRSI-Foundation/physics-commons/issues/17956). Related records [PCR-8731](https://openrsi.foundation/openrsi-physics/commons/r/PCR-8731/) and [PCR-11999](https://openrsi.foundation/openrsi-physics/commons/r/PCR-11999/) concern different questions.

Run the separate gate comparison and exact residual diagnostic with `python3 -B -I submission/compare_18623.py --max-length 7`. Its output is [comparison_output.txt](comparison_output.txt). For arbitrary `L` the graph algorithm is exact but exponentially large. The all-length proof supplies the closed formula. Run `python3 -B submission/exact_return.py` to check the witness construction for both origins and all cutoffs through 513. See [the recorded output](exact_return_output.txt).

The [independent return-time audit](return-review/review.md) checks the odd-length equality case, two-layer convention, extremizer and phase-dependent full-space norm. Its diagnostic commands and the extra isolated-mode import failure are preserved with the review.

## Comparison at publication

Kuang [#19309](https://github.com/OpenRSI-Foundation/physics-commons/issues/19309) proves a gap at bounded occupied-cell count with arbitrary spatial gaps for Haar-almost every gate. Our sharp constants concern finite interval length at the specified Clifford gate.
