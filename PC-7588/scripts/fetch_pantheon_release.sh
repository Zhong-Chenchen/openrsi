#!/bin/sh
# Download the exact public PantheonPlusSH0ES release used by the replay.
# Usage: fetch_pantheon_release.sh OUTPUT_DIR
set -eu
if [ "$#" -gt 0 ]; then OUT=$1; else OUT=sources; fi
mkdir -p "$OUT"
BASE='https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8'
fetch() {
  url=$1; file=$2; hash=$3
  if [ -e "$OUT/$file" ]; then
    printf '%s  %s\n' "$hash" "$OUT/$file" | sha256sum -c -
    return
  fi
  tmp=$(mktemp "$OUT/$file.download.XXXXXX")
  printf 'Download in progress; incomplete files are retained at %s\n' "$tmp"
  if command -v curl >/dev/null 2>&1; then
    curl --fail --location --retry 3 --connect-timeout 20 "$url" -o "$tmp"
  elif command -v wget >/dev/null 2>&1; then
    wget -O "$tmp" "$url"
  else
    echo 'curl or wget is required' >&2; exit 2
  fi
  printf '%s  %s\n' "$hash" "$tmp" | sha256sum -c -
  mv "$tmp" "$OUT/$file"
}
fetch "$BASE/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat" Pantheon+SH0ES.dat 1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8
fetch "$BASE/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES_STAT%2BSYS.cov" Pantheon+SH0ES_STAT+SYS.cov abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc
fetch "$BASE/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES_STATONLY.cov" Pantheon+SH0ES_STATONLY.cov 9f177129a332735d3637affd20054080d5260815f3ca0809120c05b2c902297f
fetch "$BASE/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/README" README e2b0d262757f01c1794a938c78d32600a21e289b2a0320e5c660c4c6fc9aa87e
