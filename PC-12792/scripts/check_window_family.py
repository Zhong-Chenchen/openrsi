"""Independent replay checks for window_family.json."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fallback as fb
import maximum_mark as mm


def pmax(start, scale=1.0):
    case = fb.analyze(fb.models(), "envelope", start=start, energy_scale=scale)
    lower = mm.projected_minima()
    names = list(lower)
    env = [mm.envelope(case, lower, names, d) for d in range(2)]
    return mm.joint(env, mm.PARTS)["0.0"]["upper"]


def main(path):
    data = json.loads(Path(path).read_text())
    rows = data["grid"]
    assert len(rows) == 212
    assert rows[0]["start_s"] == 7.0 and rows[-1]["start_s"] == 9.099
    assert all(r["n_kam"] == 3 for r in rows)
    assert all(r["n_bak"] in (1, 2) for r in rows)
    for key in ("maximum_mark", "all_rank_scan"):
        for a, b in zip(rows, rows[1:]):
            if a["n_bak"] == b["n_bak"]:
                assert a[key] + 2e-12 >= b[key]
    strata = data["strata"]
    assert len(strata) == 2
    assert abs(sum(s["minimum_maximum_mark"] for s in strata)
               - data["descriptive_stratum_sum_maximum_mark"]) < 1e-14
    assert abs(sum(s["minimum_all_rank_scan"] for s in strata)
               - data["descriptive_stratum_sum_all_rank"]) < 1e-14
    assert data["specified_start_grid_s"] == [7.0, 7.5, 8.0, 8.5, 9.0]
    fixed = [r for r in rows if r["start_s"] in data["specified_start_grid_s"]]
    assert [r["start_s"] for r in fixed] == data["specified_start_grid_s"]
    maxima, ranks = [], []
    for row in fixed:
        start = row["start_s"]
        maxima.append(pmax(start))
        case = fb.analyze(fb.models(), "envelope", start=start)
        ranks.append(case["groups"]["any"]["joint"]["all_ranks"])
        assert abs(row["maximum_mark"] - maxima[-1]) < 1e-12
        assert abs(row["all_rank_scan"] - ranks[-1]) < 1e-12
    assert abs(data["specified_grid_bonferroni_maximum_mark"] - 5*min(maxima)) < 1e-12
    assert abs(data["specified_grid_bonferroni_all_rank"] - 5*min(ranks)) < 1e-12
    assert abs(data["specified_grid_bonferroni_both_statistics"] - 10*min(maxima + ranks)) < 1e-12
    print("five starts", list(zip(data["specified_start_grid_s"], maxima, ranks)))
    for scale, expected in ((1.0, 0.08100582422554578),
                            (1.05, 0.08693059591914344),
                            (1.10, 0.09326751116353328)):
        got = data["threshold_scale_sensitivity"][str(scale)]["descriptive_sum"]
        assert abs(got - expected) < 1e-12
        direct = pmax(7.687, scale) + pmax(9.099, scale)
        assert abs(got - direct) < 1e-12
    print("rows", len(rows), "strata", len(strata))
    print("endpoint replay", pmax(7.687), pmax(9.099))
    print("descriptive stratum sum", data["descriptive_stratum_sum_maximum_mark"])
    print("specified-grid maximum-mark", data["specified_grid_bonferroni_maximum_mark"])
    print("specified-grid all-rank", data["specified_grid_bonferroni_all_rank"])
    print("PASS independent endpoint, monotonic-grid and Bonferroni checks")


if __name__ == "__main__":
    main(sys.argv[1])
