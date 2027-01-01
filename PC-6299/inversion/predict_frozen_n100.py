#!/usr/bin/env python3
"""Score frozen bridge predictions on the independent N=100 Gamma tests."""
import argparse
import json
from pathlib import Path
import blind_predict

blind_predict.STATES = [
    (20, 10, 'blind_g20_n100_s62992101'),
    (60, 36, 'blind_g60_n100_s62996101'),
]

parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
args.out.parent.mkdir(parents=True, exist_ok=True)
report = blind_predict.predict(args.out.parent)
args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
print(json.dumps(report, indent=2, allow_nan=False))
