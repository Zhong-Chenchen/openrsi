# PC-6869 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:18:54.253749+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-006869/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. 

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round1701`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round1701/refresh-20270101T171842Z`, `research/submission-refresh/round17/related/PC-6869.json` and the adjacent sources request log.

## 2027-01-01T18:12–18:17Z · Terra research and separate code-path audit

GPT-6.1 Terra high read `join.txt`, the saved PC-6869 page, `research/control/r17-6869-inputs.txt`, `research/submission-refresh/round17/related/PC-6869.json`, the local `2607.11406.txt`, the record 5025 metadata and deposited figure tables, and `PC-6299/quantum/manifest.json`. The originally selected target is an expert-reviewed construction problem, requiring S, static response, full F and unnormalized roton minima; Figure 16 reports normalized decay instead. See `submission/analysis.md` for the resulting empirical comparison, exact derivative identity and its conditional quantitative extension. This is a partial audit, not a closure or solution.

- Attempted system `python` plus BeautifulSoup on the saved page; failed because bs4 was unavailable. Read the relevant page text with `rg` instead.
- Initially used brace expansion under `sh` with `rg`; failed due to shell behavior. Repeated with explicit bash and read captions from the article.
- Copied 11 opened figure tables into `submission/data`, alongside the preexisting 38-entry manifest. Each included input is verified against size and SHA-256 during `check.py`.
- First `coverage.py` run failed with `KeyError: P=1000` because its source title contains a leading space. Matched that title exactly, then reran all checks.
- Commands run from this directory, with NumPy/SciPy in the requested scientific environment:

```sh
python3 -B submission/check.py > check_output.txt
python3 -B submission/independent.py >> check_output.txt
python3 -B submission/coverage.py >> check_output.txt
```

All three completed with status 0. `independent.py` separately parses and uses Decimal, checks baseline RMSEs and conservative three-shell endpoint arithmetic. `coverage.py` tests the other available paired states, time discretizations, N and interpolation sensitivity. The data do not allow claims of a complete dynamic closure, calibrated joint confidence intervals or an excluded continuous region without additional regularity bounds.

- First archive-replay wrapper used system `python` and failed with a syntax error because that interpreter did not accept an f-string. The final replay uses the scientific Python interpreter explicitly.
- Clean-archive replay completed successfully under the specified scientific Python. All three independent runs passed and their concatenated 8,749 output bytes matched the tracked `check_output.txt` exactly. The reproducible wrapper is `python -B replay.py` from the repository root.

## 2027-01-01 UTC · Coordinator review

The two procedures retain different extrema for the normalized and unnormalized observables. The issue checker field now uses the official wording. Exact output from the independent code paths is retained in check_output.txt. The coordinator inspected the session model metadata and the study materials. Clean snapshot command from the parent directory: `python3 -B research/submission-refresh/replay17.py 6869`. Each execution saves its revision, commands, statuses, stdout, stderr and byte comparison in the timestamped round17 replay directory.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:31.366515+00:00 returned the following direct solution issues for this problem: none. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 6869
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:54.108515+00:00. Listed accepted results at that snapshot were none. See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 3 commands reproduced 1 stored output file(s) at the reviewed revision.
