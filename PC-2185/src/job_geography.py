"""How concentration and spatial resolution affect New York job-pair projections."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from check_ny_jobs import A, CACHE, GEO
from dual_fit import conditional_pair, count_projection
from london_opportunities import projection
from selection_common_support import write_output
from validate_tlc_inputs import digest_file

PERIODS = [(2002, 2022), (2002, 2014), (2014, 2015), (2015, 2022),
           (2015, 2019), (2019, 2022), (2008, 2009)]


def load_years(years):
    audit = json.loads(Path("results/ny_jobs_check.json").read_text())
    assert audit["complete"] and digest_file(GEO) == audit["metadata"]["shape_sha256"]
    hashes = {row["year"]:row["group_sha256"] for row in audit["records"]}
    tables = {}
    for year in years:
        path = CACHE / f"{year}.npz"
        assert digest_file(path) == hashes[year]
        with np.load(path) as data:
            tables[year] = dict(data)
    initial = tables[years[0]]
    for record in tables.values():
        for key in ("groups", "centers", "xy"):
            assert np.array_equal(initial[key], record[key])
    common = sorted(set.intersection(*(set(row["work_states"]) for row in audit["records"])))
    return tables, common


def bands(centers):
    dist = cdist(centers, centers)
    masks = {}
    for label, d, low, high in (("km", dist * 1.2/3937, 2, 50), ("mile", dist/5280, 1, 10)):
        mask = (d >= low) & (d <= high)
        masks[label] = (np.log(np.where(mask, d, 1.)), mask)
    return masks


def nested_labels(t):
    # The 64-group labels are the leaves of six ordered binary splits.
    # Keep ascending parent labels and split their tract lists by the same axis rule.
    labels = t["groups"]
    xy = t["xy"]
    nested = {n: labels // (64//n) for n in (8, 16, 32, 64)}
    for n in (128, 256, 512, 1024):
        previous = nested[n//2]
        refined = 2*previous
        for group in range(n//2):
            current = np.flatnonzero(previous == group)
            axis = int(np.argmax(np.ptp(xy[current], axis=0)))
            order = current[np.argsort(xy[current, axis], kind="stable")]
            refined[order[(len(order)+1)//2:]] += 1
        assert np.unique(refined).size == n
        assert np.array_equal(refined // 2, previous)
        nested[n] = refined
    nested[len(labels)] = np.arange(len(labels))
    return nested


def collapse(workplaces, labels):
    n = int(labels.max()) + 1
    positions = labels + np.arange(64)[:, None]*n
    return np.bincount(positions.ravel(), weights=workplaces.ravel(),
                       minlength=64*n).reshape(64, n)


def alternatives(work, order):
    yield "full", work
    for top in (1, 3):
        reduced = work.copy()
        reduced[:, order[:top]] = 0
        yield f"drop_{top}", reduced
    for pct in (1, 2):
        limit = work.sum() * pct/100
        factors = limit/np.maximum(limit, work.sum(axis=0))
        yield f"cap_{pct}pct", work*factors


def shared_fit(assignment, base, x, mask):
    # Home pairs always differ. Each job is assigned to one workplace column.
    i, j = np.where(np.triu(mask, k=1))
    opportunities = (assignment @ assignment.T)[i, j]
    exposure = base[i]*base[j]
    assert (exposure > 0).all() and (opportunities <= exposure + 1e-3).all()
    return dict(gamma=projection(x[i,j], exposure, opportunities),
                pairs=int(i.size), zeros=int((opportunities == 0).sum()),
                events=float(opportunities.sum()), exposure=float(exposure.sum()))


def year_summary(record, common, labels, windows, ranking):
    by_work = record["workplaces"]
    all_jobs = record["states"].sum(1)
    common_jobs = record["states"][:, common].sum(1)
    internal = by_work.sum(1)
    groups = record["groups"]
    cross_area = groups[None, :] != np.arange(64)[:, None]
    crosses = (by_work*cross_area).sum(1)
    info = dict(city_jobs=int(internal.sum()), assigned_jobs=int(all_jobs.sum()),
                common_jobs=int(common_jobs.sum()), cross_jobs=int(crosses.sum()),
                top_tract_jobs=by_work[:, ranking[:3]].sum(0).tolist(),
                by_band={})
    modified = dict(alternatives(by_work, ranking))
    grouped = {k:collapse(v, groups) for k,v in modified.items()}
    assert np.array_equal(grouped["full"], record["flow"][0])
    for band, (x, mask) in windows.items():
        od = {}
        opportunities = {}
        for variant, flows in grouped.items():
            fit = count_projection(flows, x, mask)[0]
            od[variant] = dict(gamma=fit["coef"][0], jobs=float(flows[mask].sum()),
                               zeros=int((flows[mask] == 0).sum()), score=fit["score"],
                               adjusted_city_jobs=float(flows.sum()))
        for n, assignment in labels.items():
            current = collapse(by_work, assignment)
            # Exclude jobs inside a worker's original 64-group home before changing labels.
            outside = collapse(by_work*cross_area, assignment)
            for label, base in (("all", all_jobs), ("common", common_jobs), ("city", internal)):
                opportunities[f"{n}_{label}"] = shared_fit(current, base, x, mask)
            opportunities[f"{n}_cross"] = shared_fit(outside, crosses, x, mask)
        for resolution in (64, len(groups)):
            for name, adjusted in modified.items():
                model = collapse(adjusted, labels[resolution])
                fit = shared_fit(model, all_jobs, x, mask)
                if name == "full":
                    assert abs(fit["gamma"]-opportunities[f"{resolution}_all"]["gamma"]) < 1e-11
                else:
                    opportunities[f"{resolution}_{name}"] = fit
                    alternatives_base = model.sum(axis=1)
                    opportunities[f"{resolution}_{name}_retained"] = shared_fit(
                        model, alternatives_base, x, mask)
        info["by_band"][band] = dict(od=od, opportunities=opportunities)
    return info, grouped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true")
    opt = parser.parse_args()
    years = [2002, 2014, 2015, 2022] if opt.pilot else list(range(2002, 2023))
    tables, common = load_years(years)
    id_list = sorted(row["properties"]["geoid"] for row in json.loads(GEO.read_text())["features"])
    diff = tables[2015]["workplaces"].sum(0) - tables[2014]["workplaces"].sum(0)
    ranking = np.argsort(-np.abs(diff), kind="stable")
    assert len(id_list) == len(diff)
    labels = nested_labels(tables[2002])
    windows = bands(tables[2002]["centers"])
    annual = json.loads((A / "annual_lodesmap_ny.json").read_text())["groups"]["64"]["annual"]
    report = dict(complete=False, pilot=opt.pilot, common_states=common,
                  method="ranked by absolute mapped-NYC workplace jobs change 2014 to 2015",
                  top_three=[dict(geoid=id_list[k], change=int(diff[k])) for k in ranking[:3]],
                  code=digest_file(Path(__file__)), source=digest_file(Path("results/ny_jobs_check.json")),
                  annual={}, changes={})
    matrices = {}
    for year in years:
        row, matrices[year] = year_summary(tables[year], common, labels, windows, ranking)
        for name, source in (("km", "2_50_km"), ("mile", "1_10_mile")):
            prior = annual[year-2002]["bands"][source]
            result = row["by_band"][name]
            assert abs(prior["gamma"]-result["od"]["full"]["gamma"]) < 1e-8
            assert abs(prior["opportunity"]["gamma"]-result["opportunities"]["64_all"]["gamma"]) < 1e-8
        report["annual"][str(year)] = row
        write_output(opt.out, report)
        print(datetime.now(timezone.utc).isoformat(), year, row["top_tract_jobs"], flush=True)
    for early, late in PERIODS:
        if early not in tables or late not in tables:
            continue
        for band, (x, mask) in windows.items():
            u, v = [report["annual"][str(y)]["by_band"][band] for y in (early, late)]
            changes = {label:{k:v[label][k]["gamma"] - a["gamma"] for k, a in u[label].items()}
                       for label in ("od", "opportunities")}
            pairs = {}
            for key in matrices[early]:
                joint = np.stack([matrices[y][key] for y in (early, late)])
                fit = conditional_pair(joint, x, mask)[0]
                pairs[key] = dict(delta=fit["coef"][0], score=fit["score"],
                                  informative=int(((joint.sum(0)>0) & mask).sum()))
            changes["pair"] = pairs
            report["changes"][f"{early}_{late}_{band}"] = changes
            print(early, late, band, "OD", changes["od"]["full"],
                  "pair", pairs["full"]["delta"],
                  "opportunity", [round(changes["opportunities"][f"{n}_all"], 6)
                                   for n in labels], flush=True)
    report["complete"] = True
    write_output(opt.out, report)


if __name__ == "__main__":
    main()
