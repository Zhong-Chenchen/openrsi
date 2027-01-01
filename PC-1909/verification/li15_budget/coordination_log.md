# PC-1909 · Coordinating audit log, 2026-12-30 UTC

Local work only, using the existing PC-1909 input cache. The durable session contains the initial source-search and coordination history. Times below use UTC, observed in command results or the enclosing interval. This audit used the standard library of python3, no randomized sampling, and no DFT execution. See [protocol](protocol_source.md), [derivations and replay instructions](README.md) and the [problem session log](../../log.md).

## 03:50–03:58 · Inputs and anomaly checks

Read the local task in datasets/physics-commons-git/tasks/PC-001909/environment/task/task.md, PC-1909/log.md, results/cheon_all_aggregate.csv, results/cheon_stratified.txt, scripts/aggregate_summary.py, scripts/parse_cheon_summary.py, scripts/stratify_cheon.py, the source manifest, the local copy of the GNoME data description, and Cheon et al. v3 sections 0.1.1, 0.1.3, Methods and Table 1. At the time of the initial check PC-1909/README.md and issue.md did not yet exist. The research thread has subsequently written them. The site, GitHub and official export screens are recorded in [the coordinating log](../../log.md).

~~~sh
cat datasets/physics-commons-git/tasks/PC-001909/environment/task/task.md
cat PC-1909/results/cheon_all_aggregate.csv PC-1909/results/cheon_stratified.txt
cat PC-1909/scripts/aggregate_summary.py PC-1909/scripts/parse_cheon_summary.py PC-1909/scripts/stratify_cheon.py
cat PC-1909/sources/README.md PC-1909/sources/raw/DATASET.md
rg -n -i 'step size|POTIM|Li15|k-point|converg' PC-1909/sources/text/2012.02920.txt
sed -n '115,184p' PC-1909/sources/text/2012.02920.txt
sed -n '400,442p' PC-1909/sources/text/2012.02920.txt
sed -n '530,620p' PC-1909/sources/text/2012.02920.txt
~~~

The initial Python probes split each of the 27 summary files on comma-space, tallied column counts and message prefixes, then counted warnings with finite energy, ionic false step counts, and the intersection of electronic-false and ionic-false labels. Each of 113,092 rows has nine fields. The simple energy-present criterion included three extra Float overflow warnings (Li2Si2O5_01_700004 and Li4Si1O4_01_500044, _600213). With empty messages only, 75,090 rows are clean. No dual-false case was found. Twenty-two Li13Si4_02 ionic-limit rows stop at 1,000 while 1,934 stop at 2,000. SiO2_06–09 and Li2Si2O5_01 use 3,000. The PC-1909 thread subsequently corrected the baseline in its own repository. Detailed replays are in scripts/audit_warning_rows.py and scripts/cap_distribution.py there. The first version of the family totals additionally included SiO₂ in Li–Si–O. The research thread corrected the family selector during this audit.

## 03:58–04:06 · Li₁₅Si₄ reproduction

Inspected the five Li15Si4 summaries by head and Python set intersections of job IDs. The five-way complete intersection has 781 IDs. The p arm spans all four variant ID sets. Comparing default against p gives 784 common IDs, 775 with measured starting metadata. For the paired analysis retain all 800 variant starts, including all missing and error outcomes. There are 388 one-unit and 403 two-unit p starts with observed descriptors, and nine without. Baseline check first completed near 04:02. Table 1 counts matched exactly and every mean matched after rounding. [Input digests and outputs](source_baseline.txt)

All commands below use research/verification/PC-1909 as the current working directory. The initialization and table probes are incorporated into the scripts; stdout is retained verbatim.

~~~sh
python3 -B baseline.py
~~~

## 04:06–04:10 · Matched transitions and cap curves

Documented the exploratory protocol after checking the terminal transitions and ID block counts. First run of python3 -B budget.py stopped at an assertion that block positions ran from 0 through 99. The set differences had 000100 in place of 000000 and analogues in all eight blocks. The corrected one-based range 1–100 exhausts the IDs exactly. The failed output remains at [attempt-1.txt](attempt-1.txt), for local retention only. The adjusted run exited 0 and produced [budget.txt](source_budget.txt) and [curves.csv](curves.csv). The clean p count first beats the fixed controls at their full 2,000-step cap at 1,068. With a common cap on both sides the strictly favorable intervals are instead 73–77 and 79–2,000.

~~~sh
python3 -B budget.py
wc -l curves.csv
sha256sum baseline.py baseline.txt budget.py budget.txt curves.csv protocol.md
~~~

## 04:10–04:17 · Total work and size weighting

Follow-up after viewing the cap counts. An exploratory Python sum of clean and known-censored step counts, plus the missing cap allowance, gave an upper charge of 448,379 for p. A second calculation compared the sorted per-ID minima for each arm and the best of the four. Both probes were folded into the calculations below. The per-start comparator can obtain at most 764 at that work level. At 1,068 steps per p path the mixed comparator can obtain as many as 735, and at the full cap two 100-ID blocks separately admit comparator leads. The additional price sensitivity was motivated by the 19- versus 38-atom cost difference. Enumerated the only six possible size splits matching 781 distinct credits after allowing nine free unknown-size successes. The first tie is 9257/1829. [Work outputs](source_work.txt) · [Per-size charge comparison](source_size_weights.txt)

~~~sh
python3 -B work.py
python3 -B size_weights.py
~~~

Sent quantitative findings to the original thread using the local controls dec30-raw.json and dec30-budget.json. The first dec30-raw transfer timed out in automatic review and the permitted retry succeeded. The original PC-1909 session independently replayed the four scripts and preserved a self-contained copy. A long Markdown write via the local tool had a JavaScript string syntax error before a file was created. Retried with a plain template and checked the generated replay command literally.

## 04:19–04:33 · Blind recalculation and replay

A separate GPT-6.1 Terra ultra checker, given only the protocol, raw summaries, paper text and problem description, rebuilt the curves, terminal transitions and baseline. A second frequency-table implementation cross-checked the work boundary. The [checker log](../li15_budget_independent/source_log.md) and [silica audit](../silica_audit/README_source.md) retain the independent commands. At 04:31 the four Python scripts were rerun by subprocess.check_output([sys.executable, '-B', script]) and compared to the respective text files byte for byte. The four stdout sizes were 1,366, 4,539, 3,414 and 1,972 bytes, all equal. The independent CSV column names and size-group labels differ. The direct join on stratum and cap verifies all 22,000 matched rows. [Comparison result](comparison.txt)

~~~sh
python3 -B compare.py
~~~
