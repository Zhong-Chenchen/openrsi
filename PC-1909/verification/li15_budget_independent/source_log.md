# PC-1909 independent audit log

Working directory: the project directory. UTC timestamps below were obtained from date -u. Reads were restricted to the task, cached instructions, the paper text, the five Li15Si4 summaries, the supplied protocol, and this audit's own files. No network or public submission was used. Python 3.10.12 used the standard library and one process.

## Chronology and commands

- 2026-12-30T04:07:01Z, timestamp captured in the same batch as the initial reads. The raw-summary cat was long and its tool display was truncated. The complete computed classifications and all output from the final audit are retained in output.txt and budget_curves.csv.

        cat research/verification/PC-1909/protocol.md
        cat datasets/physics-commons-git/tasks/PC-001909/environment/task/task.md
        cat research/cache/join-night.txt
        cat PC-1909/sources/raw/Li15Si4*summary.txt
        rg -n -i -C 5 'table 1|Li15Si4|Li15Si|Li₁₅Si₄|independent|population|generation|population size' PC-1909/sources/text/2012.02920.txt
        date -u +%Y-%m-%dT%H:%M:%SZ

- 2026-12-30T04:08:02Z, timestamp captured in the same batch as header, line-count, source-setting, and Table 1 inspection.

        for audit_file in PC-1909/sources/raw/Li15Si4*summary.txt; do printf '%s\n' "$audit_file"; wc -l "$audit_file"; head -n 4 "$audit_file"; done
        sed -n '75,180p;564,619p' PC-1909/sources/text/2012.02920.txt
        date -u +%Y-%m-%dT%H:%M:%SZ

- 2026-12-30T04:08:51Z, timestamp captured alongside a Python standard-library CSV inspection of field counts, duplicate IDs, normalized statuses and example steps. Each record had nine fields, there were no duplicate IDs within an arm, and all explicitly electronically converged but ionically unconverged records had 2000 steps. The final script repeats these checks on all records.

- 2026-12-30T04:09:23Z, timestamp captured alongside a Python standard-library check of the clean-only, all parsed, and clean-plus-ionic step means, formula-unit counts and ID block counts. The clean-only means reproduce Table 1.

- The audit directory was created with mkdir -p research/verification/PC-1909-independent. The exact creation time was not separately recorded. Two attempts to construct a patch failed in the tool before creating a file. A subsequent patch created audit.py, then a second patch added the budget calculations.

- 2026-12-30T04:18:50Z, timestamp immediately before the primary audit invocation. Exit status 0. The complete stdout and stderr are in output.txt. budget_curves.csv contains the 2,000 caps for each of 11 groups, including every observed count, comparator upper bound, margin, and the four-arm strict comparison.

        python3 -I research/verification/PC-1909-independent/audit.py > research/verification/PC-1909-independent/output.txt 2>&1

- 2026-12-30T04:20:57Z, timestamp immediately before the reproducibility replay. Exit status 0, with no output from cmp. The audit regenerated budget_curves.csv, which retained the same SHA-256 listed below. The main audit also checked every all-ID budget and arm with a separate direct per-ID enumeration in addition to its sorted-count calculation.

        python3 -I research/verification/PC-1909-independent/audit.py | cmp - research/verification/PC-1909-independent/output.txt

- A separate patch created check_total_histogram.py. It reads only the five summaries and computes the total-budget result with a cost-frequency table. This is a separate implementation from the main script's sorted individual costs.

- 2026-12-30T04:24:46Z, timestamp immediately before the independent histogram invocation. Exit status 0. Its complete stdout and stderr are in total_histogram.txt, including all nonzero cost frequencies and cumulative counts and costs.

        python3 -I research/verification/PC-1909-independent/check_total_histogram.py > research/verification/PC-1909-independent/total_histogram.txt 2>&1

- 2026-12-30T04:25:27Z, timestamp captured in the same batch as artifact hashing and histogram spot checks.

        sha256sum research/verification/PC-1909-independent/audit.py research/verification/PC-1909-independent/output.txt research/verification/PC-1909-independent/budget_curves.csv research/verification/PC-1909-independent/check_total_histogram.py research/verification/PC-1909-independent/total_histogram.txt

## Artifact SHA-256 values

    37454fe23cc166b9fa0a73c243ab5767e71087acbbf564816d966ec90fa4779c  audit.py
    adff9bf675bbac716c6ccd98166886a97e8f7c68b57d85efbe35c356988565b4  output.txt
    bbd6de6c89415e5524802d5bcd88932867ae539f6297156dc6c80697209c0d18  budget_curves.csv
    7220cc58742d73f2b8d3eb486e57081048f1d376b1d7f7c30c99573eea197024  check_total_histogram.py
    af1fd548e7d7c208b048e5363ff8165cf4ee169d2a0eb5d68a707caadb047721  total_histogram.txt

The hashes of every permitted input are printed at the beginning of output.txt. The clean status is an empty status field. The ionic status requires explicit electronic true and ionic false. Generic errors, malformed XML, missing records, and electronic failure are otherwise treated as unknown. The analysis uses the 800 POTIM IDs, which are identical to the k=1.0 ID set. One and two formula units contain 19 and 38 atoms, respectively.

## Interpretation and assumptions

- The source paper describes the 800 inputs as randomly sampled. This audit is post hoc, and the budget sweep and subgroup checks use already-known outcomes. It supplies no independent hold-out or causal estimate.
- Shared IDs and exact equality of the available initial space group, volume, and formula-unit text support pairing but the summaries do not contain full initial coordinates. Nine IDs have all three fields unavailable in every arm. The full output records all missing IDs and per-pair availability.
- A short-budget interpretation assumes that reruns share the same trajectory prefix and stop at their first clean convergence. The summaries report terminal status and step count, rather than all intermediate convergence flags. An explicit electronic-true, ionic-false record reaching a cap is counted as a known miss by that cap under this assumption. The result is conditional on the recorded statuses and timings.
- Missing and other comparator records receive an optimistic success at step one in the per-cap upper bounds. POTIM gets only its recorded clean successes. All comparisons use the same cap within each arm. Group results are descriptive, and nine unknown-size IDs are absent from the two formula-unit subsets.
- In the total-step analysis, POTIM clean runs are charged the recorded ionic steps and each of its 19 other records is charged 2,000. This is an upper bound conditional on each job's 2,000-step limit. For each ID, the comparator can choose in hindsight its cheapest candidate from the four arms or skip the ID. Every missing, partial, generic, or electronically failed comparator outcome is assumed to be a zero-step success. An explicit electronic-true, ionic-false run at step 2,000 supplies no success candidate. Choosing the cheapest candidate per ID and then the smallest costs gives the maximum number of unit-valued successes under this optimistic model.
- The total-budget comparator does not charge for discovering the best candidate or for failed attempts. A success count can include the 32 hypothetical zero-cost unknowns, so it is an upper bound under the stated assumptions, not an operational procedure.
- Ionic steps do not measure equal SCF work or core-hours. Table 1 gives eight cores for default and 96 for each variant. Clean final terminations do not establish the same local minimum. Energy and step differences are conditioned on success in both arms. This Li15Si4 sample alone does not diagnose the undisclosed GNoME failure set.
