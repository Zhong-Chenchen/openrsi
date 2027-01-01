#!/bin/sh
set -eu
python3 -I -B verification/retry/retry.py
python3 -I -B verification/retry/check.py
python3 -B verification/retry/effect.py
python3 -B verification/retry/effect_check.py
