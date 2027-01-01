# Pantheon+SH0ES catalogue and covariance audit

Run UTC: 2027-01-01 (the exact timestamps, command line and interpreter are recorded in pantheon_audit.json). The audit is deterministic and uses only the Python standard library. Re-run from the project directory with:

    python3 -B PC-7588/scripts/audit_pantheon.py \
      --source-dir research/submission-refresh/round11/sources \
      --output PC-7588/audit/pantheon_audit.json

The source snapshot is the public PantheonPlusSH0ES/DataRelease at commit 82af1443540fa9e046c317545c9b93cbbad573f8; the commit metadata is in research/submission-refresh/round11/sources/pantheon-head.json, and every request (including timeout retries) is retained in research/submission-refresh/round11/sources/requests.jsonl (entries 21 and 25--28). The table and covariance hashes are:

The opened public URLs are https://api.github.com/repos/PantheonPlusSH0ES/DataRelease/commits/main (commit metadata) and the pinned raw files under https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/ (the exact filenames and retries are in requests.jsonl).

| file | SHA-256 | bytes |
|---|---|---:|
| Pantheon+SH0ES.dat | 1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8 | 579283 |
| Pantheon+SH0ES_STATONLY.cov | 9f177129a332735d3637affd20054080d5260815f3ca0809120c05b2c902297f | 31827416 |
| Pantheon+SH0ES_STAT+SYS.cov | abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc | 33284960 |

The release README (sources/README, lines 6--12) specifies that the covariance files contain a first-line dimension of 1701 followed by sequential N² entries, that STATONLY retains intrinsic-scatter covariance between light curves of the same SN observed by different surveys, and that STAT+SYS adds SN and Cepheid-host systematics. It also explicitly warns against using the published diagonal error columns in cosmological fits (README, lines 23--29); use the full covariance instead.

## Catalogue structure

The table has 1,701 rows and 1,543 distinct CID values. There are 127 repeated-CID groups: 98 groups have two rows, 27 have three rows, and 2 have four rows (158 extra rows in total). No exact table line is duplicated and no repeated CID has the same IDSURVEY; every repeated group is a distinct survey light curve. Within every repeated-CID group, zHD, zCMB, zHEL, all three redshift errors, VPEC, VPECERR, CEPH_DIST, IS_CALIBRATOR, and HOST_LOGMASS are identical. The survey-specific light-curve standardisation values (m_b_corr, color, stretch, etc.) differ, so collapsing by CID would discard measurements.

The IS_CALIBRATOR flag selects 77 rows from 43 CIDs and 37 distinct CEPH_DIST values. USED_IN_SH0ES_HF selects 277 rows from 238 CIDs. The calibrator and Hubble-flow flags have zero row and zero CID overlap. Five repeated CIDs have mixed Hubble-flow flags across surveys (2001ah, 2002bf, 2006ot, 2007ux, 2008gp), proving that this selection flag is attached to the light-curve row, not a CID-level deduplicated object. The script records the exact row/survey pairs.

An additional coordinate-level check found ten pairs with identical SN RA/DEC but distinct CIDs (the full pairs, survey IDs and peak dates are in the JSON): 2005df/2005df_ANU, 2016coj/SN2016coj, AT2017cfd/2017cfd, 2016ffh/ATLAS16cpu, 2016hpw/ATLAS16dqf, 2012bh/370356, 2016fbk/AT2016fbk, 7876/2005ir, 17186/2007hx, and 580104/1261579. Their peak dates differ by at most about one day, so they are remeasurement or cross-survey naming candidates rather than independent sky positions. The first pair is especially clear: both rows are calibrators at CEPH_DIST=31.4903, use IDSURVEY 50, and have STATONLY covariance 0.01198507. The other nine have zero STATONLY cross-covariance but nonzero STAT+SYS values (0.00023203--0.00245630), so coordinate matching is a necessary audit flag and not a license to merge values without a provenance rule.

HOST_RA and HOST_DEC contain only the sentinels -999 (1,380 rows) and -9 (321 rows); no row has a usable host coordinate. Therefore this catalogue alone cannot identify host-level duplicate galaxies. A host map must be supplied separately, with its own version and hash. CEPH_DIST=-9 occurs in 1,624 rows, as expected for non-calibrators. The release column definitions call CEPH_DIST the Cepheid-calculated host distance and IS_CALIBRATOR the host-distance indicator (README, lines 27--29).

## Covariance checks

Both files parse to 1,701 × 1,701 finite matrices. Their largest triangle mismatch is 3.0×10⁻⁸: zero-based pair (38,95) in STATONLY and (84,97) in STAT+SYS. The parent analysis uses the symmetric mean when a solver requires exact symmetry; the raw files and hashes remain unchanged. Diagonal ranges are 0.00600625--0.38477209 (STATONLY) and 0.00644455--0.39103310 (STAT+SYS). The full covariance has 1,445,842 nonzero upper-triangle off-diagonal pairs; STATONLY has 3,069.

There are 191 unordered pairs of rows sharing a CID. Their covariance values have median 0.00727823 (STATONLY; 182/191 above 10⁻³) and 0.00853093 (STAT+SYS; 184/191 above 10⁻³). The first deterministic 100,000 non-duplicate local pairs have median 0 for STATONLY and 1.0237×10⁻⁴ for STAT+SYS. This directly verifies the README warning: repeated survey light curves are correlated, and a fit that averages or treats them as independent is not the released likelihood.

## Selection and host velocity context

The opened source sources/2509.09665.txt states that the parent SH0ES sample has 37 Cepheid/SN hosts, removes the two most distant hosts because they were observed under a distinct HST programme, and analyses 35 hosts (lines 160--190). It describes apparent-SN-magnitude selection (m_SN<14) and a redshift comparison at cz<3300 km s⁻¹ (lines 239--276), while warning that the actual historical selection may combine magnitude, Cepheid brightness and redshift (lines 295--315). Its Table D1 is therefore a 35-host velocity/distance summary, not a 37-host independent sample.

The opened source sources/2610.31181.txt uses the Pantheon+ full C_stat+syst covariance (lines 181--206), defines D_L(z_HD,z_hel)=(1+z_hel) integral from 0 to z_HD of c/H(z') dz' (lines 158--180), and applies the Manticore host correction z_HD=(1+z_CMB)/(1+V_pec/c)-1 (lines 204--222). It explicitly restricts the corrected analysis to the 35 hosts matched to Table D1. Its leave-out check removes the three high-impact hosts N4424, N4536 and M101 (lines 673--681): the corrected intercept offset falls from 0.125--0.130 mag in the full sample to 0.052--0.056 mag, with quoted significance 1.6σ (forward) and 1.8σ (backward). This is a sensitivity result from that paper, not an independent estimate of the covariance or host distances in this audit.

Limitations: the public Pantheon+ table has no host coordinates or external host-name key, and the Manticore velocity table is not included in this source snapshot. Host-level duplicate matching and velocity-propagation fits therefore require separately versioned external inputs. The audit reports the observable catalogue facts and does not claim an H0 or intercept estimate by itself.
