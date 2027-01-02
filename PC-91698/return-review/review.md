# Independent review of the exact return theorem

Reviewed the local original problem in `research/submission-refresh/round1702/refresh-20270101T190115Z/issues-91698.json`, pinned #18623 in its `pinned/18623.md`, and `PC-91698/submission/{proof.md,comparison_18623.md,exact_return.md,check.py,compare_18623.py,exact_return.py}`. The original problem uses odd bonds first, even bonds second, modulo even translations. Its coefficients are real and concern phase one. The claimed phase-uniform statement naturally uses the complexified coefficient space, as in #18623, and the phase-one extremizer can be chosen real.

## Findings

I found no mathematical counterexample or unfilled step that invalidates the theorem. The finite diagnostics below support the small-cutoff statements. They do not prove the theorem for arbitrary length. This is an independent review, not a replacement for specialist scrutiny.

For odd L, the proof's equality case is sound. For m=(L+1)/2, the wedge has span at least 2(2m-1)=2L. The single even-CZ layer expands an odd-length cutoff interval by at most one site, so both transformed strings have length at most L+1 and the wedge has span at most 2L. Equality forces both widths to be L+1 and forces the determinants of the coefficient pairs at both corresponding ends to be nonzero. Each width-L+1 output must have a newly created endpoint, carrying (x,z)=(0,1). At the corresponding end of the first string the endpoint determinant forces x=1. Under M(x,z)=((u^-1+1+u)x+z,x), such an endpoint generates a unique new x=1 one site farther out at every forward step. Thus the corresponding endpoint of the final string has x=1, a contradiction. Corresponding ends need not occupy the same absolute site. Independent translations affect the wedge by a monomial only, and do not affect its span or the endpoint argument.

For the witness, M^k(0,1)=(p_k,p_{k-1}) has X endpoints at +/- (k-1), and M^-k(0,1)=(p_k,p_{k+1}) has Z-only endpoints at +/-k and X at the adjacent inward sites. Applying the even CZ matching yields widths 1 for k=0 and 2|k| otherwise, with the k=1 overlap handled by simultaneous CZ action. U=C_e M^2 C_e therefore moves s_j=C_e M^j(0,1) to s_(j+2), so j=-m,-m+2,...,m gives m+1 successive classes at cutoff L, m=floor(L/2). The wedge lower bound excludes an orbit returning to the same class at any positive period.

The full-space residual calculation keeps the two output boundary contributions. In an infinite signed-permutation orbit, a cutoff-induced connected run of K consecutive vertices contributes the K-by-K compression of (T-lambda)^*(T-lambda), with diagonal 2 and unit-modulus nearest-neighbor entries for |lambda|=1. A diagonal phase change gives the Dirichlet path Laplacian, whose least eigenvalue is 4 sin^2(pi/[2(K+1)]). Distinct runs have no off-diagonal coupling in this quadratic form, including runs separated by exactly one outside vertex. The sine vector on a longest run attains the claimed value. Uniform on-site conjugation intertwines both the period and all length projections, so it transfers the return identities and the minimum, including its extremizer. For L=1,2,3,4 the predicted residuals are sqrt(2), 1, 1, and 2 sin(pi/8), respectively.

The binary check implements the first odd gate layer followed by the even layer, and independently compares this action to C_e F^2 C_e on all enumerated inputs. The gate comparison checks the common on-site conjugation to #18623's ordered SWAP CZ (H tensor H) using integer-valued complex arithmetic within an exactly representable range. Clifford signs are omitted in support enumeration, which is sufficient for path lengths; the residual proof accounts for signs by phase changes on an infinite orbit.

## Diagnostic commands and results

All paths below are relative to `<workspace>` unless a working directory is given.

- `pwd && rg --files PC-91698 research/submission-refresh/round1702/refresh-20270101T190115Z | head -100` listed the local materials.
- Read the four proof and issue files using `cat PC-91698/submission/exact_return.md`, `cat PC-91698/issue.md`, `cat research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18623.md`, and `cat PC-91698/submission/exact_return.py`.
- Read the remaining proof and checks with `cat PC-91698/submission/proof.md`, `cat PC-91698/submission/comparison_18623.md`, `cat PC-91698/submission/check.py`, and `cat research/submission-refresh/round1702/refresh-20270101T190115Z/issues-91698.json`.
- From `PC-91698/`, `cat README.md` and `cat submission/compare_18623.py` inspected the invocation instructions and implementation.
- From `PC-91698/`, `python3 -B -I submission/check.py` passed 8,190 input instances across cutoff 1 through 6 and checked the two-layer decomposition.
- From `PC-91698/`, `python3 -B -I submission/compare_18623.py --max-length 7` passed the gate identity and enumerated cutoffs 1 through 7. It found last-return values 0,1,1,2,2,3,3 and maximal consecutive runs 1,2,2,3,3,4,4. Displayed optimal residuals were 1.414213562373, 1, 1, 0.765366864730, 0.765366864730, 0.618033988750, 0.618033988750.
- From `PC-91698/`, `python3 -B submission/exact_return.py` passed for both origin parities, exponents -256 through 256, and cutoffs 1 through 513.
- The extra invocation `python3 -B -I submission/exact_return.py` failed with `ModuleNotFoundError: No module named 'check'` because isolated mode excludes the sibling module path. The README correctly documents this witness command without `-I`; the documented command passes.
