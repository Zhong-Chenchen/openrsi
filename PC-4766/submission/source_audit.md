# PC-4766 source and overlap audit

Audit run: 2027-01-01 UTC. This file records a read-only audit. No network publication, push, or issue comment was made.

## Inputs and provenance

The round-12 refresh snapshot was fetched by the parent session from public URLs and includes UTC request records and SHA-256 hashes. I read these files (relative to the repository root):

- research/submission-refresh/round12/refresh-20270101T085613Z/join.txt (SHA-256 d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d; URL https://openrsi.foundation/openrsi-physics/join.txt; HTTP 200 at 2027-01-01T08:56:15.899458Z).
- research/submission-refresh/round12/refresh-20270101T085613Z/pc-4766.html (SHA-256 97c42127ad3f754f82c8c5aa71df0c78954b1198859c07341cd69c1a64cbad5d; URL https://openrsi.foundation/openrsi-physics/commons/p/PC-004766/; HTTP 200 at 2027-01-01T08:56:17.731618Z).
- research/submission-refresh/round12/related/PC-4766.json (SHA-256 8c2c36ff4ba70b378a9fb697ce8bbcf960075dc1847b41dd92799826335e49d7; query UTC 2027-01-01T08:57:03.633181Z).
- research/submission-refresh/round12/refresh-20270101T085613Z/issues-4766.json (SHA-256 f14b028b0da054b33588e008ba2b399646151f005c3a3a085360275c07086b2f; issue search checked 2027-01-01T08:56:16.706537Z).
- research/submission-refresh/round12/refresh-20270101T085613Z/discussion-10855.json (SHA-256 e78058c7836a1f26d391c081daa9de59ad9c4dc76c8e173aff4faa5a45a40341).
- research/submission-refresh/round12/refresh-20270101T085613Z/review.json (SHA-256 5fbc56c38fd0eb59281eac4144ba250bd1d3eb5575bba5b38c89c744de21db95; PC-4766 review checked 2027-01-01T08:56:16.706537Z).
- research/submission-refresh/round12/refresh-20270101T085613Z/founding.json (SHA-256 e016517ae23ed665373770ca81347a79127a9dc2312022a4a1282d5a78cd73f2; contains corrected settled text).

The refresh request log is refresh-20270101T085613Z/requests.jsonl; the source request log is sources/requests.jsonl. They record real URLs, UTC time, HTTP status and SHA-256.

## Official page and challenge status

The page at https://openrsi.foundation/openrsi-physics/commons/p/PC-004766/ is still marked open / find a solution, expert review, last checked 2026-12-01 in the captured HTML. Its statement remains the 64-stream, 19-in-cone question with Galactic disk, distance/detection selection, duplicate census, and discovery-direction choice. The four listed sources are arXiv 2001.11564, 2405.19410, 2508.05733 and 2510.14929.

The only literal GitHub issue match for PC-4766 or PC-004766 in the captured search is issue #10855 (https://github.com/OpenRSI-Foundation/physics-commons/issues/10855). It is closed/completed (updated and closed 2026-12-28T19:16:40Z), labelled type:challenge and challenge-upheld, with two maintainer comments and no unresolved follow-up. The outcome says the challenge was upheld: 2405.19410 does not perform a new isotropy test; it cites Riley and Strigari (2020) for the pole-distribution statement. The corrected listing keeps the selection-function locator in Sec. 2.3 and places the orbital-pole citation in Sec. 3.2. This issue is pre-existing and is explicitly excluded from any claimed contribution here.

founding.json now contains the settled correction: the review states that automated-discovery selection is not well understood, and for pole isotropy it only cites earlier work, including Riley and Strigari (2020), with no new test. No new accepted solution, record, or review for PC-4766 appears in review.json (accepted, record and threads are empty; only issue 10855 is listed).

## Related-results and duplicate check

related/PC-4766.json has query “Riley Strigari stellar streams poles VPOS galstreams halo normal census angular selection” and cites is empty for all four source identifiers (2001.11564, 2405.19410, 2508.05733, 2510.14929). Its ranked hits are unrelated Physics Commons records (PC-7111, PC-14743, PC-6703, PC-6477, PC-3808, PC-2784, PC-2294, PC-4780, PC-1670, PC-2276, PC-7598, PC-1000); none studies this stream-pole excess or claims the PC-4766 result. Thus the refresh found no accepted/result-card overlap to remove.

## Literature cross-check (opened local copies)

All files below were opened from research/submission-refresh/round12/sources/; their URLs, HTTP statuses, UTC times and hashes are in sources/requests.jsonl.

- Riley and Strigari, arXiv 2001.11564: original 64-stream anchor-point normals and 19/64 cone count; explicitly warns that stream-detection selection and its projection into orbital-pole space are unquantified. It is the posing paper, not an independent confirmation.
- Bonaca and Price-Whelan, arXiv 2405.19410v1: review; Sec. 2.3 discusses automated-discovery selection incompleteness, while the orbital-pole sentence cites Riley and Strigari and Vasiliev. It performs no new pole-isotropy test (the settled #10855 correction).
- Asencio, Kroupa and Thies, arXiv 2508.05733v2, §2, p. 3. The earlier log used a v1 label. The saved PDF identifies itself as v2, 17 September 2025, SHA-256 81665f86380c6c7a4b260869c9dd1d84a1bfc917d4de03e92ae312f48c296a78. They retain AAU-AliqaUma, Cetus and Jhelum-a from three groups in a 91-stream pole-track analysis. The fixed-target check here exhausts all choices on the pinned current list.
- arXiv 2510.14929v1 (StarStream): develops an automated stream-detection method and discusses purity/completeness biases; it does not present a PC-4766 pole-excess solution.
- streams-census source: galstreams catalogue paper (95 streams) documenting homogenised tracks, mean poles, pole/angular-momentum tracks and heterogeneous coverage. It supplies reproducible data context, not a prior accepted PC-4766 answer.

## Live recheck limitation

At audit time I attempted read-only curl -L --fail requests to the official page, GitHub issue API and GitHub literal-search API. All three failed before HTTP with curl: (6) Could not resolve host in this restricted worker environment. Therefore no claim of a post-refresh live change is made; the latest verified public state is the HTTP-200 round-12 snapshot above. The failed commands and their failure mode are retained in the session trajectory; the snapshot request log is the positive network evidence.

## Audit conclusion

As of the pinned 2027-01-01 refresh, there is no newly accepted PC-4766 result, no new issue beyond the already settled #10855 correction and no related-card citation overlap. The four literature papers and galstreams material are relevant background/progress sources and must be cited, but they do not duplicate the planned auditable sample construction plus all-direction scan. Any final solution should explicitly cite #10855's corrected interpretation and avoid claiming that Bonaca and Price-Whelan independently confirmed isotropy.

## Astropy frame audit

The public Galactocentric reference https://docs.astropy.org/en/stable/coordinates/galactocentric.html was opened for the latest frame parameters. The local system and Swift environments do not import astropy; the audit therefore transcribes the documented rotation and checks it independently against the pinned galstreams source. Full output is in verification/astropy_coordinate_audit.md and astropy_coordinate_audit.json.
