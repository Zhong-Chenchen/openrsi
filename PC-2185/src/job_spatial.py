"""Recheck the paired NYC bootstrap and perturb geography jointly across job definitions."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from check_ny_jobs import A
from dual_fit import conditional_pair, count_projection
from job_geography import alternatives, bands, collapse, load_years
from london_opportunities import blocks, projection
from selection_common_support import write_output
from validate_tlc_inputs import digest_file


def weighted_changes(flow, resident, x, mask, node, duplicate_work, extra=None):
    # A repeated copy of a block duplicates its home and work nodes. Collapsing
    # them multiplies each OD likelihood term by the product of copy counts.
    weights = np.outer(node, node)
    keep = mask & (weights > 0)
    weighted = flow * weights
    fits = [count_projection(data, x, keep)[0] for data in weighted]
    pair = conditional_pair(weighted, x, keep)[0]
    worst = max(result["score"] for result in [*fits, pair])
    i, j = np.where(np.triu(keep, 1))
    denominator = resident[:, i]*resident[:, j]
    # Duplicate workplace labels count once per copy, not the square of that count.
    workweights = node if duplicate_work else np.ones(len(node))
    same = ((flow*workweights) @ flow.transpose(0, 2, 1))[:, i, j]

    def difference(events):
        v = [projection(x[i,j], weights[i,j]*base, weights[i,j]*y)
             for base, y in zip(denominator, events)]
        return v[1]-v[0]

    changes = [fits[1]["coef"][0]-fits[0]["coef"][0], pair["coef"][0], difference(same)]
    if extra is not None:
        changes.append(difference(extra[:, i, j]))
    return np.array(changes), worst, float(np.max(same/denominator))


def check_resampling(flow, resident, x, mask, labels, reps):
    archive = A / "bootstrap_2002_2022_km_500.json"
    reference = json.loads(archive.read_text())
    assert not reference["failures"] and reference["attempts"] == 500
    assert all(np.all(labels[members] == k) for k,members in enumerate(reference["blocks"]))
    sequence = np.random.default_rng(reference["seed"]).integers(0, 8, size=(reps,8))
    diffs, numbers = [], []
    trace = []
    for k, draw in enumerate(sequence):
        row = reference["replicates"][k]
        assert row["block_draw"] == draw.tolist()
        multiplicity = np.bincount(draw, minlength=8)[labels]
        result, score, largest = weighted_changes(flow, resident, x, mask, multiplicity, True)
        previous = [row[key] for key in ("od_change", "pair_change", "opportunity_change")]
        diff = abs(result-previous)
        assert max(diff) < 1e-8
        diffs.append(diff)
        numbers.append(result)
        trace.append([score, largest, int((multiplicity>0).sum())])
    return dict(source=digest_file(archive), reps=reps, max_error=np.max(diffs,axis=0).tolist(),
                percentiles=np.percentile(numbers, [2.5,50,97.5], axis=0).tolist(),
                score_max=max(r[0] for r in trace), max_weighted_event_ratio=max(r[1] for r in trace),
                min_retained_groups=min(r[2] for r in trace), differences=np.asarray(diffs).tolist())


def summarize(series):
    return dict(quantiles=np.percentile(series,[2.5,50,97.5],axis=0).tolist(),
                positive=(series>0).sum(axis=0).tolist(), total=int(len(series)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reps", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=218502)
    args = parser.parse_args()
    assert 2 <= args.reps <= 1000
    years = [2002, 2014, 2015, 2022]
    tables, _ = load_years(years)
    centers = tables[2002]["centers"]
    x, mask = bands(centers)["km"]
    labels = blocks(centers)
    prior_path = Path("results/job_geography.json")
    prior = json.loads(prior_path.read_text())
    initial = {yr:tables[yr]["workplaces"] for yr in years}
    ranking = np.argsort(-abs(initial[2015].sum(0)-initial[2014].sum(0)), kind="stable")
    groups = tables[2002]["groups"]
    workplace = {yr:dict(alternatives(initial[yr], ranking)) for yr in years}
    meta = dict(reps=args.reps, seed=args.seed, source=digest_file(prior_path),
                script=digest_file(Path(__file__)), blocks=labels.tolist(),
                measures=["OD", "pair", "same_group", "same_tract"], km=[2,50])
    node = np.random.default_rng(args.seed).dirichlet(np.ones(8), size=args.reps)*8
    report = dict(complete=False, metadata=meta, comparisons={})
    if args.out.exists():
        report = json.loads(args.out.read_text())
        assert report["metadata"] == meta
    endpoint_flow = np.stack([tables[y]["flow"][0] for y in (2002, 2022)])
    endpoint_jobs = np.stack([tables[y]["states"].sum(1) for y in (2002, 2022)])
    if "reference_bootstrap" not in report:
        audit = check_resampling(endpoint_flow, endpoint_jobs, x, mask, labels, min(500, args.reps))
        report["reference_bootstrap"] = audit
        print(datetime.now(timezone.utc).isoformat(), "audit", audit["max_error"], flush=True)
        write_output(args.out, report)
    for early, late in ((2002, 2022), (2014, 2015), (2015, 2022)):
        interval = f"{early}_{late}_km"
        reference = prior["changes"][interval]
        resident = np.stack([tables[yr]["states"].sum(1) for yr in (early, late)])
        record = report["comparisons"].setdefault(interval, {})
        for version in ("full", "drop_3"):
            data = [workplace[yr][version].astype(float) for yr in (early, late)]
            flow = np.stack([collapse(table, groups) for table in data])
            events = np.stack([table @ table.T for table in data])
            point = weighted_changes(flow, resident, x, mask, np.ones(64), False, events)[0]
            suffix = "all" if version=="full" else version
            ref = [reference["od"][version], reference["pair"][version]["delta"],
                   reference["opportunities"][f"64_{suffix}"], reference["opportunities"][f"2325_{suffix}"]]
            assert max(abs(point-ref)) < 1e-9
            out = record.setdefault(version, dict(point=point.tolist(), draws=[], worst_score=0.))
            for k in range(len(out["draws"]), args.reps):
                result, score, _ = weighted_changes(flow, resident, x, mask, node[k,labels], False, events)
                out["draws"].append(result.tolist())
                out["worst_score"] = max(out["worst_score"], score)
                if (k+1) % 100 == 0:
                    write_output(args.out, report)
                    print(datetime.now(timezone.utc).isoformat(), interval, version, k+1, flush=True)
            out["summary"] = summarize(np.array(out["draws"]))
            print(interval, version, out["summary"], flush=True)
            write_output(args.out, report)
        change = np.subtract(record["drop_3"]["draws"], record["full"]["draws"])
        record["drop_3_minus_full"] = summarize(change)
        record["point_drop_3_minus_full"] = np.subtract(record["drop_3"]["point"],
                                                         record["full"]["point"]).tolist()
    report["complete"] = True
    write_output(args.out, report)


if __name__ == "__main__":
    main()
