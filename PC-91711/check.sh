#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
printf '%s\n' '$ python --version'
"$PYTHON" --version
printf '%s\n' '$ python -c "import numpy; print(numpy.__version__)"'
"$PYTHON" -c 'import numpy; print(numpy.__version__)'
printf '%s\n' '$ python -B submission/baseline.py'
"$PYTHON" -B submission/baseline.py
printf '%s\n' '$ python -B submission/certificate.py'
"$PYTHON" -B submission/certificate.py
printf '%s\n' '$ python -B submission/independent_check.py'
"$PYTHON" -B submission/independent_check.py
printf '%s\n' '$ python -B submission/verify.py'
"$PYTHON" -B submission/verify.py
