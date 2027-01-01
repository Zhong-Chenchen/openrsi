"""Independent certificate audit for same-formula large-gap hits."""

from contrasts import bins, by_formula
from score import checked_panel


def audit(task, tau):
    p = checked_panel(task)
    y = p.labels()
    groups = by_formula(p.formulas)
    supports = {(t, s): pair for t, s, pair in bins(groups, p.poor, p.sites)}
    pair = supports[0, "fixed"]
    assert pair.names == supports[1, "fixed"].names
    print(
        task,
        "fixed formulas",
        len(pair),
        "low rows",
        sum(map(len, pair.low)),
        "high rows",
        sum(map(len, pair.high)),
        "ordered pairs",
        sum(len(low_row) * len(high_row) for low_row, high_row in zip(pair.low, pair.high)),
    )
    target_eligible = []
    cert = {m: [] for m in ("graph", "composition", "frozen")}
    for f, low, high in zip(pair.names, pair.low, pair.high):
        for low_row in low:
            for high_row in high:
                gap = abs(float(y[high_row] - y[low_row]))
                if gap + 1e-15 < 2 * tau:
                    continue
                target_eligible.append((f, int(low_row), int(high_row), gap))
                for m in cert:
                    j = p.models.index(m)
                    hit = []
                    for t in range(2):
                        hit.append(
                            bool(
                                abs(p.pred[t, low_row, j] - y[low_row]) < tau
                                and abs(p.pred[t, high_row, j] - y[high_row]) < tau
                            )
                        )
                    if all(hit):
                        cert[m].append(
                            (
                                f,
                                int(low_row),
                                int(high_row),
                                gap,
                                hit,
                                [float(abs(p.pred[t, low_row, j] - y[low_row])) for t in range(2)],
                                [
                                    float(abs(p.pred[t, high_row, j] - y[high_row]))
                                    for t in range(2)
                                ],
                                [
                                    float(p.pred[t, high_row, j] - p.pred[t, low_row, j])
                                    for t in range(2)
                                ],
                            )
                        )
    print(
        "eligible target pairs",
        len(target_eligible),
        "eligible formulas",
        len({x[0] for x in target_eligible}),
        "eligible high rows",
        len({x[2] for x in target_eligible}),
    )
    for m, vals in cert.items():
        print(
            m,
            "certified pairs",
            len(vals),
            "formulas",
            len({x[0] for x in vals}),
            "high rows",
            len({x[2] for x in vals}),
        )
        for x in vals:
            print(
                " CERT",
                x[0],
                p.ids[x[1]],
                p.ids[x[2]],
                "gap",
                repr(x[3]),
                "lowerr",
                x[5],
                "higherr",
                x[6],
                "predgaps",
                x[7],
            )
    return len(target_eligible), cert


if __name__ == "__main__":
    for task in ("U4", "M4", "U5", "M5"):
        audit(task, 0.05)
        audit(task, 0.10)
