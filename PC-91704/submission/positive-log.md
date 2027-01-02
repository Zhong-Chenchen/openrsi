# PC-91704 two-sided barriers: research log

All times UTC on 2027-01-01. Work at the coordinator's request, limited to `submission/positive.md` and this log.

- 20:11–20:12. Read the pinned #18689 manuscript `../research/submission-refresh/round1703/refresh-20270101T195905Z/pinned/18689-proof.md`, especially §§1–2, and searched it and `../research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18611.md` for positive-probability claims. #18689 proves a positive chance of a one-sided barrier and claims a two-profile classification but does not state positive probability for the balanced profile. #18611 explicitly does not claim positive probability for its five-site hypothesis. The local result `submission/proof.md` proves the balanced profile under outside count o(n/loglog n).
- The two-sided trial starts with a prescribed finite sequence of K excursions on each central edge, all immediate returns. Hold both central crossing counts within factor two. On either wing the inward clock at ±1 is bounded by (2/3+o(1))W(E_0), while the first outward-bound violation forces at least (1-1/T_2)e^-1/10 W(E_0). This strict margin and the common center clock rule out boundary failures after choosing T, then D, then K. Deep failures use the same stopped edge-clock estimate as #18689 §2 twice and a union bound, not independence. The original one-sided proof is credited explicitly. The exterior count is O(n/(log n)^1/10) even during an unfinished excursion, because opposite traversals of every edge differ by at most one.
- The record-time amplification applies the original one-sided construction at each fresh positive record, with a uniform probability p>0 independent of the past. Recurrence makes each record finite and the record times tend to infinity. Conditional martingale convergence yields probability one of at least one successful record. Its right half-line was fresh, so the inequalities for the post-record counts hold for full-history edge counts at every time, including before the record. Reflection gives the left conclusion. The geometric ratio 1/2 is weaker than the T_i bounds and is independent of a claimed global classification.
- Finite diagnostic, standard Python 3 with no external data. Enumerate every continuation of length 0 through 10 after the prefix 0,1,0,-1,0. At each qualified return from a leaf for which the other central edge count is at least half its own count, check that the pre-arrival central local time is at least own+floor(own/2):

```python
from itertools import product
prefix = [0, 1, 0, -1, 0]
paths = checks = 0
for m in range(11):
    for ds in product((-1, 1), repeat=m):
        path = prefix[:]
        for d in ds:
            path.append(path[-1] + d)
        plus = minus = 0
        center = 2
        for x, y in zip(path, path[1:]):
            if x == 0 and y == 1:
                plus += 1
            if x == 0 and y == -1:
                minus += 1
            if x in (1, -1) and y == 0:
                own = plus if x == 1 else minus
                other = minus if x == 1 else plus
                if other * 2 >= own:
                    assert center >= own + own // 2
                    checks += 1
                center += 1
        paths += 1
print('finite central return lower bound: PASS')
print('paths', paths, 'qualified returns', checks)
```

Output:

```text
finite central return lower bound: PASS
paths 2047 qualified returns 4563
```

The diagnostic checks only a finite counting inequality. It does not establish the probability bounds, summations, recurrence, or the asymptotic theorem. The proposed proof requires expert review. No files outside the two requested additions were edited in this continuation, and no publication or commit was made.
