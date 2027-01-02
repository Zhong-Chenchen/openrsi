# Input data

The 15 public source files are not included. `submission/manifest.json` records their pinned URLs, lengths, and SHA-256 digests. From the repository root run `python submission/fetch.py --data data`. To reuse an existing verified tree without network access, pass `--cache /path/to/cmb`. The eight maps and two masks are HEALPix FITS files. `SQO_real.npy` is a binary NumPy array, while the three `SQO_sims_*.npy` files are text arrays. The kinematic template is in millikelvin and is converted to microkelvin in the analysis.
