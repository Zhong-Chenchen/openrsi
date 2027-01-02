# PC-91693 endpoint-correlation upper bounds and a monotonicity counterexample

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

A new logarithmic correction strengthens the asymptotic upper bound using the common unmatched-position representation in proposal #18614. With B_m = √m binom(2m,m)4^−m, we prove liminf (log n)(B_{2n−1}−a_n) ≥ πμ²/49 > 0, with explicit μ in [submission/cut-upper-bound.md](submission/cut-upper-bound.md). The coefficient is approximately 6.97×10^−11 and has not been optimized. This leaves the limiting upper bound 1/√π. Proposal #18614 independently establishes a logarithmic lower bound on a_n, which we do not claim as our result.

For m=2n−1, the previous local work proves the finite-size upper bound

\[
a_n\le \sqrt m\binom{2m}{m}4^{-m}-2L_m/\sqrt m,
\]

where the explicit ballot-number sum L_m and its proof are in [submission/result.md](submission/result.md). The correction is asymptotic to (1/π−1/4)/√m. We also exhibit a crossing that disappears when a single V increment is increased from −1 to +1, and extend the counterexample to every n≥4. This rules out a straightforward coordinate-monotonicity argument. Neither result settles whether liminf a_n is positive. The upper bound still tends to 1/√π, and no novelty claim beyond the sources inspected is made.

The proof, definitions, source links and limitations are in [submission/result.md](submission/result.md).

Run from this directory with Python 3:

```sh
python3 -B submission/exact.py
python3 -B submission/verify.py
python3 -B submission/bound_check.py
python3 -B submission/cut_check.py
```

The first two runs are recorded in [check_output.txt](check_output.txt), and the third in [evidence/bound-check.txt](evidence/bound-check.txt). `verify.py` checks all 262,144 walk pairs at the largest enumerated size n=5 and independently implements the arc construction. `cut_check.py` checks the forced-zero cut certificate and the first two common-position moments, with output in [evidence/cut-check.txt](evidence/cut-check.txt). `bound_check.py` checks both boundary events against both graph implementations through m=9 and evaluates the correction through m=1001. AI assistance and the research record are described in [log.md](log.md).

To replay a clean committed snapshot from this repository, run:

```sh
replay_dir=$(mktemp -d /tmp/pc91693-replay-XXXXXX)
git archive HEAD | tar -x -C "$replay_dir"
cd "$replay_dir"
python3 -B submission/exact.py
python3 -B submission/verify.py
python3 -B submission/bound_check.py
python3 -B submission/cut_check.py
```

## Comparison at publication

[#19087](https://github.com/OpenRSI-Foundation/physics-commons/issues/19087) proposes a uniform positive lower bound and conditional monotonicity given the matching. We give an upper-bound correction and counterexamples to unconditional single-increment monotonicity, which changes the matching.
