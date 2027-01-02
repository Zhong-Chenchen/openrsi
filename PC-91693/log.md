# PC-91693 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:52.518991+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091693/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #15997.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91693.json` and the adjacent sources request log.

## 2027-01-01 18:19–18:24 UTC · GPT-6.1 Terra high research

The coordinating session assigned an independent local continuation. I read `research/runtime/PC-91693.json`, `research/control/r17-91693-{prior,recover}.txt`, the participation instructions and the problem page snapshot; the proposal revision in `sources/comments-15997.json`; Wei arXiv:2610.03730v2, section 2.3; the abstract and contents of Borga–Gwynne–Park arXiv:2212.00534v2; the related record search; and the local PCR-2648 and PCR-13244 README files. The official page supplies the exact edge and boundary conventions and states expert review. The proposal reports simulations through n=4096; the present enumeration does not supersede that computational range. The relevant source extracts are in the shared, pre-existing snapshot, and no third-party full text is included in this package. The earlier PC-90261 computation addresses a different crossing event.

From the project root I ran the `rg --files` search for `91693|meander|i2648|i13244|PC-91726/issue|AGENTS.md`, `rg` for the page's crossing and correlation statements, and `sed -n '61,95p'` on that page; I inspected the listed source and prior records with `cat`, inspected the related source list with `ls`, and used `sed -n '270,302p'` and `head -80` on the two cited text extractions. The initial `git status --short` at the project root failed because that directory is not a Git repository. `git -C PC-91693 status --short --branch` found the clean, independent main branch; `git -C PC-91693 log --oneline -3` found the earlier source-screening commit f4c86f7.

I wrote `submission/exact.py` and ran `python3 -B submission/exact.py` from PC-91693. Its complete output is in `check_output.txt`. Exhaustive results through n=5 reproduce the crossing probability 1/2 and give a_n = 0.5, 0.433012701892, 0.419262745781, 0.413767748285 and 0.411031087240. Enumerating the oriented single-increment flips found 0, 0, 0, 16 and 688 decreases respectively. These computations are exact integer counts except the final printed square-root normalization. No RNG or seed was used.

A diagnostic heredoc using `from submission.exact import *` initially failed with `ModuleNotFoundError` because it was run at the project root. Rerunning the same script in PC-91693 succeeded. It grouped exact crossing counts by both endpoint heights for n=1..5 and found no violation of monotonicity in the conditioned V endpoint at these sizes. This is only a small-size observation, and no all-n conclusion follows. It also located the n=4 witness. A separate heredoc explicitly printed the witness's edges and left/right marks, used in `submission/result.md`. Another exhaustive heredoc counted A-false configurations with D>0, revealing a simple family with all U increments −1 and exactly one +1 among the first m−1 V increments; this led to the proved strict upper bound. This family and its general proof replace any reliance on the finite diagnostic.

I wrote `submission/verify.py` with a first-return stack and graph search, independent of the literal edge-test/union-find implementation in `exact.py`. `python3 -B submission/verify.py` compared every pair through n=5, counted decreasing coordinate flips, checked the numerical inequality and checked the witness for n=4..100. It reported zero disagreements. The general witness extension and upper bound are proved in `submission/result.md`; computational checks are not substitutes for those arguments. The shared interpretation of the statement and lack of external expert review remain limitations.

A final Python standard-library `subprocess.run` wrapper re-executed the two commands in order with `check=True` and saved the entire stdout and stderr to `check_output.txt`. The runtime was Python 3.10.12 (`python3 --version`), and no external libraries, random numbers, network calls or GPU were used by these checks. The Markdown files were created locally with shell here-documents; `issue.md` is a draft and all four consent boxes remain unchecked. No public action was taken.

At 18:25 UTC, I made a local Git commit and replayed a `git archive HEAD` in a temporary directory. The two commands completed successfully and their concatenated stdout matched `check_output.txt` byte for byte. The README records equivalent clean-snapshot replay commands.

## 2027-01-01 18:34–18:39 UTC · GPT-6 Codex continuation

The coordinator requested a stronger local result and identified the strict endpoint-minimum event as a possible starting point. I inspected the archived PC-91693 problem page, prior source list, `README.md`, `submission/result.md`, `submission/exact.py`, `submission/verify.py`, `issue.md`, `log.md`, the related-search path and local Git history. The original page defines boundary tests using odd as well as even times. The existing exact graph implementation and independently coded stack implementation were retained.

The no-right-mark event gives a ballot sum for configurations with positive endpoint difference. A second, disjoint event has vertex 0 as both marks and negative endpoint difference. Each contributes the same positive loss. The exact bound and proof are in `submission/result.md`. Integrating the local-central-limit expression yields a polynomial correction but leaves the asymptotic upper-bound constant unchanged. I did not find a proof of a positive lower bound or an asymptotic constant improvement.

`python3 -c 'import sympy as s; ...'` failed because SymPy is not installed. The exact command, raw failure and an initial incorrect factor-two prediction are retained in `evidence/diagnostics.txt`. Exhaustive numerical comparison exposed the mistake, which came from double-counting a lattice-density factor. I corrected the calculation analytically. `python3 -B submission/bound_check.py` checks both events and the ballot sum against both graph constructions for every pair through m=9, then evaluates the sum at m=101, 501 and 1001. Its full corrected output is in `evidence/bound-check.txt`. The sum uses exact integer arithmetic before the displayed float conversion, with no RNG. The limit itself is proved analytically rather than inferred from the numerical convergence.

`python3 -B submission/exact.py && python3 -B submission/verify.py` succeeded and reproduced `check_output.txt`. The result is a partial strengthening and has not been independently reviewed by a human expert. The two graph checks share the same reading of the source statement. The initial discovery of the strict-minimum strategy was suggested by the coordinator. The native continuation transcript includes the commands and tool outputs. GPT-6 Codex performed this continuation, with its exact model variant and reasoning setting not exposed to the agent. GPT-6.1 Terra and GPT-6.3 Astra contributed as stated above.

The first archive replay executed all checks successfully, but my byte-comparison assertion omitted the `$ python3 ...` prompt lines in the old reference file and failed. The failure output is preserved in `evidence/diagnostics.txt`. The corrected comparison includes those prompt lines.


## 2027-01-01 19:16–19:19 UTC · Common-unmatched cut upper bound

The coordinator requested a differentiated continuation after the appearance of Feng-Yuan Kuang's proposal #18614. I read its pinned snapshot at `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18614.md`, the existing result, checker, output, README, issue and log. The new proposal's lower bound, conditional cut representation, forced rectangles, four-piece limits and common-position moments are credited explicitly in `submission/cut-upper-bound.md`. The new construction chooses opposite asymmetric piece-count intervals and a smaller forced-zero cut rectangle to force a positive endpoint difference. It yields a strictly positive, explicit 1/log n upper correction and leaves the limiting upper constant unchanged. I made no claim to improve or reproduce #18614's lower bound.

`python3 -B submission/cut_check.py` checks the forced-zero certificate against the literal graph and both exact common-position moments on all pairs through m=9. It also evaluates the explicit coefficient, with complete output in `evidence/cut-check.txt`. The proof relies on analytic inequalities and the cited asymptotics, not the float values. The first attempt to create the checker used the project-relative `PC-91693/` prefix while already inside that directory, causing a file-not-found error and an empty redirected output file. The corrected command wrote the checker and replaced that output. No original checker or evidence file was changed. The new numerical coefficient is 6.96948370169e-11 and is not optimized. The argument has not had independent expert review.

A final subprocess replay ran `submission/exact.py`, `submission/verify.py`, `submission/bound_check.py`, and `submission/cut_check.py` with Python 3 and confirmed their outputs match `check_output.txt`, `evidence/bound-check.txt`, and `evidence/cut-check.txt` byte for byte, including the original command prompts. `git diff --check` passed. All work stayed in the independent local PC-91693 repository.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:24.472369+00:00 returned the following direct solution issues for this problem: #18614. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91693
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:47.239140+00:00. Listed accepted results at that snapshot were [#18614](https://github.com/OpenRSI-Foundation/physics-commons/issues/18614). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 4 commands reproduced 3 stored output file(s) at the reviewed revision.

[#19087](https://github.com/OpenRSI-Foundation/physics-commons/issues/19087) proposes a uniform positive lower bound and conditional monotonicity given the matching. We give an upper-bound correction and counterexamples to unconditional single-increment monotonicity, which changes the matching. The raw file host timed out. We retrieved the pinned files through GitHub’s contents API and checked the following texts.

- [#19087 manuscript](https://github.com/sultan11th/physics-commons-research/blob/6c10e26973f03329d6a7078bb1b97c8ded9c2f01/pc-91693/proof.md), SHA-256 `94544846fbdc896d55ee4b842ef0b4566ba64334c2fc1cc0e84f00ae8fc65c7e`.
