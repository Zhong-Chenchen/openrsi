# Galactocentric coordinate audit

Audit run: 2027-01-01 UTC. python3 and swift Python environment both reported that astropy and gala are unavailable, so this check does not claim an in-environment Astropy execution. The independent implementation follows the public Astropy Galactocentric geometry documented at https://docs.astropy.org/en/stable/coordinates/galactocentric.html and the pinned galstreams source code.

The galstreams source was opened locally at galstreams/config.py and galstreams/core.py. config.py contains an older explicit frame (galcen_distance=8.1 kpc, z_sun=27 pc), but Track6D.get_pole_tracks() first calls galactocentric_frame_defaults.set('latest') and then transforms endpoints with ac.Galactocentric(). The audit therefore treats the latest Astropy values used by this code as R=8.122 kpc, z_sun=0.0208 kpc, roll=0, with the Galactocentric x axis pointing from the projected Sun toward the Galactic centre.

The old endpoint transform was

    x = -R + d gx,  y = d gy,  z = z_sun + d gz.

The rotated Galactocentric geometry is

    theta = asin(z_sun/R)
    x = cos(theta) d gx + sin(theta) d gz - R cos(theta)
    y = d gy
    z = -sin(theta) d gx + cos(theta) d gz + R sin(theta).

For each endpoint pair, both transforms were cross-multiplied and compared as unoriented axes. The complete machine-readable output is astropy_coordinate_audit.json.

- Baseline 64 axes: median difference 0.106509 degrees; maximum 16.343824 degrees (Corvus); only Corvus and 20.0-1 exceed 1 degree. Fixed target count stays 20 and exact scan maximum stays 25.
- Current 141 axes: median difference 0.092710 degrees; maximum 0.637530 degrees (NGC1261a); no axis exceeds 1 degree. Fixed target count stays 32; exact scan maximum changes from 46 under the simplified geometry to 47 under the rotated geometry.
- R=8.1 kpc, z=27 pc gives baseline 20/25 and current 32/47. R=8.5 kpc, z=0 gives baseline 21/25 and current 33/47. These are sensitivity checks, not claims about the current Astropy defaults.
- Sagittarius is held at the Law (2010) pole (273.8,-14.5) from Riley and Strigari Section 3.1. It is not reconstructed as a two-point great circle because the source explicitly says its multiple wraps are not represented by two anchors.

The audit also reads the original ECSV track files in the local pinned galstreams checkout. For all 141 selected names, it compares the summary heliocentric pole to the cross-product pole from the adjacent track points around the track midpoint. The median difference is 0.133120 degrees, the maximum is 42.749213 degrees, and 14 tracks exceed 5 degrees. Large differences occur in several newly added or visibly curved tracks (for example New-9, C-9, New-24, New-21, AAU-AliqaUma and Cetus-Palca). This is a check that endpoint-derived axes are an approximation to the original pole-track construction; it does not justify treating the endpoint approximation as exact Astropy output.

The scripts record the exact commands and can run without Astropy. Supplying --galstreams-root enables the local track comparison; omitting it still performs the complete baseline/current coordinate audit from the standalone CSV files.

## Fixed-pole cross-check

The baseline and the census both use the published Sagittarius pole at all three solar positions. A sensitivity test recomputes this stream from its endpoints only for the census. It moves by 2.0094 degrees in the simplified transform and 2.0105 degrees with solar-height rotation. Both methods give 32 target hits. The respective search maxima are 46 and 47 under both pole choices. These transformations use the fixed ICRS-to-Galactic matrix printed in the code and the stated solar offsets. They approximate the documented frame and have not been compared to a live Astropy installation.
