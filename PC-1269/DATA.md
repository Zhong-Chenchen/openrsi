# Data provenance and source-only reproduction

This work uses two IERS Earth Orientation Centre files, originally downloaded on **2026-12-31 UTC**. The reference copies are identified by both byte count and SHA-256, not merely by URL. The official URLs are live products. In particular, [IERS C01 metadata](https://datacenter.iers.org/versionMetadata.php?filename=latestVersionMeta/38_EOP_C01.1900-NOW_V2013_0138.txt) says the series is regularly recomputed. The [C04 readme](https://hpiers.obspm.fr/iers/eop/eopc04/readme) describes the daily ITRF 2020-compatible product and its revisions.

| Required local name | Official read-only source | Reference coverage | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| `data/c01.dat` | https://hpiers.obspm.fr/eoppc/eop/eopc01/eopc01.1900-now.dat | 1900.00–2026.90, 2,539 samples at 0.05 Besselian years | 332742 | `3c61059f55927a6c20034d0e22956abbd92c798627836d150fda01ae2de2f94e` |
| `data/c04.txt` | https://hpiers.obspm.fr/iers/eop/eopc04/eopc04.1962-now | 1962-01-01–2026-12-01, daily UTC | 5193438 | `5565b484f859a7d1269e354f85c7f5625c946321e5965fdad05e62db253baf60` |

The source-only distribution does **not** include either raw file. The local research workspace retains both originals. From an empty working directory, unpack a reviewed source-only archive supplied by the coordinator, then run:

```sh
mkdir pc1269-reproduce
cd pc1269-reproduce
tar -xf ../pc1269-source-only.tar
python3 download_data.py
python3 download_data.py --verify-only
```

The archive name is a placeholder for the coordinator's eventual artifact; it must unpack the project files directly into the current directory. No issue draft or `trace/` directory is needed by the downloader or numerical verifiers. On 2026-12-31 UTC, a clean temporary directory was successfully populated from both named official URLs and both frozen hashes matched.

`download_data.py` only reads the two hard-coded official URLs. If a required file already exists, it verifies the **entire** existing file and leaves it unchanged; a mismatch is an error and does not trigger replacement. For a missing file, it downloads to a temporary file and installs it only if its SHA-256 matches the reference. If the official file has appended new bytes, the script may save exactly the reference-length prefix, **only** when that prefix matches the full reference SHA-256. A shortened file or any revised historical byte fails closed and is not installed. If the official products are revised, exact reproduction requires separately obtaining the identified historical snapshots from an authorized archive; the live source, hashes and downloader cannot recreate bytes that have been changed or removed. Six offline fixture tests exercise exact, appended, revised, shortened, already-existing, and missing-file cases: `python3 verify_download.py`.

C01 columns 1–5 are Besselian year, x, formal error in x, y and formal error in y, in arcseconds. C04 supplies MJD and x and y at columns 5–7. The analysis converts positions to milliarcseconds. C01's older formal errors are much larger, and neither file supplies the complete relevant temporal/cross-coordinate error covariance. C01 and C04 share underlying observations and are not independent realizations of the Earth system.

**Publication packaging:** the parent research commit `97ace69` contains the raw IERS files in its Git history. Removing them from the current tree does not remove them from that history. Publish a fresh source-only snapshot with no inherited Git objects, rather than pushing or sharing this repository's full history. Do not add the two local raw files to the artifact.
