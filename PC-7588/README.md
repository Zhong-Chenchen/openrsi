# PC-7588: host influence on the nearby-supernova intercept

This is a **partial, conditional result**, not a resolution of the physical
intercept question. With 35 matched Cepheid hosts, 73 calibrator light-curve
rows, 277 Hubble-flow rows, the released full covariance and fixed Table D1
Manticore velocities, the calibrator-minus-flow intercept is
**0.122834795 ± 0.031139364 mag**. Keeping the flow redshifts at the released
zHD, removing the published three hosts gives **0.053692846 ± 0.031660610
mag**. The stated errors are conditional GLS standard errors and do not
include a calibrated joint velocity/selection likelihood.

The new result is the exhaustive host-influence calculation. Of all 6,545
three-host deletions, 46 give an absolute contrast below twice its recalculated
conditional standard error, and **all 46 contain N4536**. All 6,545 contrasts
remain positive; the published triple is tenth by increasing contrast. For
C15 central velocities, 6 of 6,545 triples are below the same threshold,
all containing both N4424 and N4536. These are deterministic diagnostics of
one fixed sample and covariance, not probabilities for random deletions.

A deterministic velocity-box audit uses the complete 350-row GLS covariance
and all 35 asymmetric Table D1 Manticore intervals. Its deterministic λ=1 lower bound
is **−0.026486 mag** for the full host set and **−0.056442 mag** after the
published three-host omission. The lower bound reaches zero when the common
interval scale is λ=0.809920 and λ=0.480183 respectively. The full-host upper
endpoint is unbounded because the N4424 high endpoint produces a non-positive
corrected redshift for 2012cg. This is a deterministic marginal-interval
sensitivity result, not a joint velocity posterior.

Velocity propagation is a separate sensitivity analysis. It shares each
host's velocity among its light curves, uses the asymmetric Table D1 velocity
quantiles and explicitly varies unmeasured common correlation. A volume and
magnitude-selection calculation is presented separately and is **not**
multiplied by the already selection-dependent Table D1 posterior. The D1
SN-selection branch also used overlapping SN magnitudes in its likelihood, so
these pressure calculations cannot be treated as independent-data inference.
They cannot decide whether the true offset is consistent with zero: the joint
field posterior, actual target-selection mechanism, and velocity contribution
to the released covariance are not sufficiently specified here. See [the
answer](submission/answer.md), [derivation](submission/derivation.md), and
[data and sources](submission/data.md).

## Reproduce in a standalone directory

Use Python 3.10+, NumPy 2.x, SciPy 1.14.x, Poppler pdftotext, curl, and
sha256sum. The computations below use one BLAS thread. The source files are
third-party materials and are not redistributed here. The fetchers pin their
versions and verify SHA-256. The PDF extractor rejects a different PDF hash or
an unexpected table layout. The downloaded PDF and generated CSV are local
inputs; do not add them to a public repository without redistribution rights.

    mkdir -p inputs results
    sh scripts/fetch_pantheon_release.sh inputs
    sh scripts/fetch_table_d1_pdf.sh inputs/2509.09665v3.pdf
    python3 scripts/extract_table_d1.py inputs/2509.09665v3.pdf --output inputs/table_d1_velocity.csv
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python3 -B scripts/published_baseline.py --data inputs/Pantheon+SH0ES.dat --cov inputs/Pantheon+SH0ES_STAT+SYS.cov --out results/published_baseline.json
    python3 -B scripts/verify7588_deletions.py --data inputs/Pantheon+SH0ES.dat --cov inputs/Pantheon+SH0ES_STAT+SYS.cov --out results/deletion_replay
    python3 -B scripts/intercept_replay.py --data inputs/Pantheon+SH0ES.dat --cov inputs/Pantheon+SH0ES_STAT+SYS.cov --out results/intercept_replay_new.json
    python3 -B scripts/hierarchical_partial_id.py --data inputs/Pantheon+SH0ES.dat --cov inputs/Pantheon+SH0ES_STAT+SYS.cov --velocity-table inputs/table_d1_velocity.csv --out results/pressure_replay.json --draws 20000 --seed 7588
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
    python3 -B scripts/velocity_box_worst_case.py --data inputs/Pantheon+SH0ES.dat --cov inputs/Pantheon+SH0ES_STAT+SYS.cov --velocity-table inputs/table_d1_velocity.csv --out results/velocity_box_worst_case.json
    python3 -B verification/velocity_box_independent_check.py > verification/velocity_box_independent_check_output.txt
    python3 -B scripts/check_replay.py --deletion results/deletion_replay/summary.json --intercept results/intercept_replay_new.json --pressure results/pressure_replay.json --published results/published_baseline.json

The separate audit_pantheon.py script can additionally check both release
matrices and duplicated light curves. The fixed verify7588_deletions.py
contains the coordinator's exact central-value audit, uses SciPy, verifies the
two release input hashes, and has no import from this project. It does not
need issue.md. The two independent GLS implementations agree to numerical
precision. [check_output.txt](check_output.txt) contains the clean replay and
comparisons; [log.md](log.md) keeps superseded attempts and failures with
corrections.

Earlier host maps were superseded. The final explicit map is
notes/manticore_cid_map.tsv, independently checked by the exhaustive script;
1999dq and 2007A are outside the 35-host sample. 1999dq is not in N5468: its
catalogue redshift is about 3999 km/s versus 2992 km/s for N5468, and the
events are at different sky positions.

## Sources and prior work

The opened primary papers are Dong et al.,
[arXiv:2610.31181v2](https://arxiv.org/pdf/2610.31181), and Stiskalek et
al., [arXiv:2509.09665v3](https://arxiv.org/pdf/2509.09665v3), together with
the [pinned Pantheon+SH0ES release](https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/README).
The [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-007588/)
and official [accepted-results index](https://openrsi.foundation/openrsi-physics/data/commons_contributions.json)
were read from the coordinator's 2027-01-01 08:27 UTC snapshot. There was no
accepted, recorded, or issue entry for PC-7588 in that snapshot. The search
also returned accepted work on SN age, a brightness step, and host mass;
the index descriptions do not report this 35-host deletion enumeration.
Their linked full materials could not be opened in this restricted run, so
non-overlap is limited to the index descriptions and is not an exhaustive
literature claim. The older posed-source PDF linked on the problem page was
not present locally and could not be opened in this run.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
