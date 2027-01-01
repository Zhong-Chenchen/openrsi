"""Independent reconstruction from the original coverage, label and forecast CSVs."""

import csv
import json
import re
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "evidence"
SIZES = (20000, 55000)
SEEDS = ("seed1910", "seed1911", "seed1912")
TAU = Decimal("0.10")


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def index_by_row(path):
    data = read_rows(path)
    result = {item["row"]: item for item in data}
    assert len(result) == len(data)
    return result


def load_panel(task):
    # U5 and J5 have the same geometry and different references and fits.
    key = "J5" if task == "U5" else task
    label_file = f"labels-{key}.csv"
    hashes = json.loads((DATA / "pairwise/label-hashes.json").read_text())
    expected = json.loads((DATA / f"estimates/{task}-lock.json").read_text())
    expected[f"evidence/pairwise/{label_file}"] = hashes[label_file]
    for name, digest in expected.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest

    coverage = index_by_row(DATA / f"coverage/{key}.csv")
    labels = index_by_row(DATA / "pairwise" / label_file)
    forecasts = {
        (size, model): index_by_row(DATA / f"estimates/{task}-{size}-{model}.csv")
        for size in SIZES
        for model in ("graph", "frozen")
    }
    assert coverage.keys() == labels.keys()
    assert all(table.keys() == coverage.keys() for table in forecasts.values())
    groups = defaultdict(list)
    for row, record in coverage.items():
        assert 0 <= int(record["poor55000"]) <= int(record["poor20000"]) <= int(record["sites"])
        label = labels[row]["uniform" if task == "U5" else "native"]
        target = Decimal(label)
        record["target"] = target
        for size in SIZES:
            graph = forecasts[size, "graph"][row]
            record[size] = {
                "ensemble": abs(Decimal(graph["ensemble"]) - target),
                "allseed": max(abs(Decimal(graph[seed]) - target) for seed in SEEDS),
                "frozen": abs(Decimal(forecasts[size, "frozen"][row]["frozen"]) - target),
            }
        groups[record["formula"]].append(record)
    return groups


def cross_pairs(groups, cut, sizes):
    """Separate at cut/4 in every requested size, before using any errors."""
    for records in groups.values():
        low = [r for r in records if 4 * int(r[f"poor{min(sizes)}"]) < cut * int(r["sites"])]
        high = [r for r in records if 4 * int(r[f"poor{max(sizes)}"]) >= cut * int(r["sites"])]
        yield from product(low, high)


def errors(pair, sizes):
    return {
        model: max(record[size][model] for record in pair for size in sizes)
        for model in ("ensemble", "allseed", "frozen")
    }


def half_gap(pair):
    return abs(pair[0]["target"] - pair[1]["target"]) / 2


def verify_frontier(panels):
    # The original compact labels have 17 significant digits. The frontier
    # exporter printed the shortest representation of the same binary64.
    # Compare numerical endpoints and separately require every decision to match.
    frontier = read_rows(DATA / "audit/large-gap-frontier.csv")
    lookup = {(r["task"], r["low_id"], r["high_id"]): r for r in frontier}
    assert len(lookup) == len(frontier) == 204
    maxima = defaultdict(list)
    for task, groups in panels.items():
        for pair in cross_pairs(groups, 2, SIZES):
            low, high = pair
            saved = lookup.pop((task, low["id"], high["id"]))
            assert saved["formula"] == low["formula"] == high["formula"]
            assert int(saved["elements"]) == len(re.findall("[A-Z]", low["formula"])) >= 5
            overlap = task == "M5" and low["formula"] in panels["J5"]
            assert saved["jarvis_overlap"] == str(overlap)
            for side, record in zip(("low", "high"), pair):
                for size in SIZES:
                    fraction = Decimal(record[f"poor{size}"]) / int(record["sites"])
                    assert saved[f"{side}_p{size // 1000}"] == f"{fraction:.12g}"
            upper = half_gap(pair)
            values = {"df_gap": 2 * upper, "constant_minimax": upper}
            for model, cost in errors(pair, SIZES).items():
                prefix = "frozen" if model == "frozen" else "graph_" + model
                values.update(
                    {prefix + "_maxerr": cost, prefix + "_lower": cost, prefix + "_upper": upper}
                )
                assert saved[model + "_nonempty"] == str(cost < upper)
                if cost < upper:
                    maxima[task, model].append((cost, upper))
            assert max(abs(Decimal(saved[k]) - v) for k, v in values.items()) < Decimal("1e-14")
    assert not lookup
    for task in panels:
        print(
            task,
            "fixed half split, nonempty intervals (ensemble, all seeds, frozen)",
            *(len(maxima[task, model]) for model in ("ensemble", "allseed", "frozen")),
        )
    witnesses = maxima["M5", "allseed"]
    assert len(witnesses) == 2
    lower = max(e for e, _ in witnesses)
    upper = min(u for _, u in witnesses)
    print("All 204 frontier rows agree. Common all-seed interval open/closed", lower, upper)
    print("Supremal common label perturbation for a nonempty interval", (upper - lower) / 2)


def describe(task, groups, cut, sizes, tau):
    pairs = list(cross_pairs(groups, cut, sizes))
    eligible = [pair for pair in pairs if half_gap(pair) >= tau]
    certified = {model: [] for model in ("ensemble", "allseed", "frozen")}
    for pair in eligible:
        for model, value in errors(pair, sizes).items():
            if value < tau:
                certified[model].append(pair)
    scope = "both" if len(sizes) == 2 else str(sizes[0])
    print(
        task,
        f"{cut}/4",
        scope,
        tau,
        "formulas",
        len({a["formula"] for a, b in pairs}),
        "pairs",
        len(pairs),
        "eligible",
        len(eligible),
        "ensemble",
        len(certified["ensemble"]),
        "allseed",
        len(certified["allseed"]),
        "frozen",
        len(certified["frozen"]),
    )
    if tau == TAU:
        for size in sizes:
            for side, label in enumerate(("low", "high")):
                distinct = {p[side]["id"]: p[side][size]["ensemble"] for p in pairs}
                if distinct:
                    mean = sum(distinct.values()) / len(distinct)
                    print(
                        " ",
                        size,
                        label,
                        "unique crystals",
                        len(distinct),
                        "MAE",
                        f"{mean:.8f}",
                        "hits",
                        sum(e < tau for e in distinct.values()),
                    )
    for pair in eligible:
        scores = errors(pair, sizes)
        if min(scores.values()) < tau:
            a, b = pair
            print(
                " ",
                a["formula"],
                a["id"],
                b["id"],
                "poor counts (20k,55k,N)",
                *(f"{r['poor20000']},{r['poor55000']},{r['sites']}" for r in pair),
                "minimax",
                half_gap(pair),
                "worst errors",
                *scores.values(),
            )
    return certified


def main():
    panels = {task: load_panel(task) for task in ("J5", "U5", "M5")}
    verify_frontier(panels)
    print("Strict tolerances. Listed hit errors are ensemble, all seeds and frozen.")
    for task, groups in panels.items():
        for cut in (1, 2, 3):
            for sizes in ((20000,), (55000,), SIZES):
                for tau in (TAU, Decimal("0.05")):
                    hits = describe(task, groups, cut, sizes, tau)
                    if task == "M5" and cut == 3 and sizes == SIZES and tau == TAU:
                        [pair] = hits["allseed"]
                        assert [r["row"] for r in pair] == ["54101", "67036"]
                        worst = errors(pair, sizes)["allseed"]
                        assert worst < Decimal("0.058") and half_gap(pair) > Decimal("0.265")
                        assert pair[0]["formula"] not in panels["J5"]
                        assert half_gap(pair) - Decimal("0.04") >= tau > worst + Decimal("0.04")
                        print("  Witness survives any independent label shifts up to 0.04 eV/atom")
                    if task == "M5" and cut == 3 and sizes == SIZES and tau == Decimal("0.05"):
                        [pair] = hits["allseed"]
                        assert [r["row"] for r in pair] == ["120535", "117233"]
                        assert half_gap(pair) - Decimal("0.0015") >= tau
                        assert errors(pair, sizes)["allseed"] + Decimal("0.0015") < tau
                        print(
                            "  Witness survives any independent label shifts up to 0.0015 eV/atom"
                        )
    print("PASS")


if __name__ == "__main__":
    main()
