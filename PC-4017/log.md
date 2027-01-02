# PC-4017 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:18:47.582328+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-004017/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. 

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round1701`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round1701/refresh-20270101T171842Z`, `research/submission-refresh/round17/related/PC-4017.json` and the adjacent sources request log.

## 2027-01-01 18:17–18:21 UTC · Figure reconstruction and analysis

Read the saved `join.txt`, problem page, `related/PC-4017.json`, and `research/control/r17-4017-inputs.txt`. Read Mucciarelli et al. 2019 (`1811.10626.txt`, especially sections 2–4 and Figure 5) and Lapenna et al. 2016 (`1606.09256.txt`, sections 2–3 and Table 1). The former states 19 AGB and 14 RGB targets, a 105 K mean AGB photometric-versus-spectroscopic temperature difference, and an approximately −0.1 dex sodium difference for [O/H] > −1.4. Its Fig. 5 legend says a plotted arrow is an upper limit. The latter used 20 AGB targets, Gratton 1999 sodium NLTE corrections, and a different temperature scale. The 100 K temperature shift cannot be interpreted as a sodium abundance shift without sodium sensitivity calculations. Direct matching of published figure markers to stellar IDs is unavailable.

Commands, run from `<workspace>` unless otherwise stated:

```sh
tar tf research/submission-refresh/round17/sources/1811.10626.source
tar xf research/submission-refresh/round17/sources/1811.10626.source -C /tmp f5.eps ms.tex
head -100 /tmp/f5.eps
tail -180 /tmp/f5.eps
rg -n '255|CF M| -[0-9]+ M| [0-9]+ M' /tmp/f5.eps
sed -n '870,1058p' /tmp/f5.eps
pdftoppm -f 9 -l 9 -png -r 100 -singlefile research/submission-refresh/round17/sources/1811.10626.pdf /tmp/pc4017-page9
mkdir -p PC-4017/submission
cp /tmp/f5.eps PC-4017/submission/f5.eps
python3 PC-4017/submission/analyze.py
sha256sum PC-4017/submission/f5.eps research/submission-refresh/round17/sources/1811.10626.source
python3 PC-4017/submission/analyze.py > PC-4017/check_output.txt
```

The initial assertion expected 19 filled AGB markers and failed with `(13, 18)`; inspection of Figure 5 found 18 filled AGB circles, 13 filled RGB squares and one RGB oxygen upper-limit square. Changed the assertion to 18. Avoided assuming that the missing plotted detection is a particular named star, even though an earlier analysis mentions one star without oxygen.

The EPS source `f5.eps` has SHA-256 `a74a75ae122dd6b436c13d707aa4c74d4f5be49b4df5f7e2d320eab836468ea9`; the original compressed source archive has SHA-256 `d9b17dae601c3c4d5d495f1d047db32f2827b942265c2d8de13212da1858e6d7`. Read the PDF page rendering to confirm colors and axes. Extracted marker polygon bounds and converted from the plot rectangle. The >−1.4 sample contains 18 and 11 detections; unadjusted difference −0.10804, common-slope adjusted difference −0.13869. Derived the exact group-constant differential correction formula and checked it with a transformed-data refit. A preliminary source title in README was corrected against the 2016 paper itself. Full numerical results, seeded bootstrap and nearby-threshold sensitivity appear in `check_output.txt`.

Limitations: plotted positions are not an electronic stellar catalog; uncertain overplotting, selection and systematics are unaccounted for. There is no evidence in these data to assign individual IDs or calculate real 3D NLTE corrections. Full expert review is needed.

## 2027-01-01 18:45–18:50 UTC · Independent extraction and reselection audit

Read the existing README, issue, script, saved problem screening, the original paper sections 2–4 and Figure 5, and Lapenna et al. section 3 and Table 1. The latter has [O/Fe II] errors 0.01–0.07 dex for AGB detections, from a different analysis, so those numbers motivate sensitivity scales only. Mucciarelli et al. report spectroscopic minus photometric temperature means −105 K AGB and +1 K RGB, hence −106 K differential. No Na or O temperature derivative is inferred from Fe.

Commands from `<workspace>`:

```sh
pwd
rg --files -g '*4017*' -g 'AGENTS.md' -g 'README*' -g 'log.md' | head -100
ls -la PC-4017
rg --files PC-4017
git -C PC-4017 status --short
git -C PC-4017 log -3 --oneline
cat PC-4017/README.md PC-4017/issue.md
cat PC-4017/submission/analyze.py
cat PC-4017/log.md
cat research/control/r17-4017-inputs.txt
rg -n -i 'uncertaint|error|oxygen|sodium|temperature|sensitivity|dex|figure 5' research/submission-refresh/round17/sources/1811.10626.txt
sha256sum PC-4017/submission/f5.eps research/submission-refresh/round17/sources/1811.10626.source
cat research/submission-refresh/round17/related/PC-4017.json
sed -n '110,160p;200,230p;315,326p' research/submission-refresh/round17/sources/1811.10626.txt
rg -n -i 'uncertaint|error|temperature|100 K|sodium|oxygen|table 2' research/submission-refresh/round17/sources/1606.09256.txt
head -110 PC-4017/submission/f5.eps
sed -n '165,185p;255,300p;320,327p' research/submission-refresh/round17/sources/1606.09256.txt
sed -n '870,930p;1000,1065p' PC-4017/submission/f5.eps
python PC-4017/submission/reselection.py
python3 PC-4017/submission/reselection.py
sed -i 's/re.fullmatch(r/re.search(r/' PC-4017/submission/reselection.py
python3 PC-4017/submission/reselection.py > PC-4017/reselection_output.txt
tar tvf research/submission-refresh/round17/sources/1811.10626.source | head -15
sh PC-4017/submission/verify_source.sh research/submission-refresh/round17/sources/1811.10626.source
```

`python` resolved to Python 2.7, causing a syntax error on an f-string. The first Python 3 run produced `(0, 18)` because RGB lines also contain relative movements before absolute line coordinates. Switching the independent scanner from full-line matching to a search fixed extraction, giving `(13, 18)` and agreement with saved prior coordinates to 0.000006 dex. Calibration and axis labels were not independently reconstructed by a second method, which remains a limitation. Source extraction and byte comparison passed. Simulation seeds, draws, shifts, coefficients, piecewise intervals, and quantiles are in the executable script and `reselection_output.txt`. The analysis treats the RGB shift as zero in its temperature parameterization and cannot establish actual atmospheric responses.

To verify the committed tree, run `git archive HEAD | tar -x -C <empty-directory>` followed by both Python scripts and compare their outputs to the two committed output files. The original script requires NumPy and SciPy, the new script NumPy. The source-verification script accepts the locally cached archive for an offline byte comparison or downloads the pinned arXiv v1 source when called without arguments.

Verification before the final log update used the following commands. Both generated outputs matched the tracked output files byte for byte, `git diff --check` was clean, and the offline source verification printed `OK` and `Author source figure matches the included f5.eps byte for byte.`

```sh
python3 PC-4017/submission/analyze.py > /tmp/pc4017-original.out
cmp PC-4017/check_output.txt /tmp/pc4017-original.out
python3 PC-4017/submission/reselection.py > /tmp/pc4017-reselection.out
cmp PC-4017/reselection_output.txt /tmp/pc4017-reselection.out
git -C PC-4017 diff --check
mkdir -p /tmp/pc4017-archive-9ba102b
git -C PC-4017 archive HEAD | tar -x -C /tmp/pc4017-archive-9ba102b
cd /tmp/pc4017-archive-9ba102b
python3 submission/analyze.py > /tmp/pc4017-archive-original.out
cmp check_output.txt /tmp/pc4017-archive-original.out
python3 submission/reselection.py > /tmp/pc4017-archive-reselection.out
cmp reselection_output.txt /tmp/pc4017-archive-reselection.out
sh submission/verify_source.sh <workspace>/research/submission-refresh/round17/sources/1811.10626.source
sh submission/verify_source.sh
```

The last command initially failed inside the restricted network sandbox because DNS could not resolve arxiv.org. Running the same command with approved network access downloaded the pinned v1 source and printed `OK` plus `Author source figure matches the included f5.eps byte for byte.` The final commit must be archived and replayed again after recording this result.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:41.385781+00:00 returned the following direct solution issues for this problem: none. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 4017
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:04.858494+00:00. Listed accepted results at that snapshot were none. See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 3 commands reproduced 2 stored output file(s) at the reviewed revision.

Zhang [#19410](https://github.com/OpenRSI-Foundation/physics-commons/issues/19410) considers a reconstructed stellar sample with line-formation prescriptions and resampling. Here we use the published Figure 5 marker positions to derive the full piecewise cancellation boundary under differential oxygen shifts and reselection, conditional on the common-slope model. These estimates condition on different data and error models. The raw file host timed out. We retrieved the pinned files through GitHub’s contents API and checked the following texts.

- [#19410 manuscript](https://github.com/yizhizhangxiu/PC-4017-NGC6752/blob/76ed031fcdb29f6453c86a44d00d381addc2b13d/README.md), SHA-256 `ca7b1d52b94ed6244d9773b04b046b1dfc87612ef347781168f0e6bb853f1892`.
