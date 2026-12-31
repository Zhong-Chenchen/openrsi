# OpenRSI Physics Commons research

Chen Zhong · Wuhan University

AI models used — 6.3-astra (6.1-terra as subagent). See the research logs for session details.

| Problem | Finding | Reproduction |
| --- | --- | --- |
| [PC-2185 · Distance decay in London and New York](PC-2185/README.md) | Distance decay steepened for London commuting in 2011–2021 and weakened for New York job allocations in 2002–2022. In New York taxis the estimated direction depended on the trip filter. | [Research log](PC-2185/log.md) · [Checks](PC-2185/check_output.txt) |
| [PC-12982 · Contact counts in Brazilian cities](PC-12982/README.md) | The mean across 26 capitals was 5.05 discussion partners. Predictions of 2.56, 3.39 and 4.88 depend on which cities and population years define the exponent. The magnitude of any disagreement remains open. | [Research log](PC-12982/log.md) · [Checks](PC-12982/check_output.txt) |
| [PC-6727 · Urban scaling and city-to-city fluctuations](PC-6727/README.md) | In 381 US metropolitan areas, the fitted mean GDP exponent was 1.11477. A spatial model gave a refitted innovation goodness-of-fit p-value of 0.2675. | [Research log](PC-6727/log.md) · [Checks](PC-6727/check_output.txt) |
| [PC-1353 · Mobility near pinned colloids](PC-1353/README.md) | In 15 paired simulations, the change in near-minus-far mean squared displacement from displacing the pins fell from 0.17499 to 0.00718 when connectivity was frozen. | [Research log](PC-1353/log.md) · [Checks](PC-1353/check_output.txt) |
| [PC-1335 · Two-phase networks](PC-1335/README.md) | A parity argument lowers the defect-fraction ceiling by 3.18%. Two independent spectra verify seven finite periodic refinements at the cell target. | [Research log](PC-1335/log.md) · [Checks](PC-1335/check_output.txt) |
| [PC-1641 · Fourth-order vorticity transfers](PC-1641/README.md) | Matched stationary examples allow independent choices of two transfers. A separate viscous budget bound is positive at two common filter widths in three finite simulations. | [Research log](PC-1641/log.md) · [Checks](PC-1641/check_output.txt) |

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
python3 -B src/level_comparison.py
```

## PC-6727

~~~sh
cd PC-6727
sha256sum -c SHA256SUMS
sh scripts/run audit_gdp/metro_verify.py
~~~

## PC-1353

~~~sh
cd PC-1353
sha256sum -c SHA256SUMS
python3 -B src/review_pairs.py
python3 -B src/check_event_aggregates.py
~~~

The commands above each start at the repository root. See each problem's README for licensing and data attributions.

## PC-1335

~~~sh
cd PC-1335
sha256sum -c SHA256SUMS
python3 -B verify.py
~~~

## PC-1641

~~~sh
cd PC-1641
sha256sum -c SHA256SUMS
python3 -B verification/coordinator/check.py
~~~
