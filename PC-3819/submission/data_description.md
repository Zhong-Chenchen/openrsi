# Data description and provenance

The source inputs were opened from pinned public URLs and are represented in this release by the derived tables and package-relative source_manifest.json. Full TeX archives, PDFs and extracted paper text are deliberately excluded from the release commit. The portable submission/code/prepare_sources.py entry point accepts one or more --source-dir arguments for a local cache or downloads the exact manifest URLs; submission/code/test_prepare_sources.py exercises the same local mode and failure paths; it verifies SHA-256 before retaining bytes, safely extracts main.tex and apssamp.tex from the two tar archives, and runs pdftotext -layout on the Grier PDF. The numerical replay never reads a parent checkout, user directory or untracked cache.

## 2112.00052 table

The appendix longtable has 118 H-beta observations. Each row contains the compact object name, RA, DEC, redshift, observed-frame log F5100, rest-frame lag with lower/upper and printed symmetrized errors, R_Fe and its error, and the original lag-reference code. The source states that fluxes were converted using H0=70, Omega_m=0.3 and Omega_Lambda=0.7. The replay uses the observed flux, not the printed reference luminosity, and recomputes luminosity at each trial Omega_m. The low/high R_Fe split is at 0.655, giving 59 rows in each group.

## 2512.13345 Average Scheme table

The table is split across two TeX tabular blocks. It contains 113 distinct AGN rows: 100 have F5100, broad-H-beta and narrow-[O III] fluxes; 13 have missing line-proxy values. Every row has corrected redshift, fluxes and asymmetric rest-frame ICCF lag errors. The printed luminosities were calculated with H0=72 and Omega_m=0.3, but they are audit fields only. The replay uses the measured flux columns and recomputes luminosity with H0=70 at every trial point.

## Identity audit

The primary crosswalk contains 39 compact-name matches from name_crosswalk_exact39.json and 11 coordinate-decoded SDSS aliases from coordinate_audit.json. The coordinate audit decodes the later JHHMMSS.ss+DDMMSS.s names and compares them with the RA/DEC in the 2112 rows; separations are 0.00--0.285 arcsec. The IRASF12397+3333 candidate cannot be decoded from its truncated name. Eighteen RM labels and a documented 3C273/PG1226 alias are not accepted in the strict intersection because the later table lacks the coordinates, seasons and original-reference fields needed for the strict identity rule. The paired strict code therefore uses exactly 50 rows; the 18 RM labels are separately verified against Grier Table 1 and form a 68-row cross-season sensitivity set, with maximum old/Grier separation 0.458 arcsec.

## Derived and audit files

- table_2112_118.csv and table_2512_113.csv: parsed rows, including source line numbers and uncertainty fields.
- name_crosswalk_exact39.json: compact-name matches with both redshifts and 2112 reference codes.
- coordinate_audit.json: coordinate-decoded alias checks and angular separations.
- incremental_summary.json: all fit, profile, replacement-order and bootstrap outputs.
- proxy_offsets.txt: direct three-proxy flux-ratio audit on the 100 complete rows.
- offset_canonical.txt: 2112 canonical R_Fe offset regression and Spearman audit.

## Grier Table 1 RM expansion

The 18 RM labels in the later table were joined to Grier et al. Table 1 (arXiv:1711.03114) by RMID. The audit records the Grier SDSS identifier, RA, DEC, redshift, unique 2112 coordinate match, redshift differences and source-reference codes in rm_id_audit.csv/json. All 18 passed. Grier describes SDSS-RM monitoring beginning in 2014 and extending in 2015--2017; the later Average Scheme combines multiple epochs, so these rows are a cross-season sensitivity set. deletion_analysis.json contains the all-SDSS-RM deletion and each original-reference-group deletion.

The requested CDS table1.dat URL returned HTTP 404. Its HTML response and headers remain in the local retained evidence and are recorded by source_manifest.json; the Grier PDF Table 1 is the actual coordinate evidence used.

## Rebuilding the source evidence

From a checkout containing the pinned files in a local directory named CACHE:

    python3 -B submission/code/prepare_sources.py --offline \
      --source-dir CACHE --output-dir submission/data/source_build

Use --source-dir more than once when the two TeX archives and the Grier PDF are separated. Omit --offline only when GET requests to the manifest URLs are allowed. The default build requires 2112.00052.source, 2512.13345.source and Grier arXiv:1711.03114; it emits an archive copy, extracted TeX files, the Grier PDF, pdftotext output and build_manifest.json. A hash mismatch or a missing pdftotext executable is a hard failure and leaves the failed bytes for inspection.

The manifest also records the four primary paper PDFs, the SDSS-RM review text and the unavailable CDS request. The optional --all mode downloads only the four primary PDF URLs; it never treats the 2305.01014 abs-page HTML as extracted text. The CDS 404 is provenance only and is never used as an input. The tracked CSV/JSON tables are sufficient to run the analysis without rebuilding the source bundle. The offline test entry point submission/code/test_prepare_sources.py also checks valid input hashes, rejects a corrupted Grier PDF and rejects an unsafe tar member.

## Release-file policy

The tracked release contains no full source archive, full paper PDF or full extracted paper text. Local caches and source_build/ outputs are ignored by Git. Before publishing, run git ls-files and confirm that only derived tables, code, manifests, logs and concise diagnostic text are present; then run both replay entry points from a copied checkout.
