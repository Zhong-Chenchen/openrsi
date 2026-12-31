"""Refit the spatial ablations and check the analytic score by central differences."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.optimize._numdiff import approx_derivative

from metro_field import get_field
from series import write_rows


def main():
    folder = Path("results/metro_field/logistic_500")
    with (folder / "fit.csv").open() as f:
        observed = next(csv.DictReader(f))
    field, ly = get_field(500, "logistic")
    params = np.array([float(observed[k]) for k in field.fields])
    # Check away from the optimum too, where the first derivative carries signal.
    test = params * .85
    test[0:2] = [9.75, 1.10]
    numerical = approx_derivative(lambda p: field.nll(p, ly)[0], test, method="3-point")
    _, analytic = field.nll(test, ly)
    error = np.max(abs(numerical - analytic))
    np.testing.assert_allclose(numerical, analytic, atol=1e-5, rtol=1e-6)
    rows = []
    for label, fixed in (("independent", [3, 4]), ("local_only", [4]), ("regional_only", [3])):
        model, _ = get_field(500, "logistic")
        for j in fixed:
            model.bounds[j] = (0., 0.)
        p, result = model.fit(ly)
        rows.append(dict(model=label, **result, **dict(zip(field.fields, p)),
                         **model.diagnostics(ly, p)))
        print(label, result["bic"], p[1], flush=True)
    write_rows(folder / "ablations.csv", rows)
    audit = dict(max_abs_score_error=float(error),
                 max_abs_fitted_score=float(np.max(abs(field.nll(params, ly)[1]))),
                 population_log_center=float(np.mean(np.log(field.x))),
                 alpha=float(np.exp(params[0] - params[1] * np.mean(np.log(field.x)))))
    print(audit)
    (folder / "gradient.json").write_text(json.dumps(audit, indent=2) + "\n")


if __name__ == "__main__":
    main()
