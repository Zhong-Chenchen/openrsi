#!/bin/sh
# Download pinned AFINO catalog and NOAA GOES-15 XRS historical operations,
# 2 s (nominal) samples. Run from any directory; no credentials needed.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$here/data"
catalog='https://raw.githubusercontent.com/aringlis/AFINO/3cb495c80ea7e8ef27275ae46634c1db7aad1dbe/_data/afino_master_record.csv'
if [ ! -f "$here/data/afino-master.csv" ]; then
    printf '%s\n' "$catalog"
    curl --fail --location --silent --show-error --connect-timeout 10 --max-time 60 --output "$here/data/afino-master.csv.part" "$catalog"
    mv "$here/data/afino-master.csv.part" "$here/data/afino-master.csv"
fi
base='https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/full/2011/02/goes15/csv'
for date in 20110209 20110213 20110214 20110215 20110216 20110218 20110224 20110228; do
    filename="g15_xrs_2s_${date}_${date}.csv"
    target="$here/data/g15_xrs_2s_${date}.csv"
    if [ ! -f "$target" ]; then
        printf '%s\n' "$base/$filename"
        curl --fail --location --silent --show-error --connect-timeout 10 --max-time 60 --output "$target.part" "$base/$filename"
        mv "$target.part" "$target"
    fi
done
(cd "$here" && sha256sum --check SHA256SUMS)
