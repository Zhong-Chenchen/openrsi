# SiO2 summary audit replay

Read `../README.md` for scope and limitations. `audit_source.py` reads the local seven SiO2 summaries, the corrected aggregate CSV and the Cheon paper PDF, then writes `report.txt`. The replay currently matches `source_report.txt` byte for byte.

The batch and volume-window comparisons are post-hoc descriptive bounds with explicit missing-data treatment. They do not identify hidden GNoME trajectories or prove equal compute cost.
