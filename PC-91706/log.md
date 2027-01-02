# PC-91706 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:18:02.698618+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091706/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17966.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91706.json` and the adjacent sources request log.

## 2027-01-01T18:31–18:36Z · Independent local study

The official join.txt, founding record, #17966 discussion and both cited papers were read from `research/submission-refresh/round17/refresh-20270101T171655Z/` and `research/submission-refresh/round17/sources/`. The prior search at 17:18Z found #17966 only and no direct accepted solution. PCR-16062 concerns another problem, steady vortex ring topology. It was reviewed as background and is not invoked for the proof. The first paper supplies all-time concentration and O(1) propagation error, but not the proposed cancellation. The second studies a special family with a different variational constraint and does not construct an admissible matching pair with separated long-time speeds.

Commands used to inspect the snapshots included `cat .../related/PC-91706.json`, `cat .../issues-91706.json`, `cat .../discussion-17966.json`, `cat .../sources/pinned/i16062-README.md`, `sed -n '65,170p;1150,1172p' .../sources/2602.20131.txt`, `sed -n '1,140p' .../sources/2611.32919.txt`, and `cat .../solution.yml`. A Python JSON query of accepted.json returned `[]` for problem 91706. These are archived, timestamped snapshots and not a claim of a later live search.

Explored matching steady states by prescribing the same values of all three invariants. Neither paper gave a ready-made pair satisfying the compact-support hypothesis and showing a nonzero speed difference for arbitrarily late times. This line was not used as a proof. Instead I considered axial reflection and time reversal. It preserves the full energy kernel, M0 and M2, and relates the relevant long-time comparison to the forward/backward speed asymmetry of one evolution. Because median intervals can be nontrivial, the exact reflected lower median is the negative **upper** median. The global concentration ball bounds their interval by 2 sqrt(epsilon), which disappears after division by time. The resulting reduction leaves the question unresolved.

Numerical tooling attempts, verbatim outputs:

    $ python -c 'import scipy,numpy; print("scipy",scipy.__version__,"numpy",numpy.__version__)'
    Traceback (most recent call last):
      File "<string>", line 1, in <module>
    ImportError: No module named scipy
    $ python3 -c 'import scipy,numpy; print("scipy",scipy.__version__,"numpy",numpy.__version__)'
    Traceback (most recent call last):
      File "<string>", line 1, in <module>
    ModuleNotFoundError: No module named 'scipy'

Used Python 3 standard library instead. The first draft of the numeric kernel mistakenly used sqrt(r r') instead of r r' after rewriting the paper's dimensionless angular kernel in dimensional-distance form. That run printed rough kinetic energy 2.150163684. Re-derived the kernel from equation (1.4), corrected the prefactor, and reran. This mistake did not affect the exact reflection argument. The 400000-sample check with seed 91706 and Simpson rule with 10000 subintervals gave the following unedited output, also stored in check_output.txt:

    $ python3 -B submission/check.py
    epsilon = 0.1
    profile integral = 0.148495506776
    beta = 0.130655601710
    radial center = 0.999959169291
    M0 = 1 by normalization
    M2 = a^2 + beta*rho^2 = 1.000000000000000
    support radius bound = 0.058374164042 < epsilon
    epsilon^2 * max(w) = 12.617180475403
    initial medians = 0.033333333333, -0.033333333333
    initial median difference = 0.066666666667
    samples = 400000
    rough K estimates = 2.149941562, 2.149941562
    matched K exactly by reflection = True
    No long-time evolution computed; no verdict on PC-91706.

The common floating-point sample value is not a certified energy enclosure. Exact equality follows from reflecting both arguments of the energy integral. The compact smooth example, exact moment calculation, order of limits and median nonuniqueness are documented in submission/analysis.md. This work is an exploratory reduction, not an asserted grade C or a submission-ready improvement.

Independent validation used Cartesian midpoint integration, rather than the polar integrals in the construction script, and separately checked the physical-distance kernel against (1.4)'s dimensionless form:

    $ python3 -B submission/independent_check.py
    independent midpoint grid = 600 x 600
    disk integral / (pi I0) = 0.999999999999
    beta from disk integral = 0.130655601710
    epsilon 0.01: numerical M2 1.000000000000, support bound 0.005833741632
    epsilon 0.10: numerical M2 1.000000000000, support bound 0.058374164042
    epsilon 0.50: numerical M2 1.000000000000, support bound 0.292687935050
    kernel prefactor residual = 1.091e-11
    PASS: independent moment and kernel checks

These numerical checks are not a PDE evolution or a certified proof. Analytic formulas and assumptions are in submission/analysis.md.

## 2027-01-01T19:01Z · Drift proof, deficit criterion and local consolidation

Added the uniform median drift identity and exterior-impulse reduction in `submission/impulse.md`, and the initial rearrangement-deficit criterion with distinct-shape, exactly energy-matched data in `submission/rearrangement.md`. The all-time support confinement assumption belongs only to the earlier conditional result in `virial/proof.md`. The general equal-energy question remains open when deficits do not tend to zero.

The independent review and its correction history are retained in `defect-review/`. Its requested details are now explicit in the drift proof, including finite-interval compactness, the median projection, the four ordered interaction regions, and the full-product definition of A. The reflected pair in `submission/analysis.md` is an axial translation pair. Translation invariance gives identical forward speeds. Its original unmodified text is retained in `history/reflection-original.md`.

Read Burchard's Theorem 2.10 in `../research/submission-refresh/round17/sources/burchard-rearrange.txt`, lines 723–731. As recorded by the coordinator, the initial curl failed on DNS, an authorized retry succeeded, and the PDF was converted with pdftotext. The corrected review log preserves the earlier source-access misstatement. Two other sources were incorrectly reported as opened in an earlier assistant attempt and have been withdrawn, with no reliance on them here. No independent live novelty search was completed.

Reran the five scripts in the order and with the Python interpreter listed in README. Every command exited successfully, and `check_output.txt` now contains their raw concatenated output. This supersedes the earlier description of that file as holding only the first script's output. The earlier numerical outputs and all research notes remain in place. The calculations provide consistency checks and sampled estimates, not a validated solution of the Euler PDE.

## 2027-01-01T19:34Z · Comparison with issue #18684

The 19:31:04Z refresh contains a later issue opened at 19:31:12Z, [#18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684), and its pinned solution. Its exact all-time concentration and radial-annulus hypotheses, shared median baseline, mixed-centroid identity and relationship to the local initial rearrangement criterion are recorded in [comparison-18684.md](comparison-18684.md). The issue was not included in the earlier 17:18Z search or the 19:01Z local consolidation. The new comparison does not prove strict inclusion of the classes or settle the general problem. The local unconditional impulse-centroid law and median drift identity remain analytic claims requiring expert review. The original dated entries remain unchanged.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:58.578761+00:00 returned the following direct solution issues for this problem: #18684. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91706
```

## 2027-01-01 20:00–20:27 UTC · Later overlap and terminal reconstruction

At 20:00:04 UTC the all-state check recorded #18684 and #18690, with no accepted entry or direct research-thread match. The source commands were run from the parent workspace.

~~~sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_late.py
~~~

Read [the fixed #18690 manuscript](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/d451668d6e8f9c9777a8180402f6bee63217d428/pc-91706/proof.md) through §5. Its time-averaged small-disk criterion, centroid law, rearrangement argument and exact comparator cover much of the earlier local result. Its §5 matching construction supplies the necessity direction for the universal reduction. The new claims address terminal measurements and intermediate length scales.

The [mesoscopic study log](mesoscopic/log.md) records a discarded algebraic rephrasing, the layer integral, the cutoff correction and the exact planar formula. An independent review checked both ordered core–exterior products and reintegrated the annulus interactions. The static example only tests the coefficient. In the first rerun with system Python the first three baseline scripts succeeded, the fourth failed for lack of SciPy and the fifth was skipped. We reran the last two with the recorded Python 3.10.15 scientific environment (NumPy 2.0.1, SciPy 1.14.1), both successfully, and included all five in the clean replay.

At 20:07–20:10 the coordinator derived [terminal reconstruction](submission/ballistic.md). A signed centroid shift alone allows cancellation by distant tails. Freezing the derivative in the symmetrized weak form yields an error controlled by the two derivatives of the axial test. The localized virial correction integrates by parts at cost O(1/(LT)). Initially the target was only a limiting monotone release measure. Using a terminal ramp instead gives a uniform finite-horizon approximation at every fraction of the observation time, with convexity in the limit. A uniform smoothing bound times L on the whole measure fails. Subtracting the test value at the measured endpoint first uses the exponentially narrow concentration disk and the exterior O(1/L) impulse separately. Replacing the measured endpoint by 1 in the ramp itself could cause order-one error.

An adversarial review checked the LTb=4π scaling, the physical-time derivative of the localized correction, the mixed F₂ interaction bound, the corner argument and the order of limits. No specific defect was identified on those inputs. This leaves the analytic Euler estimates and their use for general data for expert verification.

Commands from this directory, using the scientific interpreter for the examples and the standard library for the two new diagnostics:

~~~sh
python3 -B examples/kernel_check.py
python3 -B examples/radial_energy.py --power 18 --replicates 8
python3 -I -B submission/ballistic_check.py > submission/ballistic_output.txt
python3 -I -B mesoscopic/check.py > mesoscopic/check_output.txt
~~~

[Exact transport checks](submission/ballistic_output.txt) passed for 24 direct/symmetrized flux comparisons, 101 angular means, 405 polynomial equalities, 12,393 ramp values and three decreasing-rate negative controls. The [planar output](mesoscopic/check_output.txt) approaches cost 2γ(1−a) at each of three scales. These checks neither evolve an Euler ring nor demonstrate that an anomalous solution exists. See [DATA.md](DATA.md) for inputs and [README.md](README.md) for all commands. The final coordinator replay from the parent directory is `/usr/bin/python3 -B research/submission-refresh/replay17.py 91706`. The timestamped report and its stdout and stderr files are indexed by the batch log and commit.

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:22.209523+00:00. Listed accepted results at that snapshot were [#18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684), [#18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 7 commands reproduced 3 stored output file(s) at the reviewed revision.
