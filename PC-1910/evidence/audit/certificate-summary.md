# Same-formula large-gap certificates

The portable checker is scripts/check_certificate_lock.py. It reads only the committed CSV lock evidence/audit/certificate-lock.csv and its SHA manifest. It uses Python's standard library and Decimal arithmetic. It does not import checked_panel, bins, NumPy, SciPy, or any model code. The raw lock export is retained in scripts/export_certificate_lock.py. The complete independent run is evidence/audit/certificate-lock-check.txt and the source-level audit is evidence/audit/certificate-audit.txt.

The fixed support is built from the locked poor counts. U4 and M4 use a training prefix with at most three elements and a test set with exactly four elements. U4 has 82 fixed formulas, 371 low crystals, 300 high crystals and 5,341 ordered low/high pairs. M4 has 335 fixed formulas, 1,030 low crystals, 1,672 high crystals and 97,734 ordered pairs. The test labels are joined from the published JARVIS archive plus unary table for U4 and from the published Matbench MP snapshot for M4. Existing source-audit.txt and the Terra uniform-reference audit verify archive hashes, row IDs, formulas and target joins. The lock stores both the standardized and native JARVIS targets, all row IDs, formulas, site counts, poor counts and graph, composition and frozen predictions at both sizes.

For an eligible pair the target gap is at least twice tau. A single constant assigned to a formula cannot hit both rows under strict absolute error less than tau because the two open tolerance intervals are disjoint. This proves the composition constant baseline has zero possible certificates independently of its fitted outputs. The frozen ridge is retained as a structure-sensitive ridge baseline using frozen features. Its observed certificates are reported by the portable checker but are not used as the structural claim.

| Task | tau | Eligible pairs / formulas / high rows | Graph certificates | Composition constants | Frozen certificates |
|---|---:|---:|---:|---:|---:|
| U4 JARVIS | 0.10 | 41 / 7 / 17 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| U4 JARVIS | 0.05 | 335 / 21 / 113 | 2 / 1 / 1 | 0 / 0 / 0 | 5 / 1 / 5 |
| M4 MP | 0.10 | 91 / 32 / 55 | 2 / 2 / 2 | 0 / 0 / 0 | 4 / 3 / 3 |
| M4 MP | 0.05 | 3,942 / 64 / 600 | 25 / 3 / 10 | 0 / 0 / 0 | 68 / 4 / 17 |

U4 has zero graph certificates at tau=0.10. The two M4 tau=0.10 graph certificates are

- FeMgO6Si2, MProw-120749 to MProw-113160, target gap 0.2273686635 eV/atom. Graph errors at 20k are 0.071701 and 0.097655, and at 55k are 0.006540 and 0.043759.
- O7PrSi2Y, MProw-129873 to MProw-126494, target gap 0.3405715668 eV/atom. Graph errors at 20k are 0.062875 and 0.078083, and at 55k are 0.021729 and 0.024097.

At the fixed half split the 5+ element primary panels have no graph certificate at either tolerance. The [additional quarter cut analysis](quarter-pairs.md) includes a different supported set. U5 has 1 eligible pair at tau=0.10 and 3 at tau=0.05, both with zero graph certificates. M5 has 19 eligible pairs at tau=0.10 and 24 at tau=0.05, also with zero graph certificates. These zero results are part of the main answer. The positive M4 result is a secondary exact-four-element control, and U4 provides a negative companion on the same task boundary.

All labels and forecasts were fixed before this audit. The checker reads labels only from the lock table after the support and prediction rows have been loaded. The source release has rounded formation and relaxed-energy fields and does not expose every DFT convergence setting. Same reduced formulas therefore establish the algebraic baseline comparison, not identical numerical DFT settings. The standardized JARVIS target uses the published relaxed energy per atom minus the published unary reference and is a reference-convention control rather than a new DFT calculation.
