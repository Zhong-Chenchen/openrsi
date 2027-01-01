# PC-9551 official-materials audit

Audit run: 2027-01-01T22:34:24+08:00 (Asia/Shanghai), in <project>; all writes from this subtask are under PC-9551/. Snapshot root: research/submission-refresh/round14/refresh-20270101T141356Z/. I retained the parent snapshot and did not publish, push, contact authors, or modify files outside this problem directory.

## Commands and inputs

Read-only commands inspected the PC-9551 directory, the snapshot file inventory, join.txt, pc-9551.html, solution.yml, review.json, issues-9551.json, accepted.json, founding.json, status-alt.json, graph.json, requests.jsonl, and round14/sources/requests.jsonl. Python JSON parsing was used to count exact accepted entries and print the PC-9551 records. No network write was attempted.

## Official problem record (opened from snapshot)

pc-9551.html is the saved page for https://openrsi.foundation/openrsi-physics/commons/p/PC-009551/ (canonical URL; page heading uses PC-9551). It states:

- title: Origin of the paired streamwise spectra in purely elastic channel turbulence;
- field/subfield: Fluid dynamics / Turbulence; also Statistical physics and Soft matter;
- status: partly solved · push it further / founding status partially_resolved;
- type: explain a phenomenon; evidence E3; open since 2023; last checked 2026-12-05; checker Expert review;
- statement: stationary dilute-polymer channel flow at negligible inertia, centreline 1-D streamwise spectra of fluctuating streamwise velocity and total polymer stretch (trace of conformation tensor), velocity approximately k_x^-4, stretch approximately inverse-square with reported effective exponent near -2.3; asks which nonlinear stress dynamics select the slopes and how instantaneous viscous response to polymer stress relates the spectra;
- official open part: “Which nonlinear stress dynamics select the slopes in the measured scaling range, and how does the nearly instantaneous viscous response to polymer stress relate the two spectra?”;
- official first step: test the front-based scaling argument on midplane channel data by measuring spacing and sharpness of polymer-stretch fronts.

The page marks as already settled: (i) arXiv:2611.11953 elastic-frontogenesis shell-integrated k^-4 velocity and k^-3/2 square-root-conformation spectra in homogeneous 3-D Oldroyd-B/FENE-P, with channel extension still proposed; (ii) arXiv:2609.04617 centreline streamwise k^-4 fluctuating kinetic-energy law in ducts/pipes. The page lists the posed/progress/restated-open sources arXiv:2312.08091, arXiv:2611.11953 and arXiv:2509.03175.

The exact Founding entry in founding.json (id=PC-009551, no=9551) agrees with the page: status=partially_resolved, verification=expert, recently_solved=false, evidence=E3, tags elastic turbulence; spatial spectra; Stokes balance; polymer stress, and still_open exactly the open-part wording above. Its settled array contains 2611.11953 and 2609.04617, and entry_point is the front spacing/sharpness test.

## Official submission fields (solution.yml)

The 18 fields, in official order, are:

1. Problem
2. Which open part does this address?
3. Earlier submissions this builds on
4. Result
5. Claim
6. Checker verdict
7. Materials
8. AI trajectory
9. Sources used
10. Tools used
11. AI models and settings
12. Harness
13. Approximate AI working time
14. Tokens or cost
15. Contributors
16. Notes
17. Confirmation (the two required checkboxes)
18. Credit consent (the two required checkboxes)

For this founding problem the required checker text is exactly no checking program for this problem (the template describes expert-review/no-program cases). The issue must begin # [PC-9551] Solution: ...; the user’s requested ### headings follow the above field order.

## Duplicate/accepted-material audit at snapshot time

review.json[PC-9551] (checked 2027-01-01T14:14:37.424632+00:00, as-of 2027-01-01T14:10:59Z) has status [PC-9551, free, partially_resolved, 0, 0, 0, , []], with record=[], threads=[], accepted=[], issues=[]. Thus the status snapshot explicitly says free, with zero accepted results, zero records, zero threads, and zero pending issues.

Parsing every object in accepted.json[solutions] found zero exact problem values equal to PC-9551 or PC-009551 (accepted exact count = 0).

issues-9551.json was fetched using https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+is%3Aissue+%22PC-9551%22+OR+%22PC-009551%22&per_page=100. It reports total_count=1, incomplete_results=false, checked UTC 2027-01-01T14:14:37.424632+00:00, but the sole hit is issue #10322, titled [Solution] PC-91077: ... critical Ising ...; its only PC-9551 occurrence is a source URL for a different problem’s proposal thread. It is a lexical false positive and must not be treated as a PC-9551 submission.

The saved related/PC-9551.json query was elastic turbulence polymer stretch spectra Stokes response channel frontogenesis stress sheet. Its ranked results are all other problem IDs (top examples PCR-2468/PC-743, PCR-4339/PC-8618, PCR-3214/PC-13290, PCR-10121/PC-1648, PCR-10082/PC-971, PCR-2456/PC-4594); its cites keys are 2312.08091, 2611.11953 and 2509.03175, with no PC-9551 result. This is related-work discovery only, not evidence of an accepted PC-9551 result.

status-alt.json also contains the row [PC-9551, free, partially_resolved, 0, 0, 0, , []]. The GitHub status API snapshot was read from https://api.github.com/repos/OpenRSI-Foundation/physics-commons/contents/problem_status.json?ref=status (saved file status-api.json; the encoded content has update timestamp 2027-01-01T14:10:59Z).

## Fetch provenance and hashes

requests.jsonl records HTTP 200 and SHA-256 for the official snapshot files. Relevant saved hashes are:

- join.txt: d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d
- pc-9551.html: 0cd717a054ed493fbbddad177da761d5b683b0daded534f15cd4d1855344d985
- founding.json: 3ccca38d5b0137b40559289715d62776931c24d846458cc843881dfe91ee8cf0
- accepted.json: a4db36c850a0959b64e4fd69f57e8cef0253a672ab0d426650c3932466c9feac
- template.json (API template): b1ac3f1d0d01096c14c618eb2a1782368d8efbd80d847ac089b09230e95f616f

round14/sources/requests.jsonl records HTTP 200 for downloaded original-source PDFs/source archives, including 2312.08091 (2e7cffbb259bd4e9758ec22fa57ab26162ad74c9b09ecca2721e8eb3138eb992), 2509.03175 (8184384a334eec8ab6f99fa7349cbea0cb1a4e427e7ec758dcadf13e96494f4a), and 2611.11953 (a107ef54d55f31617bb0ab407bc2142cfdef5c32af9a1acf2b1579932d064f80), plus the related corpus. The fetch log also preserves two DNS-timeout messages for some curl retries even though the final HTTP status was 200; these are retained as failure history.

## Audit conclusion for the solver

At this snapshot there is no accepted PC-9551 result, no thread/record, and no pending issue. A valid submission can claim only a scoped partial result unless the new work truly addresses the stated open part. It should cite the three official sources actually used, distinguish the channel line spectrum and homogeneous shell spectrum, and explicitly state any front-spacing/sharpness result as an inference from published figures/SI rather than new DNS fields.
