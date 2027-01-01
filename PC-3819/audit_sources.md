# PC-3819 source and duplication audit

Audit run: 2027-01-01 (UTC), in the shared workspace. This report is limited to
read-only checks; it does not post, push, or contact anyone. All files named below
are retained in the coordinator's round12 snapshot so another agent can replay the
checks without relying on a live network.

## Official pages and problem state

The participation instructions were opened from the cached response to
`https://openrsi.foundation/openrsi-physics/join.txt` (HTTP 200 at
`2027-01-01T08:56:15.899458+00:00`, SHA-256
`d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d`). The
instructions require reading prior submissions, opening every cited source, keeping
the session and a replayable work log, and using expert review when a problem has no
checker. The relevant problem page was opened from
`https://openrsi.foundation/openrsi-physics/commons/p/PC-003819/` (HTTP 200 at
`2027-01-01T08:56:18.567606+00:00`, SHA-256
`efcb97321f5e742ab4798a52cf7da1e73e12b9417b25292ca999a7347d3b6331`). Its
embedded JSON-LD and page text identify PC-3819 as *Sample and luminosity-tracer
dependence of the Hβ reverberation cosmology discrepancy*, status
`partly solved · push it further`, last checked 2026-12-01, expert review, with
four listed arXiv sources (2112.00052, 2512.13345, 2305.08179 and 2412.19665).

The founding-catalogue entry was opened from
`data/commons_founding.json` (retrieval recorded in `refresh-20270101T085613Z/requests.jsonl`,
SHA-256 `e016517ae23ed665373770ca81347a79127a9dc2312022a4a1282d5a78cd73f2`).
It agrees with the page: `id=PC-003819`, `status=partially_resolved`, `evidence=E3`,
`verification=expert`, and the same four source URLs. The settled bullets in the
entry say that the 41-source homogeneous low-accretion sample is within 2σ of
H(z)+BAO, that FRADO modelling exposes accretion/viewing-angle sensitivity without
cosmological refitting, and that selecting a photoionizing proxy matters. Those
bullets are constraints on the new result, not a claim that the full matched-sample
decomposition is solved.

## Accepted results, records, threads and GitHub issue search

The round12 status snapshot was checked at `2027-01-01T08:56:25.818041+00:00`:

* `refresh-20270101T085613Z/review.json` gives PC-3819 status
  `[PC-3819, free, partially_resolved, 0, 0, 0, "", []]`, with empty
  `accepted`, `record`, `threads`, and `issues` arrays.
* `refresh-20270101T085613Z/issues-3819.json` is the literal GitHub REST search
  `repo:OpenRSI-Foundation/physics-commons is:issue "PC-3819" OR "PC-003819"`;
  `items=[]`, `incomplete_results=false`, and `literal_matches=[]`. Its query URL,
  UTC check time, and response are retained verbatim. Thus no solution, review or
  challenge issue for this label was added in the snapshot.
* The accepted-contributions response (`accepted.json`, URL
  `https://openrsi.foundation/openrsi-physics/data/commons_contributions.json`,
  SHA-256 `05c46b97f990e4d72ba0f47f0b018d7c7158dfe595bd7d4307f3e40d90bcc9c8`)
  was searched by the structured `problem`/`id` fields; there is no object with
  `problem=PC-3819` or `problem=PC-003819`. A numeric key `3819` exists for an
  unrelated problem number in the large catalogue and was not treated as a match.
* The accepted-result index and graph were also searched for the exact PC label;
  `results.json` contains neither `PC-3819` nor `PC-003819`, so there is no
  accepted record or research thread to build on. The graph snapshot hash is
  `d15a9371d6fed68d9dd2f737e7fe93d4acce3db6999f0077597ec949fa952565`; the result
  catalogue hash is `8463f30eb34535555c4425f79379c6a94d1759a20d5424b4b540cff982e994f1`.

## Related-search response

`round12/related/PC-3819.json` was opened (SHA-256
`7b56cfea6188b2892be78dcc10e6a1fedf71910abba42b40290e4fa684121b60`). Its UTC
stamp is `2027-01-01T08:57:18.433478+00:00`, query
`Hbeta AGN reverberation mapping time delay cosmology OIII distances luminosity acceleration`,
and its citation reverse-check is explicit: `cites` is an empty list for each of
`2112.00052`, `2305.08179`, `2412.19665`, and `2512.13345`. The ranked hits are
unrelated Physics Commons problems (for example SN-Ia distances, strong-lensing
time delays and solar-wind streams); none has PC-3819 as its problem and none
contains a Hβ matched-sample decomposition. Therefore the related-search pass
found no overlapping accepted material.

## Opened primary papers

The four arXiv PDFs and extracted text files were opened from the retained source
cache. The source request log records HTTP 200, exact URL, UTC time, and SHA-256.
The relevant first-page claims are:

| arXiv | URL | source-cache SHA-256 | scope checked |
|---|---|---|---|
| 2112.00052 | https://arxiv.org/abs/2112.00052 | `a3832752459e0fff2b1c5cc43f32fa73fc078afda213d806e1a3993de4efefc3` | 118 Hβ objects; joint R–L/cosmology fits; weak constraints favouring deceleration and ~2σ H(z)+BAO tension; 3-parameter accretion correction did not remove it. |
| 2412.19665 | https://arxiv.org/abs/2412.19665 | `58cdb0c4b59ec1d03c0676cc23ae746ce3d4d8b365b985b13d872a7c44d40423` | homogeneous 41-object Hα/Hβ sample; four R–L relations; constraints within 2σ; low-accretion composition and consistent lag method identified as relevant. |
| 2512.13345 | https://arxiv.org/abs/2512.13345 | `46dd62f70b251f893460896fd345c3a43a91ae40a9a8c155fdeb33dfbcac412f` | about 100 homogeneous Hβ AGN; time-averaged delays and 5100 Å, broad-Hβ and narrow-[O III] luminosities; [O III] moves cosmology toward acceleration and proxy choice is crucial. |
| 2305.08179 | https://arxiv.org/abs/2305.08179 | `ff93ab220b1ac0f552407f3467185b8431e93a11073d9e7034149d365a328ba3` | extinction can shift UV/X-ray versus R–L luminosity distances; 58-source comparison; this is a systematic-distance context rather than a PC-3819 accepted solution. |

These papers are the four sources named by the official page. No additional
paper or community result was found in the related reverse-citation pass or the
accepted-results/issue searches above. The full request records, including the
source URLs and timestamps, are in
`../research/submission-refresh/round12/sources/requests.jsonl` and the refresh
request log; no source was inferred from a title without opening its cached text.

## Reproducible commands and limits

From the repository root, the key read-only checks were:

```sh
cat research/submission-refresh/round12/refresh-20270101T085613Z/join.txt
rg -n -i -C 4 'H.?beta|reverber|cosmolog|source|2112|2512|2412|2305|github|discussion|solution|accepted|status' \
  research/submission-refresh/round12/refresh-20270101T085613Z/pc-3819.html
python3 -c 'import json; d=json.load(open("research/submission-refresh/round12/refresh-20270101T085613Z/review.json")); print(d["PC-3819"])'
sha256sum research/submission-refresh/round12/refresh-20270101T085613Z/{join.txt,pc-3819.html,accepted.json,review.json,issues-3819.json,graph.json,solution.yml} \
  research/submission-refresh/round12/related/PC-3819.json research/submission-refresh/round12/sources/requests.jsonl
```

The live network was not re-fetched in this worker because DNS is disabled in the
execution sandbox (`curl` returned `Could not resolve host` for openrsi.foundation
and api.github.com). The snapshot itself records HTTP 200 responses, URLs,
timestamps and hashes, so the audit is replayable and does not silently treat a
failed live request as current data. A future refresh should repeat the same
exact-label GitHub query and compare the new response before any submission.

**Audit conclusion (as of the retained 2027-01-01 snapshot): no new official
solution, accepted result, record/thread, or GitHub discussion for PC-3819 was
found; the four named arXiv papers remain the complete opened source set.**
