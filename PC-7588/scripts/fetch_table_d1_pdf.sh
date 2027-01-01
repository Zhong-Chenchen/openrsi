#!/bin/sh
# Download only the fixed arXiv version, and publish it only after verification.
set -eu

if [ "$#" -ne 1 ]; then
    printf 'Usage: %s OUTPUT_PDF\n' "$0" >&2
    exit 2
fi

destination=$1
expected=926182e298a03c158d16b8ec34bb3540c2e262b4ec7053fa5ef8da6f61a70c22
temporary=$(mktemp "${destination}.download.XXXXXX")
# Retain failed downloads for diagnosis; do not overwrite an existing destination.
if [ -e "$destination" ]; then
    printf 'Destination exists; choose a new path: %s\n' "$destination" >&2
    printf 'Unused temporary file retained at %s\n' "$temporary" >&2
    exit 1
fi

curl --fail --location --retry 2 --connect-timeout 15 --max-time 180 \
    --proto '=https' --proto-redir '=https' \
    --output "$temporary" 'https://arxiv.org/pdf/2509.09665v3'
actual=$(sha256sum < "$temporary")
actual=${actual%% *}
if [ "$actual" != "$expected" ]; then
    printf 'PDF SHA-256 mismatch: expected %s, got %s\n' "$expected" "$actual" >&2
    printf 'Downloaded bytes retained at %s\n' "$temporary" >&2
    exit 1
fi

mv -- "$temporary" "$destination"
printf 'Verified PDF SHA-256 %s\n' "$actual"
