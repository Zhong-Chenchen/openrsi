"""Save all derived simulation fields without copying third-party time series."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for original, target in (("results", "baseline-summary"), ("step0025", "timestep-summary")):
    data = json.loads((ROOT/"results"/(original+".json")).read_text())
    del data["series"]
    (ROOT/"results"/(target+".json")).write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    print("PASS complete derived summary",target)
