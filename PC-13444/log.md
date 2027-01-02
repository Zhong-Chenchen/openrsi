# PC-13444 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:18:50.785222+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-013444/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. 

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round1701`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round1701/refresh-20270101T171842Z`, `research/submission-refresh/round17/related/PC-13444.json` and the adjacent sources request log.

## 2027-01-01T18:11–18:20 UTC · Independent map reconstruction and scoped simulation

Read `research/submission-refresh/round1701/refresh-20270101T171842Z/join.txt`, `pc-13444.html`, `research/submission-refresh/round17/related/PC-13444.json`, `research/control/r17-13444-inputs.txt`, `research/submission-refresh/round17_data.py`, both papers' local text, the saved manifest and the authors' `CMBanom.py`, `3_compute_stats_sims.py`, `4_compute_stats_real.py`, data README files, and the ELC cleaning notebooks and template header. Inspected `PC-91726/issue.md` for issue format. `bs4` was unavailable for the system Python; `rg` on the downloaded HTML provided the relevant verbatim problem instead. The current authors' map name order differs from the saved array and Table 1 order; direct SQO reconstruction establishes the order used here.

Used `python3`. An initial `python -m pip install --target /tmp/pc13444-deps healpy astropy` failed in the sandbox because DNS was unavailable. Repeated with escalated network permissions and the same arguments, successfully installing healpy 1.20.1, astropy 6.1.7 and NumPy 2.2.6 in the private `/tmp/pc13444-deps` target. Pip reported unrelated dependency conflict warnings for packages elsewhere in the existing environment. The actual run uses that target through `PYTHONPATH` and uses the existing SciPy 1.14.1.

Reproduced all three 100,000-simulation sets with `np.loadtxt` and `SQO_real.npy` with `np.load`. An initial code run failed because the script named the 1% mask `1percent_mask_v9.fits`; the file provided by the authors is `1percent_mask.fits`. Corrected the path. Ran an exploratory 100-draw job to validate map reconstruction. Wrote the two-statistic calibration so the full-sky reference SQO distribution is independent of the joint simulations. The calibration is conditional on the finite reference array, as described in the methods.

Final calculation, from the project root:

```sh
PYTHONPATH=/tmp/pc13444-deps MPLCONFIGDIR=/tmp/pc13444-mpl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -u PC-13444/submission/analysis.py --data research/submission-refresh/round17/sources/cmb --sims 100000 --seed 13444 > PC-13444/check_output.txt
PYTHONPATH=/tmp/pc13444-deps MPLCONFIGDIR=/tmp/pc13444-mpl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 PC-13444/submission/verify.py
```

Appended the verification output to `check_output.txt`. The 24 reconstructed SQO values reproduce the reference to eight displayed decimal places; the rotation errors are < 3e-16 and both random-direction searches agree to 3e-6 in relative objective. The baseline and new two-statistic results, and the limitations of the binomial intervals, are described in `submission/method.md`.

Data integrity checks used `python PC-13444/submission/fetch.py --data /tmp/pc13444-data --cache research/submission-refresh/round17/sources/cmb`, which copied and verified all 15 pinned inputs. A direct network test `python PC-13444/submission/fetch.py --data /tmp/pc13444-download` failed due to sandbox DNS; repeated with escalated network permissions, it downloaded and verified every input. No data source or package was modified outside the disposable `/tmp` locations. The issue draft has not been published.

## 2027-01-01T18:21–18:23 UTC · Clean archive replay

Created a clean archive from the committed files and reran the complete 100,000-sky calculation against the independently downloaded and checksum-verified public input tree:

```sh
mkdir -p /tmp/pc13444-replay
git -C PC-13444 archive HEAD | tar -x -C /tmp/pc13444-replay
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/pc13444-deps MPLCONFIGDIR=/tmp/pc13444-mpl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -u /tmp/pc13444-replay/submission/analysis.py --data /tmp/pc13444-download --sims 100000 --seed 13444 > /tmp/pc13444-replay-output.txt
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/pc13444-deps MPLCONFIGDIR=/tmp/pc13444-mpl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 /tmp/pc13444-replay/submission/verify.py
python3 /tmp/pc13444-replay/submission/fetch.py --data /tmp/pc13444-download
```

The analysis portion of the archived `check_output.txt` matched the clean replay byte for byte. The archived verifier reproduced its three recorded results and the downloader rechecked all 15 input hashes. After adding this replay entry, the calculation, verifier, outputs, data manifest and issue draft remain identical to those tested from the archive.

## 2027-01-01T18:34–19:01 UTC · Conditional shape and independent audit

Added an exact full-sky relative-orientation calculation with both observed multipole shapes held fixed, plus a joint minimum-rank calibration from the 100,000 Gaussian simulations. The Majorana direction's third component was changed from `|z|²-1` to `1-|z|²` to put multipole vectors and angular-momentum axes in the same coordinates. A common reflection left the prior scalar SQO values unchanged, but the correction is necessary when comparing directions from the two constructions. All eight quadrupole axis/normal identifications are now checked.

The empirical reference-tail implementation previously formed `1 - index/100000` for simulation values but formed the observed tail as a count divided by 100000. Floating-point rounding treated equal empirical ranks inconsistently at 143 GHz. Forming integer exceedance counts first changes the 143 GHz selected count from 106/100000 (0.1060%, 95% interval [0.0868%, 0.1282%]) to 110/100000 (0.1100%, [0.0904%, 0.1326%]). The old result is also retained in the preceding commit's `check_output.txt`. The 94 GHz count remains 160/100000. The new exchangeable minimum-rank result is 171/100001 for 94 GHz.

Read the three pinned neighboring README files `i11722-README.md`, `i11508-README.md`, and `i11721-README.md` in `research/submission-refresh/round17/sources/pinned`. Their links and scope comparison are in `submission/method.md`. These readings do not independently reproduce their results.

Replayed the final three programs from the PC-13444 directory, concatenating stdout in this exact order:

```sh
PYTHONPATH=/tmp/pc13444-deps:submission MPLCONFIGDIR=/tmp/pc13444-mpl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/analysis.py --data /tmp/pc13444-data --sims 100000 --seed 13444 > /tmp/pc13444-main-final.txt
PYTHONPATH=/tmp/pc13444-deps:submission MPLCONFIGDIR=/tmp/pc13444-mpl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/shape.py --data /tmp/pc13444-data > /tmp/pc13444-shape-final.txt
PYTHONPATH=/tmp/pc13444-deps:submission MPLCONFIGDIR=/tmp/pc13444-mpl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/verify.py > /tmp/pc13444-verify-final.txt
cat /tmp/pc13444-main-final.txt /tmp/pc13444-shape-final.txt /tmp/pc13444-verify-final.txt > check_output.txt
python3 -B submission/fetch.py --cache ../research/submission-refresh/round17/sources/cmb --data /tmp/pc13444-cache-validation
```

All commands succeeded. The last command copied to a fresh tree and verified all 15 sizes and hashes offline. The shape program compared analytic marginal and union tails against one million independently sampled uniform directions for all eight maps, and integrated the cap overlap independently. The fixed-shape 94 GHz union is 1.802165%, and the independently sampled union is 1.79510%. The issue remains an unpublished draft.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:51.389067+00:00 returned the following direct solution issues for this problem: none. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 13444
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:15.303788+00:00. Listed accepted results at that snapshot were none. See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 4 commands reproduced 1 stored output file(s) at the reviewed revision.
