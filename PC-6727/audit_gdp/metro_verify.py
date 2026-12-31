"""Offline check of the logistic spatial model, using beta integrals and dense LU."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import special, stats

from count_bound import person_certificate

OUT = Path("results/metro_field")
MAIN = OUT / "logistic_500"
RATE = np.pi / np.sqrt(3)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def data():
    path = Path("evidence/metro_2013.csv")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "a1ee70522610140edd0eb8cdd40bb3aa1501071f89baaa1965e14687996e5189")
    rows = read(path)
    return np.array([[float(r[k]) for k in ("pop", "gdp_musd", "lat", "lon")] for r in rows])


def design(table, radius):
    x, y, latitude, longitude = table.T
    n = len(x)
    # Haversine chord length instead of a Cartesian pdist calculation.
    lat, lon = np.radians(latitude), np.radians(longitude)
    d = 12742 * np.sqrt(np.sin((lat[:, None] - lat) / 2)**2
                        + np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2)**2)
    neighbors = np.argsort(d, axis=1)
    assert np.all(np.sort(d, axis=1)[:, 1] < np.sort(d, axis=1)[:, 2])
    a = np.eye(n)[neighbors[:, 1]]
    a = a + a.T
    h = a / np.sqrt(np.outer(a.sum(axis=1), a.sum(axis=1)))
    k = (1 + np.sqrt(3) / radius * d) * np.exp(-np.sqrt(3) / radius * d)
    k = k / np.sqrt(np.outer(np.linalg.norm(k, axis=1), np.linalg.norm(k, axis=1)))
    t = np.log(x) - np.log(x).mean()
    f = np.clip((latitude - 38) / 10, -1.5, 1.5)
    g = np.clip((longitude + 95) / 20, -1.5, 1.5)
    s = np.clip(np.log(np.sort(d, axis=1)[:, 8] / 200), -1.5, 1.5)
    return h, k, t, f, g, s


def evaluate(row, geo, ly=None):
    h, k, t, f, g, s = geo
    p = {key: float(value) for key, value in row.items()}
    n = len(t)
    q = p["tilt"]
    scale = .5 / (1 + np.exp(-(p["scale"] + t * p["pop"] + f * p["latitude"] + g * p["longitude"]
                              + s * p["spacing"] + s*s * p["spacing2"] + f*f * p["latitude2"]
                              + g*g * p["longitude2"] + f*g * p["interaction"])))
    m = np.eye(n) + p["local"] * h + p["regional"] * k
    diagonal = scale / np.linalg.norm(m, axis=1)
    b = m * diagonal[:, None]
    left, right = 1 + q / RATE, 1 - q / RATE
    psi = (special.betaln(left + b / RATE, right - b / RATE)
           - special.betaln(left, right)).sum(axis=1)
    center = p["intercept"] + p["beta"] * t - psi
    if ly is None:
        return center, b, left, right
    u = np.linalg.solve(b, ly - center)
    w = special.expit(RATE * u)
    log_pdf = stats.beta.logpdf(w, left, right) + np.log(RATE * w * (1 - w))
    sign, logdet = np.linalg.slogdet(b)
    assert sign == 1
    nll = ly.sum() + logdet - log_pdf.sum()
    z = stats.norm.ppf(stats.beta.cdf(w, left, right))
    rank = np.corrcoef(stats.rankdata(t), stats.rankdata(z))[0, 1]
    k3 = stats.normaltest(z).statistic + (n - 3) / 1.06 * np.arctan(rank)**2
    # Integrated rounding kernel has unit mass on the product of (y_i - 1, y_i + 1).
    min_singular = (1 - p["local"]) * min(diagonal)
    radii = -np.log1p(-np.exp(-ly))
    loss = radii.sum() + (RATE + abs(q)) * np.sqrt(n) * np.linalg.norm(radii) / min_singular
    return dict(nll=nll, k3=k3, bic=2*nll + p["k"] * np.log(n), rounding_loss=loss,
                min_singular_bound=min_singular, psi_max=psi.max())


def check_null(free_fit, null_fit):
    report = json.loads((MAIN / "null_test.json").read_text())
    records = read(MAIN / "null_refits.csv")
    assert report["seed"] == 6727404 and report["null_beta"] == float(null_fit["beta"]) == 1
    assert report["draws"] == len(records) == 199
    assert [int(r["i"]) for r in records] == list(range(1, 200))
    lr = np.array([2 * (float(r["null_nll"]) - float(r["nll"])) for r in records])
    np.testing.assert_allclose(lr, [float(r["statistic"]) for r in records], atol=1.e-9, rtol=0)
    observed = 2 * (float(null_fit["nll"]) - float(free_fit["nll"]))
    assert observed == report["observed"] and np.min(lr) >= -1.e-5
    hits = int(np.sum(lr >= observed))
    assert hits == report["exceed"] and (hits + 1) / 200 == report["add_one_p"]
    np.testing.assert_allclose([lr.max(), np.quantile(lr, .95)], [report["max_stat"], report["q95"]])
    return report


def verify():
    table = data()
    x, y = table[:, :2].T
    n = len(y)
    assert n == 381 and x.sum() == 270277514 and y.sum() == 15079920 and y.min() == 1875
    geo = design(table, 500)
    observed, null = read(MAIN / "fit.csv")
    refit = evaluate(observed, geo, np.log(y))
    permutation = np.random.default_rng(6727410).permutation(n)
    shuffled = evaluate(observed, design(table[permutation], 500), np.log(y[permutation]))
    assert abs(shuffled["nll"] - refit["nll"]) < 1.e-7
    comparisons = []
    for radius in (250, 500, 900):
        rows = read(OUT / f"logistic_{radius}" / "fit.csv")
        for r in rows:
            check = evaluate(r, design(table, radius), np.log(y))
            for key in ("nll", "k3", "bic"):
                assert abs(check[key] - float(r[key])) < 1.e-6
        comparisons.append(dict(radius=radius, beta=float(rows[0]["beta"]), bic=float(rows[0]["bic"]),
                                delta_bic=float(rows[1]["bic"]) - float(rows[0]["bic"])))
    witnesses = read(Path("audit_gdp/witnesses.csv"))
    below, above = [[int(r[key]) for r in witnesses] for key in ("below", "above")]
    person = person_certificate(x, y, below, above, "1.12")
    assert person["log_probability_upper"] == -369834
    draws = read(MAIN / "draws_6727403.csv")
    assert [int(r["i"]) for r in draws] == list(range(1, 400))
    center, b, left, right = evaluate(observed, geo)
    errors = []
    for r in draws:
        rng = np.random.default_rng([6727403, int(r["i"])])
        u = np.log(rng.gamma(left, size=n) / rng.gamma(right, size=n)) / RATE
        calc = evaluate(r, geo, center + b @ u)
        errors.append([abs(calc[key] - float(r[key])) for key in ("nll", "k3")])
    assert np.max(errors) < 1.e-5
    tests = {}
    for r in read(MAIN / "tests_6727403.csv"):
        name = r["metric"]
        hits = sum(float(draw[name]) >= float(observed[name]) for draw in draws)
        assert hits == int(r["exceed"]) and (1 + hits) / 400 == float(r["p"])
        tests[name] = float(r["p"])
    ref = {r["model"]: float(r["bic_n"]) for r in read(Path("results/baseline/fits.csv"))
           if r["series"] == "usa_gdp" and r["model"] != "P"}
    assert len(ref) == 4
    # Closed form for the constant log-variance reference, including its Jacobian.
    design_l2 = np.column_stack([np.ones(n), np.log(x)])
    coefs = np.linalg.lstsq(design_l2, np.log(y), rcond=None)[0]
    variance = np.mean((np.log(y) - design_l2 @ coefs)**2)
    l2_bic = 2*np.log(y).sum() + n * (np.log(2*np.pi*variance) + 1) + 3*np.log(n)
    assert abs(l2_bic - ref["L2"]) < 1.e-7
    assert len(tests) == 15 and min(tests.values()) > .05
    basic = 2 * float(observed["beta"]) - np.quantile([float(r["beta"]) for r in draws], [.975, .025])
    summary = dict(n=n, beta=float(observed["beta"]), basic_interval=basic.tolist(),
                   nominal_k3_p=stats.chi2.sf(refit["k3"], 3), independent=refit,
                   permutation_nll_difference=shuffled["nll"] - refit["nll"],
                   max_refit_nll_k3_difference=np.max(errors, axis=0).tolist(), calibration=tests,
                   radius_sensitivity=comparisons, baseline=ref, continuous_gain=min(ref.values()) - refit["bic"],
                   integer_bic_upper=refit["bic"] + 2 * refit["rounding_loss"],
                   person_bic_lower=-2 * person["log_probability_upper"],
                   likelihood_ratio=check_null(observed, null), closed_form_l2_bic=l2_bic,
                   doubling_factor=2**float(observed["beta"]),
                   tilt_at_upper_bound=sum(float(r["tilt"]) >= .8 - 1e-8 for r in draws))
    (MAIN / "verified.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    verify()
