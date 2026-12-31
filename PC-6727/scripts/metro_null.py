"""Fixed-design parametric likelihood-ratio check, with both sides refitted."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
import multiprocessing

import numpy as np

from metro_field import OUT, get_field
from series import write_rows

TARGET = OUT / "logistic_500"


def run_block(task):
    p, seed, indices = task
    field, _ = get_field(500, "logistic")
    rows = []
    for i in indices:
        ly = field.simulate(p, np.random.default_rng([seed, i]))
        p0, fixed = field.fit(ly, null=True, warm=p)
        p1, free = field.fit(ly, warm=p0)
        lr = 2 * (fixed["nll"] - free["nll"])
        assert lr >= -1.e-5
        rows.append(dict(i=i, null_nll=fixed["nll"], nll=free["nll"], statistic=lr,
                         beta=p1[1], null_tilt=p0[2], tilt=p1[2]))
    return rows


def main(args):
    field, ly = get_field(500, "logistic")
    with (TARGET / "fit.csv").open() as f:
        free, fixed = list(csv.DictReader(f))
    null = np.array([float(fixed[name]) for name in field.fields])
    observed = 2 * (float(fixed["nll"]) - float(free["nll"]))
    assert abs(field.nll(null, ly)[0] - float(fixed["nll"])) < 1.e-6
    # Check both fits over a wider, finite-first-moment family.
    field.bounds[2] = (-1.25, 1.25)
    sensitivity = []
    for fixed_beta in (False, True):
        p, values = field.fit(ly, null=fixed_beta)
        sensitivity.append(dict(null=int(fixed_beta), **values, **dict(zip(field.fields, p))))
    write_rows(TARGET / "first_moment.csv", sensitivity)
    batches = [(null, args.seed, range(i, min(i + 8, args.draws + 1)))
               for i in range(1, args.draws + 1, 8)]
    draws = []
    with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        for block in pool.map(run_block, batches):
            draws.extend(block)
            write_rows(TARGET / "null_refits.csv", draws)
            if len(draws) % 40 == 0:
                print("completed", len(draws), flush=True)
    values = np.array([row["statistic"] for row in draws])
    exceed = int(np.sum(values >= observed))
    result = dict(seed=args.seed, observed=observed, draws=len(draws), exceed=exceed,
                  add_one_p=(1 + exceed) / (1 + len(draws)), max_stat=float(values.max()),
                  q95=float(np.quantile(values, .95)), null_beta=float(null[1]))
    print(result)
    (TARGET / "null_test.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=6727404)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--draws", type=int, default=199)
    main(parser.parse_args())
