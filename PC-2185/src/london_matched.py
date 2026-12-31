"""Independent WU02EW recount and age-matched OD, workplace, and merger checks."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from dual_fit import conditional_pair, count_projection
from london_mergers import D, LONDON, MSOA, project, series, xy_polygons
from london_opportunities import blocks, populations
from merger_stability import contrast, rank_summary
from selection_common_support import write_output
from validate_tlc_inputs import digest_file
from verify_london_independent import read_inputs

AGE = D / "age_audit"
ARCHIVE = AGE / "cache/wu02ew_v2.zip"
SHA = "bd2bdcd90d467f648ebf6cafc608ffca28591ddffd351dd1f0c056bba5bde963"
AGE_NAMES = ["16-24", "25-34", "35-49", "50-64", "65-74", "75+"]
MEASURES = ["od", "pair", "opportunity_resident", "opportunity_worker"]


def read_age(names):
    assert digest_file(ARCHIVE) == SHA
    codes = pd.read_csv(MSOA / "lookup.csv", usecols=["MSOA11CD", "LAD11NM"]).drop_duplicates()
    assert len(codes) == codes.MSOA11CD.nunique() == 983
    borough = codes.set_index("MSOA11CD").LAD11NM.map(dict(zip(names, range(33))))
    assert borough.notna().all()
    total = np.zeros((6, 33, 33), dtype=np.int64)
    rows = matched = 0
    with zipfile.ZipFile(ARCHIVE) as source, source.open("wu02ew_v2.csv") as stream:
        for frame in pd.read_csv(stream, chunksize=98304, encoding="utf-8-sig"):
            assert frame.columns.tolist() == ["Area of residence", "Area of workplace",
                                              "All categories: Age 16 and over", *AGE_NAMES]
            rows += len(frame)
            assert np.array_equal(frame.iloc[:, 2], frame.iloc[:, 3:].sum(axis=1))
            assert not frame.isna().any().any()
            assert (frame.iloc[:, 3:].to_numpy() >= 0).all()
            group = frame.groupby([frame.iloc[:, 0].map(borough), frame.iloc[:, 1].map(borough)])
            matched += int(group.size().sum())
            sub = group[AGE_NAMES].sum()
            i, j = (level.to_numpy(dtype=int) for level in
                    (sub.index.get_level_values(0), sub.index.get_level_values(1)))
            total[:, i, j] += sub.to_numpy().T
    assert (rows, matched) == (2402201, 352300)
    check = json.loads((AGE / "age_matrices_2011.json").read_text())["within_london_33_by_33"]
    assert check["residence_names"] == check["workplace_names"] == names
    combined = total.sum(0)
    for key, values in (("all_16_plus", combined), ("age_16_74", total[:-1].sum(0)),
                        ("age_75_plus", total[-1])):
        assert np.array_equal(values, check["matrices"][key])
    return total, dict(rows=rows, london_rows=matched, age_titles=AGE_NAMES,
                       counts=total.sum((1,2)).tolist(), checked_cells=33*33*3)


def reconstruct():
    names32, coords, dist32, ref = read_inputs(LONDON)
    with (LONDON / "2001.csv").open(encoding="latin1", newline="") as inp:
        rows = list(csv.reader(inp))
    names = rows[0][2:35]
    old = np.asarray([r[2:35] for r in rows[1:34]], dtype=np.int64)
    ages, audit = read_age(names)
    index = {name:k for k, area in enumerate(names32) for name in area.split(",")}
    transform = np.eye(32, dtype=np.int64)[[index[n] for n in names]].T
    original = np.stack((old, ages.sum(0)))
    assert np.array_equal(transform @ original @ transform.T, ref)
    flow = np.stack((old, ages[:-1].sum(0)))
    selected = transform @ flow
    selected[:, transform.astype(bool)] = 0
    flow32 = selected @ transform.T
    assert flow32.sum((1,2)).tolist() == [1790290, 2079396]
    audit["cross_32_lost_75_plus"] = int(ref[1].sum()-np.trace(ref[1])-flow32[1].sum())
    _, dist33 = xy_polygons(names)
    flow[:, np.eye(33, dtype=bool)] = 0
    original[:, np.eye(33, dtype=bool)] = 0
    label32 = blocks(coords)
    label33 = label32[transform.argmax(0)]
    return audit, names, selected, (flow32, populations(names32), dist32, label32), (
        flow, populations(names), dist33, label33), original


def compare_models(flow, population, dist, labels, weights):
    band = (dist >= 2) & (dist <= 50)
    x = np.log(np.where(band, dist, 1))
    a, b, xx, exposure, events = series(flow, population, dist)
    ratios = weights[:, labels[a]] * weights[:, labels[b]]
    opportunity = contrast(xx, exposure, events[:, :, None], ratios)[:, :, :, 0]
    estimates = []
    worst_score = 0.
    for r, draw in enumerate(weights):
        cell = np.outer(draw[labels], draw[labels])
        support = band & (cell > 0)
        weighted = flow*cell
        # Products of node weights are separable offsets in the count projection.
        fits = [count_projection(y, x, support)[0] for y in weighted]
        pair = conditional_pair(weighted, x, support)[0]
        worst_score = max(worst_score, *(f["score"] for f in [*fits, pair]))
        estimates.append([fits[1]["coef"][0] - fits[0]["coef"][0], pair["coef"][0],
                          *(opportunity[r,:,1]-opportunity[r,:,0])])
    values = np.asarray(estimates)
    # Order: equal weights, eight deletions, then paired product perturbations.
    delete = values[1:9]
    draws = values[9:]
    return dict(measures=MEASURES, jobs=flow[:,band].sum(1).tolist(),
                zero_directed_cells=(flow[:,band] == 0).sum(1).tolist(), cells=int(band.sum()),
                point=values[0].tolist(), worst_score=worst_score, deletions=delete.tolist(),
                jackknife_se=(np.sqrt(7)*delete.std(axis=0)).tolist(),
                percentiles=np.percentile(draws, [2.5, 50, 97.5], axis=0).tolist(),
                positive=(draws>0).sum(axis=0).tolist(), draws=draws.tolist())


def merger_test(names, flow, pop, dist, labels, weights, reference):
    earlier = json.loads(Path("results/london_mergers.json").read_text())
    assert names == earlier["names"]
    pairs = earlier["mergers"]
    definitions = [[names.index(n) for n in rec["workplaces"]] for rec in pairs]
    core, = [k+1 for k,rec in enumerate(pairs) if rec["core"]]
    a, b, xx, exposure, events = series(flow, pop, dist)
    outcomes = [events]
    for i, j in definitions:
        merged = flow.copy()
        merged[:, :, i] += merged[:, :, j]
        merged[:, :, j] = 0
        outcomes.append((merged @ merged.transpose(0, 2, 1))[:, a, b])
    outcomes = np.stack(outcomes, axis=2)
    assert (outcomes[:, :, 1:] >= events[:, :, None]).all()
    assert (outcomes <= exposure[1, :, :, None]).all()
    ratios = weights[:, labels[a]] * weights[:, labels[b]]
    result = dict(mergers=[r["workplaces"] for r in pairs], core=core, checks={})
    sets = {"all":list(range(1, 529)),
            "edge":[k+1 for k,r in enumerate(pairs) if r["edge_km"]>.001]}
    for rule, w in (("point", ratios[:1]), ("delete", ratios[1:9]),
                    ("product", ratios[9:]), ("geometric_mean", np.sqrt(ratios[9:]))):
        fitted = np.concatenate([contrast(xx, exposure, outcomes, w[k:k+40])
                                 for k in range(0, len(w), 40)])
        delta = fitted[:, :, 1] - fitted[:, :, 0]
        if rule == "point":
            exact = np.stack([project(xx, exposure, y) for y in outcomes.transpose(2, 0, 1)], axis=2)
            error = float(abs(fitted[0]-exact).max())
            assert error < 1e-9
            result["maximum_point_error"] = error
            result["point_gamma"] = exact.tolist()
        if rule in ("point","delete"):
            errors = []
            for tag, k in (("split_33", 0), ("merged_32", core)):
                ref = reference[f"opportunity_{tag}_workplaces_16_74"]
                rows = [ref["full"]] if rule=="point" else ref["residence_block_deletions"]
                target = np.array([[r["delta_resident"],r["delta_worker"]] for r in rows])
                errors.append(float(abs(delta[:, :, k]-target).max()))
            assert max(errors) < 1e-9
            result[rule+"_max_reference_error"] = max(errors)
        summary = {label:{key:rank_summary(delta[:,e], core, ids) for key,ids in sets.items()}
                   for e,label in enumerate(("resident","worker"))}
        result["checks"][rule] = dict(summary=summary, split=delta[:,:,0].tolist(),
                                      combined=delta[:,:,core].tolist(),
                                      shift_percentiles=np.percentile(delta[:,:,core]-delta[:,:,0],
                                                                      [2.5,50,97.5],axis=0).tolist())
        worker = summary["worker"]["all"]
        print(rule, "worker", {k:worker[k] for k in
              ("positive_split","positive_core","core_flips","only_core_flips","core_largest_abs_shift")},
              flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reps", type=int, default=1000)
    opt = parser.parse_args()
    assert 1 <= opt.reps <= 1000
    prior = json.loads((AGE / "age_matched_fits.json").read_text())
    audit, names, selected, grouped, native, original = reconstruct()
    _, pop, dist, labels = grouped
    print(datetime.now(timezone.utc).isoformat(), audit, flush=True)
    d = json.loads((D / "wu03ew_split_summary.json").read_text())["paired_geographic_weights"]
    draws = np.random.default_rng(d["seed"]).dirichlet(np.ones(8), size=opt.reps)*8
    assert draws.tolist() == d["weights"][:opt.reps]
    weights = np.vstack((np.ones(8), 1-np.eye(8), draws))
    report = dict(complete=False, seed=d["seed"], reps=opt.reps, age_archive=SHA,
                  scripts={n:digest_file(Path(f"src/{n}.py")) for n in
                           ("london_matched", "london_mergers", "merger_stability", "dual_fit")},
                  inputs=audit, blocks32=labels.tolist(), blocks33=native[3].tolist())
    report["matched_mergers"] = merger_test(names, selected, pop, dist, labels, weights, prior)
    write_output(opt.out, report)
    for name, model in (("matched_32", grouped), ("matched_33", native),
                        ("unmatched_33", (original, *native[1:]))):
        result = compare_models(*model, weights)
        report[name] = result
        if name == "matched_32":
            ref = prior["commuting_16_74"]
            rows = [ref["full"], *ref["residence_block_deletions"]]
            expected = [[r["delta_gamma_ppml"], r["delta_gamma_pair"]] for r in rows]
            found = np.asarray([result["point"], *result["deletions"]])[:, :2]
            report["max_od_reference_error"] = float(abs(found-expected).max())
            assert report["max_od_reference_error"] < 1e-8
            combined = np.array(report["matched_mergers"]["checks"]["product"]["combined"])
            err = float(abs(combined-np.array(result["draws"])[:,2:]).max())
            assert err < 1e-9
            report["max_merged_draw_error"] = err
        if name == "unmatched_33":
            base = json.loads(Path("results/london_mergers.json").read_text())["native"]
            expected = [base["separate"][1]["coef"][0]-base["separate"][0]["coef"][0],
                        base["pair"]["coef"][0], *base["delta"]]
            assert np.max(abs(np.subtract(expected, result["point"]))) < 1e-8
        print(datetime.now(timezone.utc).isoformat(), name, result["point"], result["jackknife_se"],
              result["percentiles"], flush=True)
        write_output(opt.out, report)
    report["complete"] = True
    write_output(opt.out, report)


if __name__ == "__main__":
    main()
