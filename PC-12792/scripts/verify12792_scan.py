"""Calibrate a product-of-tail scan for two independent late background processes.

Times are local to each detector. Event table and low-energy rates from
Fiorillo et al., arXiv:2308.01403, Tables III-IV and Appendix A. This only
tests the stated background model, conditional on the window family.
"""
import argparse
from decimal import Decimal as D, localcontext
import json
from pathlib import Path

K_TIMES = tuple(map(D, ["9.219", "10.433", "12.439"]))
B_TIMES = tuple(map(D, ["7.687", "9.099"]))
END = D(13)
RATES = (D(".187"), D(".0345"))
GRID = tuple(map(D, [4, 5, 6, 7]))


def masses(mu, n):
    p = [(-mu).exp()]
    for k in range(1, n):
        p.append(p[-1] * mu / k)
    return p


def upper(rate, width, count):
    if count == 0:
        return D(1)
    return D(1) - sum(masses(rate * width, count))


def score(width, state):
    k, b = state
    return upper(RATES[0], width, k) * upper(RATES[1], width, b)


def observed(width):
    counts = tuple(sum(t >= END - width for t in times) for times in (K_TIMES, B_TIMES))
    return score(width, counts), counts


def safe_states(width, cutoff):
    # Outside this finite rectangle a single marginal tail suffices to reject.
    bounds = []
    for rate in RATES:
        n = 0
        while upper(rate, width, n) > cutoff:
            n += 1
        bounds.append(n)
    return {(k, b) for k in range(bounds[0]) for b in range(bounds[1])
            if score(width, (k, b)) > cutoff}


def propagate(start, duration, keep):
    # No truncation. Counts can only increase, and the desired endpoints are finite.
    pk, pb = [masses(rate * duration, 1 + max(s[i] for s in keep))
              for i, rate in enumerate(RATES)]
    return {(k, b): sum(w * pk[k-u] * pb[b-v] for (u, v), w in start.items()
                         if k >= u and b >= v) for k, b in sorted(keep)}


def rejected(schedule):
    alive = {(0, 0): D(1)}
    prev = D(0)
    for width, safe in schedule:
        assert width >= prev
        alive = propagate(alive, width - prev, safe)
        prev = width
    return D(1) - sum(alive.values())


def continuous(cutoff):
    # For each fixed count pair the score increases with exposure duration.
    # The safe set grows only at the crossings below. With no change of set,
    # an unsafe count is absorbing until the next crossing. Test just before it.
    lo, hi = GRID[0], GRID[-1]
    initial, final = safe_states(lo, cutoff), safe_states(hi, cutoff)
    changes = []
    for state in sorted(final - initial):
        a, b = lo, hi
        for _ in range(128):
            mid = (a + b) / 2
            if score(mid, state) > cutoff:
                b = mid
            else:
                a = mid
        changes.append((a, b, state))
    changes.sort()
    bounds = []
    for endpoint in (0, 1):
        safe = initial.copy()
        schedule = [(lo, safe.copy())]
        for change in changes:
            schedule.append((change[endpoint], safe.copy()))
            safe.add(change[2])
        assert safe == final
        schedule.append((hi, final))
        bounds.append(rejected(schedule))
    assert bounds[0] <= bounds[1] and bounds[1] - bounds[0] < D("1e-32")
    return dict(probability=float(bounds[0]), crossings=len(changes),
                crossing_bracket_difference=str(bounds[1] - bounds[0]),
                critical_widths=[dict(width=float(a), state=st) for a, _, st in changes])


def compute():
    grid = []
    for width in GRID:
        value, counts = observed(width)
        p = rejected([(width, safe_states(width, value))])
        grid.append(dict(start=float(END - width), counts=counts, score=float(value), p=float(p)))
    raw, best = min((observed(u)[0], u) for u in GRID)
    joint = rejected([(u, safe_states(u, raw)) for u in GRID])
    candidates = set(GRID) | {END-t for t in K_TIMES + B_TIMES if GRID[0] <= END-t <= GRID[-1]}
    best_score, where = min((observed(u)[0], u) for u in candidates)
    result = continuous(best_score)
    result.update(score=float(best_score), start=float(END-where), counts=observed(where)[1])
    assert joint >= D(str(min(row["p"] for row in grid))) - D("1e-15")
    return dict(rates_Hz=[float(x) for x in RATES], end_s=13, windows=grid,
                discrete_min_product=dict(start=float(END-best), score=float(raw),
                                          probability=float(joint)),
                continuous_min_product=result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    with localcontext() as ctx:
        ctx.prec = 60
        report = compute()
    with localcontext() as ctx:
        ctx.prec = 78
        audit = compute()
    assert report["windows"] == audit["windows"]
    for key in ("discrete_min_product", "continuous_min_product"):
        assert report[key]["probability"] == audit[key]["probability"]
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
