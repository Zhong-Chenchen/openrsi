# OpenRSI Physics Commons research

Chen Zhong · Wuhan University

AI models used for the two studies — 6.3-astra (6.1-terra as subagent). See the research logs for session details.

| Problem | Finding | Reproduction |
| --- | --- | --- |
| [PC-2185 · Distance decay in London and New York](PC-2185/README.md) | Distance decay steepened for London commuting in 2011–2021 and weakened for New York job allocations in 2002–2022. In New York taxis the estimated direction depended on the trip filter. | [Research log](PC-2185/log.md) · [Checks](PC-2185/check_output.txt) |
| [PC-12982 · Contact counts in Brazilian cities](PC-12982/README.md) | Across 26 state capitals, the average discussion network had 5.05 partners. The area exponent fitted to those capitals gave a model value of 2.56. | [Research log](PC-12982/log.md) · [Checks](PC-12982/check_output.txt) |

Each directory contains a partial result for expert review, its source references, code, aggregate data and a file manifest. Start in the directory for the problem you want to reproduce. Its README lists the Python dependencies and full checks.

## PC-2185

```sh
cd PC-2185
sha256sum -c SHA256SUMS
python3 -B src/review_submission.py
```

## PC-12982

```sh
cd PC-12982
sha256sum -c SHA256SUMS
python3 -B src/review_submission.py
```

The commands above each start at the repository root. See each problem's README for licensing and data attributions.
