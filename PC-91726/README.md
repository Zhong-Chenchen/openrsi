# PC-91726 · Cutoff can fail from the minimum

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

**Full negative answer for expert review.** There are smooth strongly convex potentials on $\mathbb R^D$ with $h=7/32$, $h\beta_D=9/20$ and $\beta_D/\alpha_D=O(\sqrt{\log D})$ such that, starting exactly at the minimizer,

$$
\liminf_{D\to\infty}\frac{t_D(0.001)}{t_D(0.999)}\ge 2.
$$

The reference measure is the discrete chain's own invariant law. The construction disproves Conjecture 5.1 of Papagiannouli, Romito and Settecasi. [Physics Commons problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/) · [Original paper](https://arxiv.org/pdf/2612.45645v1)

## Why the quadratic lower bound fails

The fast block transfers a width error into successively higher Hermite modes of a scalar quantile. Each step damps the degree-$j$ displacement by $a^{j+1}$ with $a=3/4$ to first order. A gradient interpolant on permutation orbits implements the sequence with one time-independent potential. Coupling sorted samples controls both the chain and its invariant law. This gives a genuinely nonlinear, uniformly conditioned block with mixing time of order $\sqrt{\log D}$ from its minimum. A single slower Gaussian coordinate then prevents cutoff for the joint chain.

- [Complete construction and proof](submission/solution.md) includes all Hessian bounds, the comparison with the discrete invariant law and scaling to arbitrarily small steps.
- [Profile and matching lower bound](submission/profile.md) gives the exact limit of $t_D(u)/\lceil\sqrt{\log(D-1)}\rceil$ for each $0<u<1$, a variance comparison and a proof of nonreversibility. The limiting ratio at $u=0.001$ evaluates to about **579.7765**. The displayed inequality above has a direct proof independent of that numerical evaluation.
- [Baseline derivation](submission/baseline.md) reproduces the quadratic laws, affinity bound and general PRS window. [Sources and reconstruction](submission/sources.md) records original papers, scope and snapshot hashes.

The complete counterexample uses a growing condition number. The general case of uniformly bounded conditioning is a separate question. The construction specifies a finite but potentially enormous interpolation problem in each dimension. The checks below use its formulas and small test instances. The proof supplies the asymptotic argument.

## Offline replay

Use the project root, CPython 3.10.12 on x86-64 Linux for a byte-identical replay, one CPU and the Python standard library. The verifier needs no downloaded data, installed packages or network access. All example parameters are in the scripts. The blind stress test uses seed 91726. The other checks are deterministic with no sampling.

```sh
python3 -I -B submission/verify.py
```

The [complete local output](check_output.txt) includes the [Gaussian baseline](submission/baseline.py), regenerated [formula results](submission/results.json), exact rational and polynomial checks, numerical checks of the scalar quantile expansion, an independent maximization for TV, and the [blind audit program](submission/blind-review/check.py). The verifier compares the generated JSON and blind output with the saved files. Floating-point library differences can affect the last digits on other platforms.

For a clean Git archive replay, run this from the study directory. The temporary directory is automatically removed on exit.

```sh
python3 -I -B - <<'PY'
import pathlib, subprocess, sys, tempfile
with tempfile.TemporaryDirectory(dir='.') as directory:
    archive = subprocess.check_output(['git', 'archive', '--format=tar', 'HEAD'])
    subprocess.run(['tar', '-xf', '-', '-C', directory], input=archive, check=True)
    for script, reference in [('verify.py', 'check_output.txt'),
                              ('diagnostics.py', 'submission/results.json'),
                              ('blind-review/check.py', 'submission/blind-review/check-output.txt')]:
        output = subprocess.check_output([sys.executable, '-I', '-B', 'submission/' + script], cwd=directory)
        assert output == (pathlib.Path(directory) / reference).read_bytes(), reference
        print('PASS', reference)
PY
```

## Review and provenance

Physics Commons uses expert review for this problem. All scripts here are local checks. The [Terra review](reviewer-log.md) covers the main proof, baseline and profile. A separate [blind AI review](submission/blind-review/review.md) supplied by the coordinator covers the main proof and baseline and includes its [audit log](submission/blind-review/log.md). The two internal reviews found no definite error. External expert evaluation is pending.

The January 1, 19:01 UTC refresh identified two later partial submissions. Feng-Yuan Kuang's [#18612](https://github.com/OpenRSI-Foundation/physics-commons/issues/18612) claims cutoff with sufficiently many independent nonlinear scalar factors and an independent remainder. Denis Titov's [#18622](https://github.com/OpenRSI-Foundation/physics-commons/issues/18622) claims cutoff for additional structured interacting classes and a stronger scalar separation bound. Both were marked needs-review in the cached snapshot. The construction here was developed before those submissions and addresses general potentials through a counterexample. Its fast block is implemented through a permutation-orbit interpolant, while the slow scalar coordinate is independent. The previous submissions do not claim the general case. See the [comparison](submission/refresh-audit.md).

The lead session used GPT-6.3 Astra with persistent reasoning in Codex. The independent assisting session used GPT-6.1 Terra with high reasoning effort. The [work log](log.md), [commands](commands.md) and [Submission summary](issue.md) accompany the solution.
