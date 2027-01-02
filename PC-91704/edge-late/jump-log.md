# Ordered timeline finite check

## 2027-01-01 UTC

At 20:16–20:18, inspected `edge-late/exclusion.md`, `edge-late/balance.md`, the local copy of Basdevant–Schapira–Singh §3.3 and the pinned #18689 proof §§4–5. The source uses clocks that pause away from their source, and its Lemma 3.2 orders the directional counts at equal local visit indices. The comparison here uses the smaller first right clock at 0 for Y and the larger for X.

Commands used from the repository root included

```sh
cat PC-91704/edge-late/exclusion.md PC-91704/edge-late/balance.md
rg -n '3\.3|Lemma 3.2' research/submission-refresh/round17/sources/1201.0658.txt
sed -n '406,500p' research/submission-refresh/round17/sources/1201.0658.txt
rg -n '^## 5|^# 5|jump|timeline|clock' research/submission-refresh/round1703/refresh-20270101T195905Z/pinned/18689-proof.md
sed -n '104,145p' research/submission-refresh/round1703/refresh-20270101T195905Z/pinned/18689-proof.md
cat research/submission-refresh/round1703/refresh-20270101T195905Z/join.txt
python3 PC-91704/edge-late/jump_check.py > PC-91704/edge-late/jump_check_output.txt
```

The first execution stopped because I had asserted that *every* finite case must have completed the modified 0-to-1 clock in both paths. Start -2, seed 2 does not reach that condition in the finite run. This is a coverage assumption, not an identity failure. I removed the per-case assertion, retained and counted such cases, and required a positive number of cases to exhibit the modified-clock term. I then added a local-prefix monotonicity check for D at each central site and reran the command above successfully. No other failed runs occurred.

The test uses 2,400 steps per path, seeds 1–6, starts -2, 0, 1, and 3. Each unmodified list entry is a deterministic positive rational derived from SHA-256 of its seed, source, direction, and index. The first 0-to-1 entries are 15/7 in X and 1/7 in Y. The inverse weight is `b(k) = 2**(-min((k-1)//12, 6))`, with exact rational arithmetic throughout. It has long plateaux and six positive jumps, and is chosen for finite bookkeeping coverage.

For each comparable local prefix at sites -3 through 4, the program checks the right-count order. For central sites it checks nonnegativity of each directional D summand and monotonicity along every available base local prefix whose indices both lists have completed. On each central edge in each direction it checks the exact decomposition into the direct modified-clock term and all level-indexed jumps, including the smaller exponential in the modified rightward list. It checks arrival counts through the s-th visit against the actual destination counts, the start-position indicators, and the intervening consecutive segments, restricted to indices present in both finite clock lists. Every credited pair `(directed index, level)` is checked against its exact jump factor. The program separately counts distinct positive levels using the same directed index.

The completed run reports 17,812 ordered local prefixes, 7,726 with positive displacement, 2,895 checked D prefixes, 2,458 and 83,575 jump credits in the directions 1-to-0 and 0-to-1, 62 and 33 positive-jump credits respectively, 85,938 plateau credits, 10 directed indices reused at distinct positive levels, and 22 cases with a positive direct contribution. Seed 3 has positive-jump credits in both directions for each starting point. Full per-case data are in `jump_check_output.txt`.

These are finite deterministic examples. They do not establish Tarrès' monotonicity lemma, almost-sure recurrence, the existence or selection of recurrent pairs, the exponential segment bounds, the balance estimates, asymptotic weights, or the amplification and contradiction in exclusion.md. They check completed clock indices only. In particular, the finite check does not prove that the base prefix contains all indices needed in equation (7). No contradiction to the ordered jump identity was found.
