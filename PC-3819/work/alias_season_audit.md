# PC-3819 alias, season and source-group audit

Audit timestamp: 2027-01-01 UTC; this is a read-only audit and does not alter the fit code or input tables.
The report is generated from the retained CSV/JSON and TeX files below. It records every row in the strict 50-pair set and every row in the 18-row cross-season expansion to 68.

## Inputs and hashes
- PC-3819/work/crosswalk.csv: SHA-256 1f1cf61c524e831ec64e50e0ba8679877b8644093132df4fab02b53221ede5cf
- PC-3819/work/crosswalk.json: SHA-256 c158871ba78459784d58bc24354d8f988a116cc98ac07449bef498e8c6eb8ce8
- PC-3819/work/name_crosswalk.md: SHA-256 015276175b264ff2c0f7c17ba375f03175f7bdab2f7a260f23305967ed670da6
- PC-3819/submission/data/rm_id_audit.csv: SHA-256 a6b2a13533cf1b391f87b93ea4bbf2e21b8a17fd6be59838e1f073ee1de7529b
- PC-3819/submission/data/rm_id_audit.json: SHA-256 f483a748091d5a758ab32fbbfb052ff6225e34ab4ea7d60eec276671625d9304
- PC-3819/submission/data/coordinate_audit.json: SHA-256 3e95b97ab91cc008b60669361dbfc42b67d4230a950166894ed92840442685f0
- PC-3819/source_2112/main.tex: SHA-256 bb8675119df49df28394762e011e474e9e27907cd0636badc1004713ced44687
- PC-3819/source_2512/apssamp.tex: SHA-256 767624eda4d9f05a7405a44b376c6ddb727bd361001ea4e77fcc02494b5e6eb7
- PC-3819/sources_round13/grier_1711.03114.txt: SHA-256 780c6aa3e2a2ec5d232a64021c1216b9161cbf06d30f4d051372df5788cfb7a7
- PC-3819/submission/replay_output.json: SHA-256 7fbc22befe69f0fbd7e85187cb1c6dec54fd3ff92233bbf0fb5a8d6e6905c695
- PC-3819/submission/data/replay_expanded_output.json: SHA-256 1de02a8f100792d8237ab4fcb16fa70fde54f3f392ff878c7c6fbdee82be3caf

## Set definitions and row counts
- Raw work/crosswalk.csv: 70 rows; work/crosswalk.json reports n2112=118, n2512=113, matched=70, unmatched=43, ambiguous=0.
- Strict same-identity set used in the submission: 50 rows = 39 exact-name + 11 coordinate-prefix rows. No row is accepted from redshift proximity alone.
- Expanded sensitivity set: 68 rows = strict 50 + 18 RM-z+flux rows independently tied to Grier Table 1 coordinates.
- Raw crosswalk rows excluded from both sets: IRASF12397+3333 (truncated coordinate alias, unresolved) and 3C273/PG1226+023 (documented alias, but no opened later-table coordinates/season/source-reference fields).
- Candidate cardinality in the strict set: 49 rows have candidate_count=1; PG1001+291 has candidate_count=2 because the 2112 table contains a second measurement under SDSSJ100402. The exact PG1001 row is retained; the duplicate candidate is flagged below and is not double-counted.

## Candidate aliases, row by row
The 11 coordinate-decoded aliases below have coordinate separations from 0 to 0.285 arcsec and are the only non-exact rows in the strict set. The 12th coordinate candidate is intentionally excluded.

| old 2112 name | later 2512 name | separation (arcsec) | dz (later-old) | old lag reference | decision |
|---|---|---:|---:|---|---|
| SDSSJ081441 | J081441.91+212918.5 | 0.139574 | 0.00038 | 3,b,$\beta$ | included in strict 50 |
| SDSSJ080101 | J080101.41+184840.7 | 0.1 | 0.00027 | 13,b,$\alpha$ | included in strict 50 |
| SDSSJ093922 | J093922.89+370943.9 | 0.155851 | 0.00088 | 13,b,$\alpha$ | included in strict 50 |
| SDSSJ102339 | J102339.64+523349.6 | 0.13533 | 0.00095 | 14,b,$\alpha$ | included in strict 50 |
| SDSSJ074352 | J074352.02+271239.5 | 0.284924 | 0.00134 | 3,b,$\alpha$ | included in strict 50 |
| SDSSJ075101 | J075101.42+291419.1 | 0.1 | 0.00041 | 3,b,$\alpha$ | included in strict 50 |
| SDSSJ075949 | J075949.54+320023.8 | 0.1 | 0.00036 | 3,f,$\alpha$ | included in strict 50 |
| SDSSJ083553 | J083553.46+055317.1 | 0 | 0.0004 | 3,b,$\alpha$ | included in strict 50 |
| SDSSJ084533 | J084533.28+474934.5 | 0.224873 | 0.00051 | 3,b,$\alpha$ | included in strict 50 |
| SDSSJ093302 | J093302.68+385228.0 | 0.116778 | 0.00102 | 3,b,$\alpha$ | included in strict 50 |
| SDSSJ101000 | J101000.68+300321.5 | 0.163878 | 0.00102 | 3,b,$\alpha$ | included in strict 50 |
| IRASF12397 | IRASF12397+3333 | -- | 0.00039 | 1,a,$\alpha$ | excluded: later name is truncated and cannot be coordinate-decoded |
| 3C273 | PG1226+023 | -- | 0.00149 | 10 | excluded: documented alias, but later table lacks coordinates/season/reference metadata |

## Same-object and same-name checks
- 2112: 118 rows and 118 unique exact names; duplicate exact names: none.
- 2512: 113 rows and 113 unique exact names; duplicate exact names: none.
- Normalized-name duplicate check (case/punctuation and SDSSJ prefix removed) also found no duplicate names within either table.
- A documented same-object exception is present: 2112 has SDSSJ100402 (line 781, z=0.327, tau=32.2 d, R_Fe=2.17, lag reference 3,b,alpha) and PG1001+291 (line 820, z=0.327, tau=37.3 d, R_Fe=1.319, lag reference 19,alpha). They have identical RA/DEC 10h04m02.61s,+28d55m35.4s. 2512 has one PG1001+291 row (line 398, z=0.3301, tau=42.6 d). The source TeX explicitly states that SDSS J100402 and PG 1001+291 are the same object but their delays were estimated by two different groups (source_2112/main.tex Table caption, line 678).
- The strict intersection selects the exact PG1001+291 row and leaves SDSSJ100402 unpaired; this is a deliberate one-object/one-row rule, not an assumption that the two lags are independent.
- No source name is duplicated inside work/crosswalk.csv: each old and each later row occurs at most once. The only candidate_count>1 is the PG1001/SDSSJ100402 mapping preview above.

## Every strict 50 row
| idx2112 | idx2512 | old name | later name | method | candidates | z old | z later | dz | dlogF | tau old | tau later | R_Fe old | old reference group |
|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 27 | 0 | 3C120 | 3C120 | exact-name | 1 | 0.033 | 0.03279 | 0.00021 | 0.026 | 26.2 | 33.9 | 0.39 | 5,f,$\gamma$ |
| 54 | 1 | 3C382 | 3C382 | exact-name | 1 | 0.058 | 0.05512 | 0.00288 | 0.174 | 40.5 | 24.1 | 0.31 | 9,h,$\gamma$ |
| 45 | 2 | 3C390.3 | 3C390.3 | exact-name | 1 | 0.056 | 0.0559 | 0.0001 | 0.615 | 44.5 | 77.6 | 0.12 | 5,f,$\gamma$ |
| 101 | 3 | Ark120 | Ark120 | exact-name | 1 | 0.033 | 0.03274 | 0.00026 | 0.075 | 39.5 | 26.3 | 0.83 | 5,b,$\gamma$ |
| 71 | 5 | SDSSJ074352 | J074352.02+271239.5 | coordinate-prefix | 1 | 0.252 | 0.25334 | 0.00134 | 0.035 | 43.9 | 66 | 1.11 | 3,b,$\alpha$ |
| 73 | 6 | SDSSJ075101 | J075101.42+291419.1 | coordinate-prefix | 1 | 0.121 | 0.12141 | 0.00041 | 0.035 | 30.4 | 24 | 0.97 | 3,b,$\alpha$ |
| 74 | 7 | SDSSJ075949 | J075949.54+320023.8 | coordinate-prefix | 1 | 0.188 | 0.18836 | 0.00036 | 0.046 | 43.9 | 18.6 | 1.02 | 3,f,$\alpha$ |
| 65 | 8 | SDSSJ080101 | J080101.41+184840.7 | coordinate-prefix | 1 | 0.14 | 0.14027 | 0.00027 | 0.036 | 8.3 | 9.1 | 1.01 | 13,b,$\alpha$ |
| 2 | 9 | SDSSJ081441 | J081441.91+212918.5 | coordinate-prefix | 1 | 0.163 | 0.16338 | 0.00038 | 0.016 | 25.3 | 21.4 | 0.46 | 3,b,$\beta$ |
| 75 | 10 | SDSSJ083553 | J083553.46+055317.1 | coordinate-prefix | 1 | 0.205 | 0.2054 | 0.0004 | 0.035 | 12.4 | 28.8 | 1.57 | 3,b,$\alpha$ |
| 76 | 11 | SDSSJ084533 | J084533.28+474934.5 | coordinate-prefix | 1 | 0.302 | 0.30251 | 0.00051 | 0.046 | 18.1 | 21.9 | 1.11 | 3,b,$\alpha$ |
| 77 | 12 | SDSSJ093302 | J093302.68+385228.0 | coordinate-prefix | 1 | 0.177 | 0.17802 | 0.00102 | 0.035 | 19 | 20.9 | 1.44 | 3,b,$\alpha$ |
| 67 | 13 | SDSSJ093922 | J093922.89+370943.9 | coordinate-prefix | 1 | 0.186 | 0.18688 | 0.00088 | 0.035 | 11.9 | 10.7 | 1.48 | 13,b,$\alpha$ |
| 79 | 14 | SDSSJ101000 | J101000.68+300321.5 | coordinate-prefix | 1 | 0.256 | 0.25702 | 0.00102 | 0.035 | 27.7 | 38 | 1.03 | 3,b,$\alpha$ |
| 70 | 15 | SDSSJ102339 | J102339.64+523349.6 | coordinate-prefix | 1 | 0.136 | 0.13695 | 0.00095 | 0.036 | 24.9 | 26.3 | 1.03 | 14,b,$\alpha$ |
| 52 | 17 | MCG+08-11-011 | MCG+08-11-011 | exact-name | 1 | 0.021 | 0.02051 | 0.00049 | 0.026 | 15.7 | 15.5 | 0.29 | 9,b,$\gamma$ |
| 30 | 18 | Mrk110 | Mrk110 | exact-name | 1 | 0.035 | 0.03584 | 0.00084 | 0.034 | 25.6 | 27.5 | 0.14 | 5,g,$\gamma$ |
| 36 | 19 | Mrk1310 | Mrk1310 | exact-name | 1 | 0.02 | 0.02077 | 0.00077 | 0.035 | 3.7 | 3.7 | 0.46 | 5,b,$\gamma$ |
| 59 | 21 | Mrk142 | Mrk142 | exact-name | 1 | 0.045 | 0.04521 | 0.00021 | 0.056 | 6.4 | 5.6 | 1.14 | 1,a,$\alpha$ |
| 112 | 22 | Mrk1511 | Mrk1511 | exact-name | 1 | 0.034 | 0.03458 | 0.00058 | 0.096 | 5.7 | 6.5 | 0.8 | 15,b,$\delta$ |
| 38 | 23 | Mrk202 | Mrk202 | exact-name | 1 | 0.021 | 0.02359 | 0.00259 | 0.035 | 3 | 5.2 | 0.57 | 5,b,$\gamma$ |
| 43 | 24 | Mrk290 | Mrk290 | exact-name | 1 | 0.03 | 0.03037 | 0.00037 | 0.036 | 8.7 | 9.5 | 0.29 | 5,g,$\gamma$ |
| 0 | 25 | Mrk335 | Mrk335 | exact-name | 1 | 0.026 | 0.02461 | 0.00139 | 0.075 | 14 | 13.2 | 0.62 | 1,a,$\alpha$ |
| 114 | 26 | Mrk374 | Mrk374 | exact-name | 1 | 0.043 | 0.04283 | 0.00017 | 0.004 | 14.8 | 14.8 | 0.88 | 17,b,$\gamma$ |
| 47 | 29 | Mrk509 | Mrk509 | exact-name | 1 | 0.034 | 0.03346 | 0.00054 | 0.036 | 79.6 | 77.7 | 0.13 | 5,b,$\gamma$ |
| 26 | 30 | Mrk590 | Mrk590 | exact-name | 1 | 0.026 | 0.02553 | 0.00047 | 0.056 | 25.6 | 22.9 | 0.45 | 5,e,$\gamma$ |
| 28 | 33 | Mrk79 | Mrk79 | exact-name | 1 | 0.022 | 0.02258 | 0.00058 | 0.015 | 15.6 | 16.2 | 0.33 | 5,b,$\gamma$ |
| 107 | 34 | Mrk817 | Mrk817 | exact-name | 1 | 0.032 | 0.0316 | 0.0004 | 0.025 | 19.9 | 19.1 | 0.69 | 5,b,$\gamma$ |
| 53 | 35 | NGC2617 | NGC2617 | exact-name | 1 | 0.014 | 0.01517 | 0.00117 | 0.036 | 4.3 | 4.5 | 0.46 | 9,b,$\gamma$ |
| 32 | 36 | NGC3227 | NGC3227 | exact-name | 1 | 0.004 | 0.00483 | 0.00083 | 0.024 | 3.8 | 4.3 | 0.46 | 5,b,$\gamma$ |
| 102 | 37 | NGC3516 | NGC3516 | exact-name | 1 | 0.009 | 0.00906 | 6e-05 | 0.126 | 11.7 | 9.5 | 0.66 | 5,b,$\gamma$ |
| 35 | 38 | NGC3783 | NGC3783 | exact-name | 1 | 0.01 | 0.01079 | 0.00079 | 0.014 | 10.2 | 3.8 | 0.04 | 5,b,$\gamma$ |
| 103 | 39 | NGC4051 | NGC4051 | exact-name | 1 | 0.002 | 0.00308 | 0.00108 | 0.146 | 2.1 | 5.7 | 1.18 | 5,b,$\gamma$ |
| 37 | 40 | NGC4151 | NGC4151 | exact-name | 1 | 0.003 | 0.00415 | 0.00115 | 0.145 | 6.6 | 6.8 | 0.22 | 5,b,$\gamma$ |
| 105 | 41 | NGC4593 | NGC4593 | exact-name | 1 | 0.009 | 0.00946 | 0.00046 | 0.235 | 4 | 3.2 | 0.89 | 5,b,$\gamma$ |
| 106 | 42 | NGC4748 | NGC4748 | exact-name | 1 | 0.015 | 0.01575 | 0.00075 | 0.045 | 5.5 | 5.7 | 0.99 | 5,b,$\gamma$ |
| 57 | 43 | NGC5548 | NGC5548 | exact-name | 1 | 0.017 | 0.01788 | 0.00088 | 0.075 | 13.9 | 11.7 | 0.1 | 11,b,$\alpha$ |
| 46 | 44 | NGC6814 | NGC6814 | exact-name | 1 | 0.005 | 0.00451 | 0.00049 | 0.045 | 6.6 | 6.5 | 0.45 | 5,b,$\gamma$ |
| 48 | 45 | NGC7469 | NGC7469 | exact-name | 1 | 0.016 | 0.01503 | 0.00097 | 0.045 | 10.8 | 16.6 | 0.43 | 5,b,$\gamma$ |
| 23 | 47 | PG0026+129 | PG0026+129 | exact-name | 1 | 0.142 | 0.14424 | 0.00224 | 0.046 | 111 | 50 | 0.33 | 5,d,$\gamma$ |
| 29 | 48 | PG0804+761 | PG0804+761 | exact-name | 1 | 0.1 | 0.10006 | 6e-05 | 0.004 | 146.9 | 104.7 | 0.61 | 5,b,$\gamma$ |
| 116 | 49 | PG0923+201 | PG0923+201 | exact-name | 1 | 0.192 | 0.19368 | 0.00168 | 0.037 | 108.2 | 93.2 | 0.953 | 19,$\alpha$ |
| 31 | 50 | PG0953+414 | PG0953+414 | exact-name | 1 | 0.234 | 0.23487 | 0.00087 | 0.036 | 150.1 | 154.8 | 0.27 | 5,g,$\gamma$ |
| 117 | 51 | PG1001+291 | PG1001+291 | exact-name | 2 | 0.327 | 0.3301 | 0.0031 | 0.017 | 37.3 | 42.6 | 1.319 | 19,$\alpha$ |
| 56 | 53 | PG1229+204 | PG1229+204 | exact-name | 1 | 0.063 | 0.06458 | 0.00158 | 0.035 | 37.8 | 37.1 | 0.53 | 5,g,$\gamma$ |
| 108 | 61 | PG1617+175 | PG1617+175 | exact-name | 1 | 0.112 | 0.11482 | 0.00282 | 0.045 | 71.5 | 48.9 | 0.74 | 5,b,$\gamma$ |
| 110 | 63 | PG2130+099 | PG2130+099 | exact-name | 1 | 0.063 | 0.06217 | 0.00083 | 0.025 | 22.6 | 18.6 | 0.96 | 5,b,$\gamma$ |
| 33 | 86 | SBS1116+583A | SBS1116+583A | exact-name | 1 | 0.028 | 0.02836 | 0.00036 | 0.045 | 2.3 | 2.2 | 0.59 | 5,b,$\gamma$ |
| 113 | 87 | UGC06728 | UGC06728 | exact-name | 1 | 0.007 | 0.00659 | 0.00041 | 0.005 | 1.4 | 1.1 | 1.11 | 16,b,$\delta$ |
| 24 | 109 | PG0052+251 | PG0052+251 | exact-name | 1 | 0.155 | 0.15339 | 0.00161 | 0.036 | 89.8 | 77.7 | 0.12 | 5,b,$\gamma$ |

The table above is the complete strict input. It contains no unreviewed RM-z+flux row and no unresolved IRAS/documented-alias row.

## Cross-season expansion: every one of the 18 RM rows
rm_id_audit.json reports n_requested=18, n_verified=18, failures=[]. Each later RM label has one Grier Table-1 identifier and exactly one old 2112 coordinate match within 0.458 arcsec. The Grier paper describes first-year SDSS-RM spectroscopy/photometry; the 2512 Average Scheme combines measurements across campaigns/epochs.

| RMID | later name | Grier identifier | old 2112 name | separation arcsec | z Grier | z old | z later | old reference | old line | later line |
|---|---|---|---|---:|---:|---:|---:|---|---:|---:|
| 017 | RM017 | J141324.28+530527.0 | SDSSJ141324* | 0.057631 | 0.456 | 0.456 | 0.45657 | 4,c,$\beta$ | 791 | 437 |
| 191 | RM191 | J141645.58+534446.8 | SDSSJ141645.58* | 0.172691 | 0.442 | 0.442 | 0.44206 | 4,c,$\beta$ | 704 | 438 |
| 229 | RM229 | J141018.04+532937.5 | SDSSJ141018* | 0.180883 | 0.47 | 0.47 | 0.47008 | 4,c,$\beta$ | 707 | 439 |
| 265 | RM265 | J142023.88+531605.1 | SDSSJ142023* | 0.107926 | 0.734 | 0.734 | 0.7357 | 4,c,$\beta$ | 801 | 440 |
| 267 | RM267 | J141112.72+534507.1 | SDSSJ141112* | 0 | 0.587 | 0.587 | 0.5877 | 4,c,$\beta$ | 795 | 441 |
| 272 | RM272 | J141625.71+535438.5 | SDSSJ141625* | 0.0959713 | 0.263 | 0.263 | 0.26303 | 4,c,$\beta$ | 701 | 442 |
| 301 | RM301 | J142010.25+524029.6 | SDSSJ142010* | 0.458462 | 0.548 | 0.548 | 0.54846 | 4,c,$\beta$ | 793 | 443 |
| 320 | RM320 | J142038.52+532416.5 | SDSSJ142038* | 0.06 | 0.265 | 0.265 | 0.26493 | 4,c,$\beta$ | 788 | 444 |
| 377 | RM377 | J142043.53+523611.4 | SDSSJ142043* | 0.0582039 | 0.337 | 0.337 | 0.33701 | 4,c,$\beta$ | 789 | 445 |
| 392 | RM392 | J142112.29+524147.3 | SDSSJ142112* | 0.101639 | 0.843 | 0.843 | 0.8429 | 4,c,$\beta$ | 717 | 446 |
| 519 | RM519 | J141712.30+515645.5 | SDSSJ141712* | 0.149367 | 0.554 | 0.554 | 0.55421 | 4,c,$\beta$ | 712 | 447 |
| 551 | RM551 | J141147.06+515619.8 | SDSSJ141147* | 0.125572 | 0.68 | 0.68 | 0.68079 | 4,c,$\beta$ | 715 | 448 |
| 694 | RM694 | J141706.68+514340.1 | SDSSJ141706* | 0.0769715 | 0.532 | 0.532 | 0.53277 | 4,c,$\beta$ | 711 | 449 |
| 775 | RM775 | J140759.07+534759.8 | SDSSJ140759* | 0.0801587 | 0.172 | 0.172 | 0.17293 | 4,c,$\beta$ | 784 | 451 |
| 776 | RM776 | J140812.09+535303.3 | SDSSJ140812* | 0.183441 | 0.116 | 0.116 | 0.11655 | 4,c,$\beta$ | 783 | 452 |
| 779 | RM779 | J141923.37+542201.7 | SDSSJ141923* | 0.245661 | 0.152 | 0.152 | 0.15281 | 4,c,$\beta$ | 700 | 453 |
| 790 | RM790 | J141729.27+531826.5 | SDSSJ141729* | 0.107857 | 0.237 | 0.237 | 0.23754 | 4,c,$\beta$ | 785 | 454 |
| 840 | RM840 | J141645.15+542540.8 | SDSSJ141645.15* | 0.112876 | 0.244 | 0.244 | 0.2443 | 4,c,$\beta$ | 786 | 455 |

- All 18 expansion rows have old reference group 4,c,beta (the SDSS-RM first-year lag group and Shen-derived R_Fe code c). They are not same-season measurements: the later Average Scheme is an uncertainty-weighted combination across multiple epochs.
- The 2512 table has no old reference code or R_Fe column; the expanded R_Fe fit therefore carries the 2112 R_Fe values for these paired rows. This is a sensitivity extension, not evidence that the later table independently measured R_Fe.

## Source/reference-group accounting
### strict 50
Lag-reference counts (the first code in ref2112): 1:2, 3:8, 5:28, 9:3, 11:1, 13:2, 14:1, 15:1, 16:1, 17:1, 19:2
R_Fe-source counts (the middle code in three-part ref2112): a:2, b:36, d:1, e:1, f:3, g:4, h:1
Reference-cosmology counts (alpha/beta/gamma/delta): \alpha:15, \beta:1, \delta:2, \gamma:32
Rows with no separate R_Fe-source code in ref2112 (the 19,alpha PG rows): 2.
### expanded 68
Lag-reference counts (the first code in ref2112): 1:2, 3:8, 4:18, 5:28, 9:3, 11:1, 13:2, 14:1, 15:1, 16:1, 17:1, 19:2
R_Fe-source counts (the middle code in three-part ref2112): a:2, b:36, c:18, d:1, e:1, f:3, g:4, h:1
Reference-cosmology counts (alpha/beta/gamma/delta): \alpha:15, \beta:19, \delta:2, \gamma:32
Rows with no separate R_Fe-source code in ref2112 (the 19,alpha PG rows): 2.
- Source group 4 is exactly the 18-row RM expansion; deleting group 4 returns the strict 50-row fit. This isolates the season/identity uncertainty from the other reference groups.

## R_Fe direction and prior/literature audit
The phrase “R_Fe effect direction swap” is interpreted here as the change in the cosmological impact of the R_Fe control when the verified cross-season SDSS-RM rows are added: strict 50 gives Delta2lnL(Omega_m=0.3)=0.811 after the R_Fe control, whereas expanded 68 gives 6.511. The fitted k remains negative in both runs (strict -0.4621; expanded -0.4299), so the swap is in the cosmological profile conclusion, not a sign flip of k.

Opened/checked literature and what it does or does not claim:
- Khadka et al., arXiv:2112.00052, https://arxiv.org/abs/2112.00052: source TeX lines 250-252 reports a negative Delta-tau versus R_Fe relation (full rho=-0.423, fitted slope about -0.29), and lines 612, 629 and 633 say high-R_Fe subsets are more consistent with acceleration while low-R_Fe/full samples prefer deceleration; adding SDSS-RM sources weakens the correlation. It does not compare a strict same-identity sample against an expanded cross-season sample and does not report the 0.811-to-6.511 profile reversal.
- Du & Wang, arXiv:1909.06735, https://arxiv.org/abs/1909.06735, DOI https://doi.org/10.3847/1538-4357/ab4908: cited and discussed by Khadka et al. as the original 3-parameter R-L/R_Fe relation with a stronger negative Delta-tau--R_Fe correlation (rho=-0.56). No cross-season cosmology or direction reversal is stated in the opened discussion.
- Yu et al., arXiv:1911.10802, https://arxiv.org/abs/1911.10802, DOI https://doi.org/10.1093/mnras/stz3387: cited as an extended size-luminosity/accretion-rate relation comparator. The checked citation and the Khadka discussion contain no strict-versus-expanded R_Fe cosmological profile comparison.
- Grier et al., arXiv:1711.03114, https://arxiv.org/abs/1711.03114, DOI https://doi.org/10.3847/1538-4357/aa98dc: Table 1 was opened locally and used for the 18 coordinate identities. It is a monitoring/lag measurement paper, not a report of an R_Fe cosmological direction swap.
- Shen et al., arXiv:1810.01447, https://arxiv.org/abs/1810.01447, DOI https://doi.org/10.3847/1538-4365/ab074f: source of SDSS-RM spectral measurements used for the R_Fe code c; no matched-sample cosmological profile reversal is reported.
- Wang & Woo, arXiv:2408.15872, https://arxiv.org/abs/2408.15872, DOI https://doi.org/10.3847/1538-4365/ad74f2: the 2512 source cites this uniform RM reanalysis and its Average Scheme. The opened 2512 TeX (lines 314-320) discusses repeated campaigns, BLR breathing and epoch-averaging; it does not introduce an R_Fe-control direction swap.
- Khadka et al., arXiv:2205.05813, https://arxiv.org/abs/2205.05813, DOI https://doi.org/10.1093/mnras/stac1940: comparator on high/low-accreting Mg II and Fe II/Mg II; its stated scope is dispersion consistency, not the H-beta 50/68 cross-season cosmological profile.
- The 2512 primary paper, arXiv:2512.13345, https://arxiv.org/abs/2512.13345, is explicit that it uses flat/uniform priors (source_2512/apssamp.tex lines 537-549), AIC/BIC/DIC, and an Average Scheme. The 2112 primary paper likewise says it uses flat priors (source_2112/main.tex lines 306-318). Neither primary paper uses a Jeffreys prior for this R_Fe analysis, and neither reports the strict-versus-expanded profile reversal.

Conclusion of the literature audit: within the opened primary papers, their cited R_Fe/accretion comparators, the Grier/Shen identity sources and the Average-Scheme paper, no publication states the same 50-to-68 cross-season R_Fe-controlled direction reversal. Published results do support a negative R_Fe--lag-offset relation and a qualitative high-R_Fe/acceleration versus low-R_Fe/deceleration contrast; those are related background, not the present reversal claim. A Jeffreys-prior result was not found; the source papers use flat/uniform priors and the present audit statistic is a profile likelihood.

## Reproduction commands
Read-only commands used:
  python3 -c ... work/crosswalk.json ... (counts/methods/candidate_count)
  python3 -c ... work/crosswalk.csv ... (strict 50 and expanded 68 source-group counts)
  python3 -c ... baseline/table_2112_118.csv and baseline/table_2512_113.csv ... (duplicate-name checks)
  sha256sum on all inputs listed above
The numerical 50/68 fits are the retained replay_output.json and replay_expanded_output.json; no fit code or input file was changed during this audit.
