# PC-4657 documentation and harness audit

Reviewed 2027-01-01 after the e2fd880 export request.

- The original check harness hard-coded a user-local Swift Python path and hashed issue.md. It was changed to choose PYTHON, then PYTHON3, then python3/python from PATH; it now reports only the interpreter basename and does not require issue.md or an absolute path.
- README.md and submission/solution.md now use PYTHON=python3 and relative PC-4657 paths. The harness writes only the declared check_output.txt, data/check_* and results/check_* artifacts inside the package; no /tmp path is required.
- Historical machine-path strings were removed from README, solution, log, trace and literature-audit command excerpts. The source-audit note now says project workspace. The old Swift environment remains described only as a reproducibility environment fact when needed, without a local path.
- issue.md retains the exact 18 official headings, Chen Zhong | Wuhan University | | | solver, and the model names Codex main session 6.3-astra and research sub-session 6.1-terra ultra. The local Materials placeholder remains intentional because the parent session handles final public links.
- Manifest and check_output must be regenerated after any documentation or harness edit. No public posting or network write was performed.
- The final audit adds exact lune and annulus assertions, verifies the official
  18 fields and leaves the four confirmation boxes unchecked for the parent
  session. A clean export without issue.md is checked separately.

