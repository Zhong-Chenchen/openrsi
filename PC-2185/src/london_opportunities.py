"""London resident-pair opportunities implied by the two released workplace tables."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import brentq

from verify_london_independent import EXPECTED, read_inputs

DIRECTORY = Path(".cache/london_14159")
POP_FILE = "historical-census-tables-2011.xlsx"
POP_HASH = "e9b8cbdf6f46f89370563cbe20a72dbaaa45a3aa51506386cc264fd1630309f2"
BANDS = ((2, 50), (5, 35), (8, 30), (5, 20), (15, 45))


def populations(names):
    """V and W on Table 1 hold counts of usual residents. Verify against Table 2 Data."""
    path = DIRECTORY / POP_FILE
    if hashlib.sha256(path.read_bytes()).hexdigest() != POP_HASH:
        raise ValueError("Unexpected historical census workbook")
    book = load_workbook(path, read_only=True, data_only=True)
    rows = list(book["Table 1"].values)
    totals = {r[1]: (r[15], r[18]) for r in book["Table 2 Data"].values if r[2] == "Total"}
    book.close()
    assert tuple(map(int,rows[2][21:23])) == (2001,2011)
    assert "All Usual Residents" in rows[46][0]
    raw = {r[0]: np.array(r[21:23], dtype=float) for r in rows[3:36]}
    assert set(raw) == {a for name in names for a in name.split(",")} and len(raw) == 33
    for name, data in raw.items():
        assert np.max(np.abs(data - np.rint(data))) < 1e-6
        assert np.array_equal(np.rint(data), totals[name])
    combined = [sum(raw[n] for n in name.split(",")) for name in names]
    counts = np.rint(np.array(combined)).astype(np.int64).T
    assert np.array_equal(counts.sum(1), rows[40][21:23])
    return counts


def blocks(xy):
    members = [np.arange(len(xy))]
    for axis in (0,1,0):
        members = [piece for subset in members
                   for piece in np.split(subset[np.argsort(xy[subset,axis])],2)]
    labels = np.empty(len(xy), dtype=int)
    for k, indices in enumerate(members):
        labels[indices] = k
    return labels


def projection(x, exposure, observed):
    """Profile out the intercept, then match the observed mean log distance."""
    mean = (x @ observed) / observed.sum()
    def score(gamma):
        return (x - mean) @ (exposure * np.exp(-gamma * x))
    gamma = brentq(score, -5., 5., xtol=1e-13)
    fitted = exposure * np.exp(-gamma*x)
    fitted *= observed.sum()/fitted.sum()
    err = abs((fitted-observed) @ x) / observed.sum()
    if err > 1e-11:
        raise ValueError(f"Distance score error {err}")
    return float(gamma)


def observations(flow, population, i, j):
    """i < j, so every unordered cross-residence pair is counted once."""
    selected = flow.sum(1)
    work = flow[i] * flow[j]
    eligible = selected[i] * selected[j]
    resident = population[i] * population[j]
    together = work.sum(1)
    assert (together > 0).all() and (together <= eligible).all() and (eligible <= resident).all()
    assert np.array_equal(together, (flow @ flow.T)[i,j])
    return resident, eligible, together, work


def slopes(x, resident, eligible, together):
    return np.array([projection(x,resident,together), projection(x,eligible,together),
                     projection(x,resident,eligible)])


def results(x, flow, pops, i, j):
    rows = []
    for trips, population in zip(flow,pops):
        resident, eligible, together, work = observations(trips,population,i,j)
        gamma = slopes(x,resident,eligible,together)
        rows.append(dict(gamma=gamma.tolist(), resident_pairs=int(resident.sum()),
                         commuter_pairs=int(eligible.sum()), same_work_pairs=int(together.sum()),
                         resident_rate=float(together.sum()/resident.sum()),
                         conditional_rate=float(together.sum()/eligible.sum()),
                         by_workplace=work.sum(0).tolist(),
                         min_count=int(together.min()), max_count=int(together.max())))
    diff = np.subtract(rows[1]["gamma"],rows[0]["gamma"])
    return dict(years=rows, delta=diff.tolist(), pairs=len(i))


def log_factorization(flow, pops, i, j, x):
    """Fixed weights make the coverage and work-share log slopes exactly additive."""
    raw = [observations(f,p,i,j) for f,p in zip(flow,pops)]
    weights = np.mean([r/r.sum() for r,_,_,_ in raw],axis=0)
    centered = x-weights @ x
    contrast = -(weights * centered)/(weights @ centered**2)
    estimates = []
    for resident, eligible, together, _ in raw:
        columns = np.array([together/resident,together/eligible,eligible/resident])
        slope = np.log(columns) @ contrast
        assert abs(slope[0]-slope[1]-slope[2]) < 1e-12
        estimates.append(slope.tolist())
    return dict(years=estimates, delta=np.subtract(estimates[1],estimates[0]).tolist())


def paired_summary(estimates):
    arr = np.asarray(estimates)
    delta = arr[:,1]-arr[:,0]
    return dict(years=arr.tolist(), sd=delta.std(axis=0,ddof=1).tolist(),
                quantiles=np.quantile(delta,[.025,.5,.975],axis=0).tolist())


def spatial_checks(flow, pops, i, j, x, labels, mult, include_draws):
    baseline = [observations(f,p,i,j)[:3] for f,p in zip(flow,pops)]
    checks = {}
    for mode in ("delete_residences", "delete_residences_and_workplaces"):
        changes = []
        for block in range(8):
            keep = (labels[i] != block) & (labels[j] != block)
            restricted = flow.copy()
            if mode.endswith("and_workplaces"):
                restricted[:,:,labels==block] = 0
            data = results(x[keep],restricted,pops,i[keep],j[keep])
            changes.append(data["delta"])
        checks[mode] = dict(deltas=changes, se=(np.std(changes,axis=0)*np.sqrt(7)).tolist())
    if include_draws:
        for rule in ("product","distinct_blocks"):
            estimates = []
            for w in mult:
                weights = w[labels[i]] * w[labels[j]]
                if rule == "distinct_blocks":
                    same = labels[i]==labels[j]
                    weights[same] = w[labels[i[same]]]
                year_pair = [slopes(x,r*weights,e*weights,y*weights) for r,e,y in baseline]
                estimates.append(year_pair)
            checks[rule] = paired_summary(estimates)
    return checks


def destination_checks(flow, pops, i, j, x, names):
    """Remove each work destination from both years, retaining all resident origins."""
    changes = []
    for k,name in enumerate(names):
        reduced = flow.copy()
        reduced[:,:,k] = 0
        row = results(x,reduced,pops,i,j)
        changes.append(dict(removed=name, delta=row["delta"],
                            gamma=[r["gamma"] for r in row["years"]]))
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--reps",type=int,default=1000)
    ap.add_argument("--seed",type=int,default=218502)
    opt = ap.parse_args()
    if opt.reps < 2:
        ap.error("Need at least two replicates")
    names, coords, d, flows = read_inputs(DIRECTORY)
    pop = populations(names)
    inter = flows.copy()
    inter[:,np.arange(32),np.arange(32)] = 0
    assert inter.sum((1,2)).tolist() == [1790290,2086834]
    assert (inter.sum(2) <= pop).all()
    assert (flows.sum(2) <= pop).all()
    labels = blocks(coords)
    rng = np.random.default_rng(opt.seed)
    mult = rng.dirichlet(np.ones(8),size=opt.reps)*8
    report = dict(sources={**EXPECTED, POP_FILE:POP_HASH},
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  years=[2001,2011], names=names, blocks=labels.tolist(), seed=opt.seed,reps=opt.reps,
                  usual_residents=pop.sum(1).tolist(), inter_commuters=inter.sum((1,2)).tolist(),
                  all_london_work=flows.sum((1,2)).tolist(),
                  gamma_order=["same_work_per_resident_pair","same_work_per_selected_worker_pair",
                               "selected_worker_pairs_per_resident_pair"],bands=[])
    for low, high in BANDS:
        i,j = np.where(np.triu((d>=low)&(d<=high),1))
        x = np.log(d[i,j])
        row = results(x,inter,pop,i,j)
        row["band_km"] = [low,high]
        row["log_factorization"] = log_factorization(inter,pop,i,j,x)
        row["include_home_zone_jobs"] = results(x,flows,pop,i,j)
        row["spatial"] = spatial_checks(inter,pop,i,j,x,labels,mult,(low,high)==BANDS[0])
        row["drop_workplace"] = destination_checks(inter,pop,i,j,x,names)
        print(low, high, len(i), "delta", row["delta"],"SE", row["spatial"]["delete_residences"]["se"],
              "including own work zone", row["include_home_zone_jobs"]["delta"],flush=True)
        report["bands"].append(row)
    opt.out.write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    main()
