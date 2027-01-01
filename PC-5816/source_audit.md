# PC-5816 source and host-velocity-dispersion audit

Audit time: 2027-01-01T21:57:08+08:00. I inspected the round-13 local copies and the
acquisition log before using any value below. The 41-object RM sample is the table
labelled `QSO sample of 41 sources with H\alpha and H\beta time delays` in
`2412.19665.source/cosmo.tex` (source lines 284--334 in the extracted text). It uses
peculiar-velocity-corrected redshifts and lists fluxes, luminosities and both rest-frame
lags.

## Public inputs actually opened

The local files below were downloaded from the public arXiv URLs recorded in
`../research/submission-refresh/round13/sources/requests.jsonl`; the SHA256 values are
from that log and were independently recomputed with `sha256sum`. Failed DNS attempts
at 2027-01-01T13:19:33--13:19:36 UTC are retained in the requests log; successful
retries at 13:20:02--13:20:08 UTC are the copies inspected here.

| file | public URL | SHA256 | inspected material |
|---|---|---|---|
| `2412.19665.source` | https://arxiv.org/e-print/2412.19665 | `bbe9384b8e5faf23bc965a3f0771a36f03ae34f0f5d38bbcd016a16efc1839ac` | `cosmo.tex`, 41-source table and sample notes |
| `2411.02488.pdf`/`.txt` | https://arxiv.org/pdf/2411.02488 | `72a82f196058a73c7bd1f41d3b1f4188d581ddb6dcd24f546d3b9a63c1243211` | Table 3 host names/aliases/redshifts and Table 4 stellar-kinematic measurements |
| `1305.2447.pdf`/`.txt` | https://arxiv.org/pdf/1305.2447 | `de4f06718a9a9095cea7ee38a6054c31dc1dd2c4e195e513ca4c1dc21a5cfbe2` | Tables 1 and 6 (coordinates and AGN $\sigma_*$ compilation) |
| `1305.2946.pdf`/`.txt` | https://arxiv.org/pdf/1305.2946 | `312fa61c903735b41864bb590b6f45ba131ed00e2df2fd377e063fb8af1ad58f` | Tables 1 and 4 (H-band/optical dispersions and RM sample) |
| `2602.06116.pdf`/`.txt` | https://arxiv.org/pdf/2602.06116 | `488774994ed39c854011bfa674e0506b7c213b6d1a64bbf04e2aa3996c1846b4` | Table 1 coordinates/redshifts, HST host data; no $\sigma_*$ table in this paper |
| `astro-ph-0610719.pdf`/`.txt` | https://arxiv.org/pdf/astro-ph/0610719 | `8fdef6109e20d259d2a6db66dacb80d6a4aa6298fa864b6bf6cc4ca7b30f5649` | Table 3 direct H-band CO host dispersions |
| `2508.14304.pdf`/`.txt` | https://arxiv.org/pdf/2508.14304 | `4676af7e520a1192f125ab6a49a4dcea60b125942c559821daa2056d8c4fb401` | Tables 1 and 3 KCWI IFU stellar/gas dispersions |

Reproducible read commands used (read-only):

```sh
sha256sum ../research/submission-refresh/round13/sources/{2412.19665.source,2411.02488.pdf,1305.2447.pdf,1305.2946.pdf,2602.06116.pdf,astro-ph-0610719.pdf,2508.14304.pdf}
tar -xOf ../research/submission-refresh/round13/sources/2412.19665.source cosmo.tex | sed -n '284,334p'
sed -n '1368,1450p' ../research/submission-refresh/round13/sources/2411.02488.txt
sed -n '178,196p;410,470p;817,930p' ../research/submission-refresh/round13/sources/1305.2447.txt
sed -n '178,196p;380,470p' ../research/submission-refresh/round13/sources/1305.2946.txt
sed -n '180,225p' ../research/submission-refresh/round13/sources/2602.06116.txt
sed -n '917,955p' ../research/submission-refresh/round13/sources/astro-ph-0610719.txt
sed -n '177,225p;572,600p' ../research/submission-refresh/round13/sources/2508.14304.txt
```

## Name/coordinate/redshift cross-match

The 2411.02488 Table 3 aliases and the 2602.06116 Table 1 J2000 coordinates were
used to disambiguate names. The `z_RM` column is the peculiar-velocity-corrected
redshift in 2412.19665; `z_IFU` is the NED redshift in 2411.02488; `z_HST` is the
coordinate-table redshift in 2602.06116. Differences are expected because the RM
paper explicitly corrects peculiar velocities. A blank coordinate means that the
source is not in the 2602.06116 host-image list; the 3C 390.3 coordinate comes from
1305.2946 Table 1.
The `\tnote{b}`/`\tnote{c}` markers attached to several 2412 names were stripped
before matching; they are table footnote markers, not name text.

In the kinematic columns below, (\sigma_{ap}^{bulge}) and (\sigma_{spat}^{bulge}) are the
2411.02488 Table 4 aperture-integrated and spatially resolved values over the bulge
effective radius (km s$^{-1}$). `lit` is that table's literature value and reference.
The IFU paper's text warns that spatially resolved values remove rotational broadening,
whereas aperture-integrated values include it; keep these definitions separate.

| RM name | alias / cross-check | J2000 (from 2602.06116 unless noted) | z_RM | z_IFU / z_HST | $\sigma_{ap}^{bulge}$ | $\sigma_{spat}^{bulge}$ | literature $\sigma_*$ |
|---|---|---|---:|---:|---:|---:|---|
| Mrk 1501 | PG 0007+107 | 00:10:31.01 +10:58:29.5 | 0.08819 | 0.087 / 0.087 | 97 $\pm$ 10 | -- | -- |
| PG 0026+129 | RBS 68 | 00:29:13.6 +13:16:03 (1305.2447) | 0.14083 | 0.145 / 0.142* | 233 $\pm$ 21 | -- | -- |
| Mrk 142 | PG 1022+519 | 10:25:31.28 +51:40:34.9 | 0.04521 | 0.045 / 0.0446 | 87 $\pm$ 13 | -- | -- |
| SBS 1116+583A | Zw 291-51 | 11:18:57.69 +58:03:23.7 | 0.02836 | 0.028 / 0.0279 | 77 $\pm$ 10 | 74 $\pm$ 5 | 92 $\pm$ 4 (W10) |
| Arp 151 | Mrk 40 | 11:25:36.17 +54:22:57.0 | 0.02128 | 0.021 / 0.0207 | 120 $\pm$ 10 | 113 $\pm$ 8 | 118 $\pm$ 4 (W10) |
| Mrk 1310 | RBS 1058 | 12:01:14.36 -03:40:41.1 | 0.02077 | 0.019 / 0.0195 | 82 $\pm$ 7 | 74 $\pm$ 5 | 84 $\pm$ 5 (W10) |
| PG 1211+143 | -- | 12:14:17.67 +14:03:13.2 | 0.08201 | 0.081 / 0.081 | 101 $\pm$ 11 | -- | -- |
| NGC 5548 | Mrk 1509 | 14:17:59.54 +25:08:12.6 | 0.01788 | 0.016 / 0.0163 | 163 $\pm$ 13 | 154 $\pm$ 11 | 162 $\pm$ 12 (B17) |
| PG 1426+015 | Mrk 1383 | 14:29:06.57 +01:17:06.2 | 0.08737 | 0.086 / 0.086 | 186 $\pm$ 15 | 171 $\pm$ 12 | 217 $\pm$ 15 (W08) |
| PG 1617+175 | Mrk 877 | 16:20:11.28 +17:24:27.5 | 0.11482 | 0.112 / 0.112 | 174 $\pm$ 20 | -- | 201 $\pm$ 37 (G13) |
| Zw 229-015 | -- | 19:05:25.94 +42:27:39.7 | 0.02735 | 0.028 / 0.0279 | 88 $\pm$ 7 | 70 $\pm$ 6 | -- |
| NGC 6814 | -- | 19:42:40.64 -10:19:24.6 | 0.00451 | 0.005 / 0.0052 | 95 $\pm$ 8 | 92 $\pm$ 7 | 69 $\pm$ 3 (B17) |
| PG 2130+099 | Mrk 1513 | 21:32:27.81 +10:08:19.5 | 0.06217 | 0.064 / 0.064 | 160 $\pm$ 16 | -- (galaxy 111 $\pm$ 8) | 163 $\pm$ 19 (G13) |
| 3C 390.3 | -- | 18:42:08.99 +79:46:17.1 (1305.2946) | 0.05590 | -- / -- | -- | -- | 273 $\pm$ 16 (N04) |

`*` PG 0026+129 is absent from the 2602.06116 coordinate list; its coordinate and
NED redshift 0.142 are instead from 1305.2447 Table 1.

### Expanded audit, 2027-01-01 16:30 UTC

The preceding historical table covers the pilot. It missed an alias, six literature values and a separate SDSS source. The current 28-object match in `data/sigma_proxy.csv` uses one dispersion per object in the following priority order.

1. [Winkel et al.](https://arxiv.org/abs/2411.02488), Table 3 explicitly identifies 3C 273 with PG 1226+023, and Table 4 gives 214 ± 17 km/s. This yields 14 IFU objects. Use Table 4 column 2, matching the galaxy-aperture definition of Table 5(i). The four changes from column 3 are NGC 6814 (107 ± 9), Zw 229-015 (83 ± 16), Mrk 142 (85 ± 11) and PG 2130+099 (173 ± 14). Both columns have the same central values for the remaining ten. The historical coordinate notes do not enter numerical matching.
2. [Grier et al.](https://arxiv.org/abs/1305.2447), Table 6. In addition to 3C 390.3, include Mrk 202 (78 ± 3), NGC 4151 (97 ± 3), NGC 4253 (93 ± 32), NGC 4748 (105 ± 13), PG 1229+204 (162 ± 32), PG 1411+442 (209 ± 30). The first four agree with arXiv:1305.2946 Table 4. PG 1229 agrees with astro-ph/0610719 Table 3 and PG 1411 uses the aperture-corrected value in 1305.2447. The mixture of apertures is tested by the separate IFU-only calculation.
3. [Shen et al.](https://arxiv.org/abs/1502.01034), [Table 1 FITS](https://ariel.astro.illinois.edu/sdssrm/paper_data/Shen_2015_msigma/table1_apj.fits). All 11 SDSS designations match exactly with |Δz| < .001. As defined in Table 1 use SIGMA > 0. The positive rows have RMID 17, 191, 229, 320, 772, 776, 840. Rerun the comparison dropping 320, 772 and 776, where SIGMA_ERR_WARNING flags possible underestimated uncertainty. Four rows (160, 272, 371, 645) have zero SIGMA and error −1, denoting unavailable measurements. The Ca H+K column is excluded according to the paper. The catalogue has 212 rows of which 88 have positive SIGMA. The exact field checks and 11 individual matches are reproduced by `src/check_sdss.py`.

The remaining 13 names in `results/match_audit.csv` have no adopted value under this protocol. The catalogue search has finite coverage. No zero dispersion enters a fit.

## Independent host-absorption measurements and duplicate control

* `1305.2447` Table 6 reports (km s$^{-1}$) Arp 151 118$\pm$4, Mrk 1310 84$\pm$5,
  NGC 5548 195$\pm$13, NGC 6814 95$\pm$3, SBS 1116+583A 92$\pm$4,
  PG 1426+015 217$\pm$15, PG 1617+175 201$\pm$37, PG 2130+099 163$\pm$19, and
  3C 390.3 273$\pm$16. The table's reference keys identify W10 (Woo et al. 2010),
  G13 (Grier et al. 2013), W08 (Watson et al. 2008), and N04 (Nelson et al. 2004).
  These are direct host stellar-absorption measurements, but most rows are imported
  literature values rather than independent new observations in this paper.
* `1305.2946` Table 4 gives the same 118$\pm$4 (Arp 151), 84$\pm$5 (Mrk 1310),
  195$\pm$13 (NGC 5548), 95$\pm$3 (NGC 6814), 92$\pm$4 (SBS 1116+583A),
  217$\pm$15 (PG 1426+015), and 273$\pm$16 (3C 390.3). It is therefore not an
  additional independent datum for those rows. Its Table 1 shows 3C 390.3 at
  RA 18:42:08.99, Dec +79:46:17.1 and reports optical 273$\pm$16 and near-IR
  267$\pm$14; the Table 4 value is the optical/N04 number.
* `astro-ph/0610719` Table 3 independently measures stellar CO absorption in the H
  band. The overlap values are PG 1426+015 = 185$\pm$67, PG 1617+175 = 183$\pm$47,
  and PG 2130+099 = 172$\pm$46 km s$^{-1}$. PG 1211+143 is listed but has no
  measured $\sigma$ (ellipsis). The NIR aperture is 0.22--1.40 arcsec depending
  on source; these measurements should not be pooled with optical/IFU values without
  an aperture/wavelength sensitivity check. The PG 1426+015 row has a footnote giving
  154$\pm$27 for its stellar-light-dominated southwest component; retain this as a
  component-level sensitivity value rather than silently replacing the tabulated 185$\pm$67.
* `2508.14304` Table 3 gives a direct KCWI stellar-absorption measurement for the
  overlap source Zw 229-015: elliptical effective-radius $\sigma_{*,w}=85\pm3$ and
  $\sigma_{*,a}=79\pm7$; the pseudo-long-slit extraction gives 88$\pm$6 and
  57$\pm$8. The paper explicitly reports aperture differences (up to about 24% for
  stellar $\sigma_a$) and finds [O III] gas dispersions systematically lower than
  stellar dispersions, so gas FWHM is not a substitute for the independent stellar
  proxy.
* `2602.06116` provides HST coordinates, redshifts, host morphology and CARAMEL/
  GRAVITY/dynamical BH masses, but no stellar-dispersion table. Its BH masses include
  reverberation/dynamical information and therefore are not an independent $\sigma_*$
  proxy; it is used here only for coordinate and identity auditing.

The duplicated 118/84/92/195/95/217/273 values in 1305.2447 and 1305.2946 were
counted once. For NGC 5548 and NGC 6814, the 2411.02488/B17 literature values
(162$\pm$12 and 69$\pm$3) differ materially from the older W10 values (195$\pm$13 and
95$\pm$3); this is an aperture/instrument/reference change, not evidence for two
independent galaxies. A sensitivity analysis must choose one predeclared definition
per source or treat the spread as a measurement-systematic interval.

## Interpretation for PC-5816

The 14 IFU galaxies are the most homogeneous aperture subset. Multiple papers reporting the same measurement do not provide independent replicates. The main analysis retains the heterogeneous 28-object sample and the 14-, 21- and 25-object comparisons.
