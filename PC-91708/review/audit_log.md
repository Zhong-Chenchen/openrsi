# Audit log

2027-01-01 UTC. Read the local PC-91708 problem snapshot and `submission/paths.cpp`. Inspected the previously saved W=18 run output in `scratch/corner_18_1000_68_625_630_635_640.txt` and `scratch/stick_18_1000_85_493_495_500.txt`.

Wrote `check_paths.py` independently using coordinate pairs, sets of actual path vertices, explicit chord assignment, and enumeration of the corner local arrow states. The path bookkeeping checks cover lengths 3 through 12, and the probability test uses exact Python rational arithmetic through length 9 at epsilon 5/8. The complete output is `check_paths.out`.

Command executed from the workspace root:

```sh
python3 PC-91708/review/check_paths.py | tee PC-91708/review/check_paths.out
```

The code and output check local geometry and probabilities. They do not independently certify the large W=18 matrices. The matrix code was reviewed analytically, including the rounding-based spectral certificate.
