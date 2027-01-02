# Exact gate comparison and a sharper return bound

This note supplements `proof.md`. It compares the submission pinned locally as #18623 and retains its definitions of circuit period, even-translation quotient, and `G_* = SWAP CZ (H tensor H)`.

## The two gates

Put `S=diag(1,i)` and `V=H S S H S H`. With `G=C(R tensor R)C`, `C=CZ` and `R=H S`, direct matrix multiplication gives

    (V tensor V) G (V tensor V)^dagger = -i G_* .                       (1)

The accompanying script checks (1) with Gaussian integer arithmetic, clearing the normalizations of the Hadamard matrices. The phase cancels in conjugation. The same `V` acts at every site and hence conjugates each circuit layer, every period, and every even-translation class space. It preserves support lengths and their coefficient norms, including for complex coefficients. Thus the two gates have unitarily equivalent period operators with the length projections intertwined. This equivalence also maps the uniform on-site conjugate family in `proof.md` into the corresponding family around `G_*`.

In particular, the earlier full `ell^2` absence and order `1/L` residual are already consequences of #18623, which proves the stronger phase-uniform return and perturbation estimates, and also gives an ambient Haar tail bound. The present contribution relative to #18623 is the more explicit return bound below and the exact finite-cutoff computation. Neither establishes its unresolved generic exponential-tail claim.

## Improved last-return bound

Use the notation and wedge lemma of `proof.md`. Suppose two length-at-most-`L` strings occur `m>0` periods apart. Set `v=C_e s`, `w=C_e U^m s` with arbitrary independent translations of the two representatives. Then `w=M^(2m)v` up to a monomial. Each of `v,w` has length at most `L+2`.

If `L` is odd, both ends of an interval cannot simultaneously face outward across even bonds. Hence `v,w` each have length at most `L+1`, so the wedge span is at most `2L`.

If `L` is even and at least one of `v,w` has length at most `L+1`, the wedge span is at most `2L+1`, the sum of the lengths minus two. Otherwise both have length exactly `L+2`. At each new endpoint the X-bit is zero because the CZ layer adds only Z-bits on initially empty sites. For both vectors the X components therefore vanish at both endpoints. Each wedge product has minimum exponent at least one above the sum of the two left endpoints and maximum at least one below the sum of the right endpoints. Its span is at most `2L`, even if the wedge cancels at further coefficients.

In all cases the lower bound `span(v wedge M^(2m)v) >= 2(2m-1)` from `proof.md` yields

    m <= floor((L+1)/2).                                               (2)

Consequently `P_L U^m P_L=0` for `|m|>floor((L+1)/2)`. This is valid also for negative times by adjunction. It is a stricter explicit last-return bound than `|m| >= L+5` in #18623 for every `L>=1`. Compared with the earlier local proof it improves the bound by one period at even `L`. It implies, for every unit phase `lambda`,

    ||(U-lambda)v|| >= 2 sin[pi/(2(floor((L+1)/2)+2))] ||v||,
    whenever v = P_L v.                                                 (3)

Indeed each orbit meets the length cutoff inside an index interval of at most `floor((L+1)/2)+1` positions. The Dirichlet path estimate in `proof.md` applies, and multiplication of orbit coefficients by powers of `lambda` removes the phase.

## Exact finite-L residual by a finite graph

For any specified `L`, form a directed graph with the `6*4^(L-1)` Pauli classes of length at most `L` as vertices. Draw an edge `a -> b` exactly when one application of `U` maps `a` to `b` up to Pauli sign and `b` also has length at most `L`. Each vertex has at most one predecessor and one successor, and there are no cycles by (2). Thus the graph is a disjoint union of finite directed paths. Let `K_L` be its longest path measured in vertices. It can be calculated by exhaustively generating these finite classes and their one-step images, with no truncation of the output used to define the residual.

For every unit phase `lambda`, the exact optimal residual is

    min_{v=P_L v, ||v||=1} ||(U-lambda)v||
        = 2 sin[pi/(2(K_L+1))].                                       (4)

The reason is that the full residual quadratic form is the orthogonal sum, over graph paths, of Dirichlet tridiagonal matrices with diagonal 2 and phase-adjusted off-diagonal entries of absolute value 1. The smallest eigenvalue decreases strictly with path length. Choosing the sine eigenvector on a longest path attains (4), including all output coefficients outside the cutoff. Finite enumeration below produces exact `K_L` and last-return integers. Decimal residuals are numerical displays of the exact trigonometric values.

| L | last return | K_L | exact residual |
|---|---:|---:|---|
| 1 | 0 | 1 | sqrt(2) |
| 2, 3 | 1 | 2 | 1 |
| 4, 5 | 2 | 3 | 2 sin(pi/8) |
| 6, 7 | 3 | 4 | 2 sin(pi/10) |

The later [all-length theorem](exact_return.md) proves this pattern and sharpens the odd-length bound. Equation (4) is an exact finite algorithm for every specified `L`, rather than a closed formula for `K_L`. The previous `check.py` and its output are preserved.

Run from `PC-91698/`:

```sh
python3 -B -I submission/compare_18623.py --max-length 7
python3 -B -I submission/check.py
```

The first command's separate result is `comparison_output.txt`. The second reproduces the historical `check_output.txt`. Both scripts use only the Python standard library. The pinned #18623 text was read from `../research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18623.md`.
