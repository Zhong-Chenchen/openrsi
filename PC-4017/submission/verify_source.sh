#!/bin/sh
set -eu
# Pass a previously downloaded archive to run offline, or fetch the pinned arXiv version.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
if [ "$#" -eq 0 ]; then
    curl -fL --retry 3 'https://arxiv.org/e-print/1811.10626v1' -o "$tmp/source.tar"
    archive=$tmp/source.tar
elif [ "$#" -eq 1 ]; then
    archive=$1
else
    echo 'usage: sh submission/verify_source.sh [source_archive]' >&2
    exit 2
fi
tar -xOf "$archive" f5.eps > "$tmp/f5.eps"
printf '%s  %s\n' a74a75ae122dd6b436c13d707aa4c74d4f5be49b4df5f7e2d320eab836468ea9 "$tmp/f5.eps" | sha256sum -c -
cmp "$tmp/f5.eps" "$(dirname "$0")/f5.eps"
echo 'Author source figure matches the included f5.eps byte for byte.'
