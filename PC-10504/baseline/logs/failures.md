# Baseline replay failure records

- 2027-01-01T14:05:31Z, command ./baseline/reproduce_baseline.py under /usr/bin/python (Python without NumPy), failed with ModuleNotFoundError: No module named numpy. Replayed with the project Python 3.10.15 environment.
- 2027-01-01T14:05:55Z, the project Python 3.10.15 environment reached same_line but failed on a full 29x29 covariance passed to a 2x2/3x3 solve (ValueError dimension mismatch). Fixed by extracting the selected covariance submatrix; no data values changed.
