# PC-14240: source, novelty, and issue-form audit

Audit started 2027-01-01 12:07 UTC using the 2027-01-01 08:27–08:29 UTC local public-source snapshot. This is evidence for a draft, not a claim that the problem is solved, that a submission will be accepted, or that the searches are exhaustive. No account, post, message, signature, or publication was made.

## Official scope and review

The authoritative problem statement is in `../../research/submission-refresh/round11/refresh-20270101T082750Z/pc-14240.html` and the matching PC-014240 entry of `founding.json`. It asks for **intrinsic population relations** of QPP period, damping, absolute amplitude, and relative depth against host-flare parameters, accounting quantitatively for detrending, signal-to-noise selection, and finite windows within comparable bands and phases. It is `partially_resolved`, has `verification: expert`, and the record has no problem-specific checking program. State `no checking program for this problem`, not a synthetic JSON verdict. A narrowly proved selection or observational result should be explicitly labeled a *partial result*, with the limitations written alongside it. A mathematical model, synthetic selection effect, or inability to infer an intrinsic association by itself does not measure a real population relation or prove an astrophysical cause.

`join.txt` §§3–7 requires reading related papers and earlier accepted materials, showing exactly what is new, an exact claim and assumptions, complete checkable proof/computation and reproducible code/data for each reported number, and literature comparison. The written argument is reviewed when there is no checker. First AI review compares literature and submission; grade-A claims, full solutions of grand challenges, and planned rejections normally receive a separate second AI review, and high-significance work may go to a maintainer and experts. The form asks for a pinned public repository/gist eventually; this audit authorizes no publishing. Every cited reference must actually have been opened. Grade A requires a redacted full timestamped discovery trajectory, not merely a replay or hashes; for grades B/C the written solution suffices and the trajectory is optional. Do not tick credit or publication consent until each listed human has actually consented.

## Exact official 18 fields, in `solution.yml` order

Use the exact labels below in a local draft; requiredness is from the form's `validations.required` or the checkbox's individual `required`.

| # | Exact form label | Requirement / use |
|---|---|---|
| 1 | Problem | required; `PC-14240`, title and problem URL |
| 2 | Which open part does this address? | required; state the specific open case |
| 3 | Earlier submissions this builds on | optional; links and actual incremental improvement, or `None` for this problem if none used |
| 4 | Result | required; exact statement or numbers in 1–3 sentences |
| 5 | Claim | required; `full solution`, `partial result`, `improvement of the published record`, or `negative result` |
| 6 | Checker verdict | required; `no checking program for this problem` |
| 7 | Materials | required for eventual issue; public permanent repository/gist at pinned version |
| 8 | AI trajectory | optional in form; grade-A condition above applies |
| 9 | Sources used | required; URLs/arXiv/DOI for sources actually opened |
| 10 | Tools used | required; agent/model and software used |
| 11 | AI models and settings | optional; only exact model/settings actually known |
| 12 | Harness | optional |
| 13 | Approximate AI working time | optional |
| 14 | Tokens or cost | optional |
| 15 | Contributors | required; one real person per line, `Full name | Affiliation | Profile link (optional) | GitHub handle (optional) | role`; no invented identity or emails |
| 16 | Notes | optional; specify assumptions and limits |
| 17 | Confirmation | required: actual source opening/no invented data; and license/archiving consent. Leave unchecked until authorized. |
| 18 | Credit consent | required: follow-up-paper credit consent for **each** contributor and public display of names and affiliations. Leave unchecked until authorized. |

The exact issue title template is `[PC-<number>] Solution: <one-line statement of the result>`. Form labels are not interchangeable with the older abbreviated list in `join.txt`. The submission form's actual license statement includes CC BY 4.0 for issue text, archiving and redistribution of the linked pinned materials under their own license when present, otherwise CC BY 4.0 for text/data and Apache-2.0 for code.

## Search and prior-art boundaries

- Snapshot `review.json` checked PC-14240 at 2027-01-01 08:27:59.214503 UTC. `accepted.json` contains 11,485 accepted solutions; exact `problem` matching `PC-14240` or `PC-014240` returned none. `index.json` has no matching indexed problem; `graph.json` has no linked thread according to the snapshot review. The all-state GitHub lexical search in `issues-14240.json` reports `total_count: 0`, `incomplete_results: false`, matching quoted `PC-14240` or `PC-014240`. This **does not** exclude work filed without those labels, subsequent work, missed synonym matches, or unpublished work; repeat official searches before any eventual submission. `related/PC-14240.json`, 08:28:57 UTC, has a broad natural-language ranking, not a semantic proof of novelty; its six citation-index searches returned empty.
- Independently searched the title/summary/statement/tags of the whole founding snapshot for regexes `\bqpps?\b|quasi[ -]?periodic pulsation`, `solar flare ... pulsation|oscillation`, and `flare ... period|damping|amplitude`. Twelve QPP-keyword candidate problems include PC-14236, 14240–14245, 8472, 11904, 15539, 15544, and 15545; additional patterns include PC-14246 and PC-14254. Most examine mechanisms or different observables, not host-property population selection.
- Searching the `problem`, `result`, `advance`, and `cite_title` of all accepted records for `qpp` or `quasi[ -]?periodic pulsation` produced zero lexical matches; `solar flare` produced two unrelated accepted records (15153 and 15155) and broader `flare ... oscillation|periodic|modulation` produced zero. These regexes can miss Unicode hyphens, synonyms, truncated descriptions, and results elsewhere; no exhaustive novelty conclusion follows.
- Inspecting accepted entries of candidate related problems found PCR-14151 / PC-14243 (thermal/nonthermal common-driver phase/transfer conditions), PCR-15490 / PC-15545 (stellar flare tube-mode period bound) and PCR-13525 / PC-14246 (fast sausage-mode calculations). On 2027-01-01 around 12:11 UTC the public issue #14151, its pinned README and `proof.md` were retrieved and opened. The issue and these materials address calibrated linear-response common-driver identification, phase-lag ambiguity, and a specific flare example; they do not derive population selection functions or fit flare-host population scalings. The hosted detailed materials for PCR-15490 and PCR-13525 were not opened, so only their accepted-index abstracts have been screened: do **not** claim those materials were reviewed or list them as relied-on references.
- Fresh GitHub issue searches around 12:11 UTC, in all states, returned zero results for quoted `PC-14240` or `PC-014240`; a `QPP` search returned two unrelated issue titles, and a `quasi-periodic` + `flare` search returned two magnetar issues. All responses say `incomplete_results: false`. These are lexical searches and do not cover synonyms, unpublished work, external literature, or subsequent issues. As with any search, do not present them as proof of universal novelty.

## The critical scientific increments

1. Hayes et al., *Statistical Study of GOES X-ray Quasi-Periodic Pulsations in Solar Flares*, arXiv:2004.11775v1, 2020, §3 and Appendix A (`../../research/submission-refresh/round11/sources/2004.11775.pdf`, also `2004.11775.txt`): 5519 C-class-and-above GOES events, QPP search using AFINO 6–300 s; period–duration association and no detected period–GOES-class association. The **original study already tested selection**: Appendix A injects Gaussian-enveloped sinusoids into 4096 **synthetic**, normalized modeled flare backgrounds, over 16 values each of flare duration, period and QPP duration, using 1% amplitude and about 0.01% white noise, then runs AFINO. It observes a missing long-period/short-duration region and interprets the remaining period-duration association as not fully explained by that test. Do not describe a model flare injection study or recognition of finite-window bias as novel per se. An advance has to identify additional assumptions, a new measured selection curve, a new empirical correction using appropriate real data and uncertainties, or a proved limit beyond that restricted injection grid. Do not represent one modeled synthetic test as a general validation or a correction of the observed population.

2. Kanaujiya et al., *Energy-Dependent Hard X-Ray QPP Modulation in M- and X-Class Solar Flares Observed by Aditya-L1/HEL1OS*, arXiv:2610.39866v1, 29 October 2026 (`../../research/submission-refresh/round11/sources/2610.39866.pdf`, `2610.39866.txt`; abstract also opened on arXiv). This is **not a virgin amplitude-depth comparison**: its sample includes 18 M-class events and the earlier X-class sample, across 8–11, 11–14, 14–17, and 17–20 keV. It uses EEMD and wavelet significance against red noise, estimates relative depths in QPP intervals, and reports mean/median depth increases toward higher photon energy. It explicitly warns that channel sample sizes and selection differ and that the observed contrast alone does not establish an intrinsic M/X difference. Thus an advance must **quantify** a new selection or uncertainty effect, provide a validated population correction under stated assumptions, or give a demonstrably sharper scoped result—not merely repeat that selection can matter or assert an uncorrected flare-class correlation. The summary juxtaposes a sentence about median trends with numerical values labeled *mean*, so identify the statistic carefully. GOES SXR and HEL1OS HXR bands and estimators are different and cannot be compared as if identical.

3. Lim et al., *A universal scaling between damping time and period of quasi-periodic pulsations from solar EUV brightenings to X-ray stellar flares*, arXiv:2607.17359v1, 19 July 2026, abstract and §3 (`../../research/submission-refresh/round11/sources/2607.17359.pdf`, `2607.17359.txt`): common fitted damping–period scaling across damped decay-phase EUV populations and consistency with published X-ray samples; this is a relationship between two QPP observables, not an estimate of intrinsic QPP-versus-host-flare relations after selection correction. Do not claim novelty for damping–period scaling alone.

Primary sources were actually opened from local source files. On 2027-01-01 online browser also opened the arXiv abstract/full-text cached version for 2610.39866, the arXiv abstract for 2004.11775, and arXiv abstract for 2607.17359. The IOP article by Kanaujiya et al. *Hard X-Ray Quasiperiodic Pulsations in X-class Solar Flares Observed by Aditya-L1/HEL1OS*, DOI `10.3847/1538-4357/aeaa40`, was also opened (2026 November 1): it previously studied energy scaling and a HEL1OS/GOES comparison in its X-class sample, so a generic X-class energy-scaling claim is also not new. The IOP article *A Large-scale Search for Evidence of Quasi-periodic Pulsations in Solar Flares*, DOI `10.3847/1538-4357/833/2/284`, was opened: it already discusses red-noise modeling, detrending pitfalls, GOES class, and M/X detection frequency.

## SHA-256 and source provenance

The snapshot's `requests.jsonl` is the source of the original retrieval times and URLs; the values below were independently recomputed 2027-01-01 12:07 UTC. Paths are relative to `PC-14240/survey/`.

| File | SHA-256 | Original fetch UTC / note |
|---|---|---|
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/join.txt` | `d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d` | 08:27:50 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/pc-14240.html` | `b6236b4a1113e75d27bfdc2f0d3ddd870af6208678529a3121d0e56d985b4ef6` | 08:27:53 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/founding.json` | `e016517ae23ed665373770ca81347a79127a9dc2312022a4a1282d5a78cd73f2` | 08:27:57 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/accepted.json` | `05c46b97f990e4d72ba0f47f0b018d7c7158dfe595bd7d4307f3e40d90bcc9c8` | 08:27:53 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/graph.json` | `d15a9371d6fed68d9dd2f737e7fe93d4acce3db6999f0077597ec949fa952565` | 08:27:51 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/index.json` | `8d08123ab64fa7ced8f26fc8a6c3003c29a425e70e9e9bced6e03ac043574928` | 08:27:51 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/solution.yml` | `db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f` | decoded from form API snapshot fetched 08:27:52 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/issues-14240.json` | `0fe84933701c2a2c13bcef2a1934d8f636bc6274bd6424af0b20c8fe2823a0e4` | checked 08:27:59 |
| `../../research/submission-refresh/round11/refresh-20270101T082750Z/review.json` | `d53d44ce877166bcaf9b01124ca475b73bd54b1b057b2b7a65bd5d28de5c4ef4` | snapshot-generated review |
| `../../research/submission-refresh/round11/related/PC-14240.json` | `229dcdda29edf0bf704e00b3ae2a0897b9289bcb97301af848f1e09939dd6714` | searched 08:28:57 |
| `../../research/submission-refresh/round11/sources/2004.11775.pdf` | `c4495d0a811915c48d722c0d480a1fe1ec6a146e395301c84371e0ace588ad9f` | 08:28:25, `https://arxiv.org/pdf/2004.11775` |
| `../../research/submission-refresh/round11/sources/2004.11775.txt` | `3ee42861cf91382817a550ddb2c13b7906233823effe681d2e0cc82b51de8568` | local text extraction |
| `../../research/submission-refresh/round11/sources/2610.39866.pdf` | `85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b` | 08:28:25, `https://arxiv.org/pdf/2610.39866` |
| `../../research/submission-refresh/round11/sources/2610.39866.txt` | `f4f727cc585a8c6fb6a910f4833895840f767867acfd03dfefa12262d36b10df` | local text extraction |
| `../../research/submission-refresh/round11/sources/2607.17359.pdf` | `f60fd5d00d8fe5369e7a6bca0395380f1f0f7ea8cfa68026c26dcfa978d3dd90` | 08:28:25, `https://arxiv.org/pdf/2607.17359` |
| `../../research/submission-refresh/round11/sources/2607.17359.txt` | `b45466592adf0d2077d85b1b76f4e02be47b79621db47128bb02753d9c1158a3` | local text extraction |
| `../../research/submission-refresh/round11/sources/1802.04180.pdf` | `fa93b5f715eb20dac0c0a7efa90cddd6526203380320f23bd13872f073578cf6` | 08:28:25, `https://arxiv.org/pdf/1802.04180` |
| `../../research/submission-refresh/round11/sources/1802.04180.txt` | `5059786ed9b0051611ac9328131250a17b9aeb7b9b55029583e1e64d881d21e6` | local text extraction |
| `HEL1OS-Xclass-2026.pdf` | `8cf495ef6b8d183e28ed81776c4a749ce00fb3850f890e930a182bf59a270adc` | ~12:13, `https://iopscience.iop.org/article/10.3847/1538-4357/aeaa40/pdf` |
| `inglis-2016.html` | `eeea3497bcf03e641b1ddba59bc4150ef204fb6a2d7163921479ad9370f05473` | ~12:13, `https://iopscience.iop.org/article/10.3847/1538-4357/833/2/284` |
| `inglis-2015.pdf` | `b5e4cd01525f61f1ffd3c3804d9ed63ae84714e326d10ee8646022e424f3f548` | 2027-01-01 ~12:24 UTC, `https://iopscience.iop.org/article/10.1088/0004-637X/798/2/108/pdf`; full paper opened; publisher PDF says all rights reserved and must not be redistributed |
| `inglis-2015.html` | `209df1266352945983cff90e1718628aa44c2d4b6c9441ee8f80e68ed9805c09` | 2027-01-01 ~12:24 UTC, `https://iopscience.iop.org/article/10.1088/0004-637X/798/2/108` |
| `issue-14151.json` | `7bbcec89031ac6e021f1d384ff79550216882bb0c4c1190fb7f86c831d27d665` | ~12:11, public GitHub issue API |
| `PCR-14151-README.md` | `aecc33e7b7d018976e12585ea7694827830fc93a7677195a16f9d2c68a739e5c` | ~12:11, pinned `3236b18dd73c95a82f726fc9ea2fed51624ffff5` |
| `PCR-14151-proof.md` | `9c71c2260dee05fdf6813f7bea2188507bb50f06ac2b76f012c54a1500745d91` | ~12:11, same pinned version |
| `live-issues-exact.json` | `840185ac69ff01c964c2bfead7f7b8a5a7764c3814155124f82ebe285189a90f` | ~12:11, quoted PC labels query |
| `live-issues-qpp.json` | `56da8b1caa174b2c502c50a89d2f4f4c74aace4a1c970ffab2c31acf09497a7d` | ~12:11, QPP query |
| `live-issues-flare.json` | `401a7b37f27c7abcec84ea9f071b80e4b51085e7e751cb79d467a674dd7fb310` | ~12:11, quasi-periodic + flare query |

For all official snapshot URLs and full UTC timestamps, see the actual opened `../../research/submission-refresh/round11/refresh-20270101T082750Z/requests.jsonl`; for PDF URLs and hashes see `../../research/submission-refresh/round11/sources/requests.jsonl`. Local HTML-to-text via BeautifulSoup was attempted but unavailable (`ModuleNotFoundError`); the founding record and HTML raw text were read instead. A web attempt to open the 2610 PDF URL directly failed in that browser, but the downloaded PDF was independently opened with `pdftotext`, and the browser opened the full-text result separately.

The #14151 pinned materials URLs are `https://github.com/QingyunQian/OpenProblemHunter/blob/3236b18dd73c95a82f726fc9ea2fed51624ffff5/problems/plasma/PC-014243-flare-phase-test/README.md` and the adjacent `proof.md`; its issue is `https://github.com/OpenRSI-Foundation/physics-commons/issues/14151`. The fresh queries use GitHub's `repo:OpenRSI-Foundation/physics-commons is:issue` filter. The direct PCR-14151 data-record URL returned HTTP 404; the issue and its pinned materials above were available.

AFINO's required 2015 reference has now been actually opened: A. R. Inglis, J. Ireland and M. Dominique, “Quasi-periodic pulsations in solar and stellar flares: re-evaluating their nature in the context of power-law flare Fourier spectra,” *Astrophysical Journal* 798:108 (2015), DOI `10.1088/0004-637X/798/2/108`. Its abstract and introduction discuss fitting QPP candidates against power-law Fourier continua instead of assuming white noise. The paper is a methods/motivation reference; the local diagnostic code is not an implementation of AFINO. The PDF and HTML are locally ignored and should not be redistributed.
