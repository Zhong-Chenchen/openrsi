# PC-1910 · Evidence and reproduction

The [current follow-up](../verification/transfer/README.md) includes graph and composition fits on OQMD, two additional training draws, independent convex-mixture checks on three databases, neighbor replacement and hidden-space separation. [Numerical package and commands](../verification/transfer/DATA.md) · [Independent CSR audit](../verification/transfer_audit/audit-report.md) · [Follow-up submission](../issue-followup.md) · [Study log](../verification/transfer/log.md)

## Earlier comparison

Start with [../README.md](../README.md), then read [../derivation.md](../derivation.md) and [../check_output.txt](../check_output.txt). The primary reproducible command is

    cd PC-1910
    sh scripts/check_pairwise.sh

For the new 5+ result, read [the fresh-seed test](../evidence/audit/fresh-seeds.md) and [the original paired examples and controls](../evidence/audit/quarter-pairs.md). The command `python3 -B scripts/check_new_seeds.py` requires NumPy and checks all saved forecast hashes and the 48 expanded-site predictions for the two nominated pairs. [Complete results](../evidence/audit/fresh-seed-check.txt)

Run the earlier checks from the PC-1910 root

    python3 -B scripts/check_certificate_lock.py
    python3 -B scripts/check_large_gap_frontier.py
    python3 -I -B scripts/quarter_pairs.py

The first command checks U4 and M4. The second computes all 204 fixed half-split intervals in J5, U5 and M5. The third reconstructs those decisions from the original prediction files and scans all three cuts. [Four-element output](../evidence/audit/certificate-lock-check.txt) · [5+ intervals](../evidence/audit/large-gap-frontier-check.txt) · [All cuts](../evidence/audit/quarter-pairs-check.txt) · [Raw MP cross-check](../evidence/audit/mp-witness-check.txt)

The original MP archive and cached training graphs support the geometry replay, full-panel reconstruction and retraining. The official task uses expert review.

## OQMD independent control

The support audit and ridge control are in evidence/oqmd/README.md. The read-only OQMD21 cache supplies 1,004,587 H-free rows, 3,386 repeated 5+ formulas and 12,374 test structures. Coverage has 374 fixed formulas at 20k and 105 at 55k. The first command checks the saved ridge tables offline. The second requires the [prepared OQMD cache](../verification/transfer/DATA.md).

    python3 -B scripts/check_oqmd_ridge.py
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/check_oqmd_geometry.py

The first ridge run indexed test labels before fitting. Its unmodified source and outputs are retained under evidence/oqmd/preread/. The corrected script writes an unlabeled prediction lock before test-label access. The [completed graph and composition experiments](../verification/transfer/README.md) include a separate audit of the source CSV and two more graph training draws.
