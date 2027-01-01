# CODATA 2022 H/D baseline replay

The script baseline/reproduce_baseline.py is a transparent transcription check of Mohr et al., Rev. Mod. Phys. 97, 025002 (2025), Tables XI-XIII and XVII and Sec. XV.A. The numerical inputs are embedded transcriptions. The program records the reference text digest and checks the text when supplied locally. It emits JSON plus a summary in results/. Run from this directory's parent:

    python3 baseline/reproduce_baseline.py

The script records Python/platform and input SHA256 values. It builds the 29-transition A covariance and 25 additive-correction B correlation matrix from the report's printed values, checks eigenvalues, evaluates same-transition contrasts, and verifies the report's six normalized residuals and 1.7 expansion. The B matrix is deliberately reported as slightly indefinite because four-decimal rounding of Table XIII is insufficient for a robust positive-definite matrix. The script does not reconstruct CODATA's full 79-adjusted-constant nonlinear fit; the report's rounded tables omit the needed unrounded constants and covariance.

Source provenance: the report was copied from the local round-11 archive at research/submission-refresh/round11/sources/codata2022.pdf; the public source is https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf. failures.md retains failed command attempts. No network or private cache is needed for the replay once this directory is present.
