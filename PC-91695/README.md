# PC-91695 · Translated Reed–Muller branches

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

For any `0 < p < 1/2` and `0 <= q <= p`, each nonzero-syndrome translation of the standard 15-to-1 Reed–Muller protocol, after uniform input-permutation averaging, has strictly larger conditional infidelity than ordinary Reed–Muller on the batch `(q,p,...,p)`. Both possible output logical corrections are covered. The result yields minimax optimality within arbitrary mixtures of input-permuted, Z-translated and output-Z-flipped Reed–Muller branches for every error cap `δ <= 1/7` and every finite spread `r >= 1`. No success-probability floor is needed. An independent sufficient exclusion condition also applies to arbitrary symmetrized postselected branches.

Using the cubic branch classification stated in the problem and a first-acceptance bound from Titov’s [#18655](https://github.com/OpenRSI-Foundation/physics-commons/issues/18655), we also prove minimax optimality among all finite adaptive stabilizer protocols for every probability cap `δ <= 2^-50` and finite spread. Qian’s [#18640](https://github.com/OpenRSI-Foundation/physics-commons/issues/18640) gives `δ<=2^-64`, and #18655 gives the odds bound `δ/(1-δ)<=2^-55`, equivalent to `δ<=1/(2^55+1)`. #18655 also reports a one-percent certificate for a class characterized by marked Paulis and fixed-mark support dimension. This is a **partial result**. The requested one-percent cap remains open. The minimax conclusion uses Yang's previously proved worst-batch formula. Yang also established optimality for a separate, broader family of zero-syndrome triorthogonal protocols.

The proof in [submission/proof.md](submission/proof.md) gives the exact polynomial identities, the branch mixture argument, the general exclusion condition and its limits. The scripts generate the complete 15-bit syndrome-count data directly, so no downloaded dataset is required. `submission/check.py` verifies the new full-range identities with SymPy and checks exact rational examples. `submission/baseline.py` uses only Python's standard library and verifies the one-percent baseline, Bernstein signs and exclusion thresholds. The full captured output is in [check_output.txt](check_output.txt). The independent small-cap arithmetic certificate is [small_cap_check.py](submission/small_cap_check.py), with output in [small_cap_output.txt](small_cap_output.txt). This is an expert-reviewed Founding Collection problem with no official checker, so these self-checks are not an official verdict.

With Python 3 and SymPy installed, reproduce from this directory with

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 submission/check.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 submission/baseline.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 submission/small_cap_check.py
```

The recorded run used Python 3 from the local scientific environment and SymPy 1.13.2. Exact integer and rational arithmetic is used for every assertion.

Sources opened for this work are [the PC-91695 proposal](https://github.com/OpenRSI-Foundation/physics-commons/issues/16489), [Yang, arXiv:2612.45627](https://arxiv.org/abs/2612.45627) and [Gao, Yuan and Yao, arXiv:2612.10263](https://arxiv.org/abs/2612.10263). The work log records prior screening and this session.
