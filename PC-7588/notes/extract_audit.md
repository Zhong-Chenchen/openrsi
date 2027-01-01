# Table D1 extraction audit

Date: 2027-01-01. Source: arXiv:2509.09665v3, Table D1. The PDF and the
generated CSV are third-party-derived local inputs and are not included in
the distributable repository. The extractor contains no table rows.

## Reproduce from the published PDF

Requirements: Python 3.10 or later, `pdftotext` from Poppler, `curl`, and
`sha256sum`. From the repository root:

```sh
mkdir -p inputs
sh scripts/fetch_table_d1_pdf.sh inputs/2509.09665v3.pdf
python3 scripts/extract_table_d1.py inputs/2509.09665v3.pdf \
  --output inputs/table_d1_velocity.csv
```

The fetcher downloads the fixed version and checks SHA-256 before replacing
the destination. The extractor independently checks the same hash, invokes
`pdftotext -layout -enc UTF-8`, locates the table and its column boundaries,
and rejects unexpected layouts, duplicate host names, and counts other than
35. Without `--output`, it writes the CSV to standard output. The error
columns are non-negative magnitudes, ordered low then high. Different Poppler
versions may render a different layout; an unrecognized layout is an error
and needs inspection rather than an inferred value.

Expected PDF SHA-256:

```text
926182e298a03c158d16b8ec34bb3540c2e262b4ec7053fa5ef8da6f61a70c22
```

The generated PDF and CSV must remain untracked and must not be included in
the clean package. The CSV previously present under `inputs/` was used solely
as a local comparison, not as an input to the extractor or a bundled file.

## Validation and failures

- Python 3.10.12 and Poppler `pdftotext` 22.02.0; script compilation and
  shell syntax checks passed.
- `curl -sSI -L --max-time 15 https://arxiv.org/pdf/2509.09665v3` initially
  failed with exit 6 (`Could not resolve host`) in the restricted network
  environment. Running the actual fetch script with network access then
  downloaded the versioned PDF and verified the expected hash above.
- Extracting that downloaded PDF and piping to `cmp - inputs/table_d1_velocity.csv`
  succeeded with exit 0. Independent SHA-256 of both CSV byte streams was
  `e18749ffbe1e3bb5fe2213f3509fae1db2f6d778a8cdb979b030f6a9650533bf`.
  All 35 host identifiers were unique and all numerical fields were integers.
- The physical line order for N2525 is upper error `+81` followed by
  `25−79`, producing value 25, low 79, high 81. N5917 similarly yields value
  1, low 100, high 95. Unicode minus and whitespace were exercised explicitly.
- As negative tests, `/dev/null` as PDF failed the SHA-256 check with exit 1
  and did not create the requested CSV. A mocked download returning invalid
  bytes was rejected, the existing destination remained intact, and the
  temporary download was removed. Synthetic missing-row, duplicate-host,
  missing-caption, and malformed-error inputs were all rejected.
- The downloaded verification PDF was removed after testing. The first local
  comparison temporarily wrote `/tmp/work.csv` outside
  this directory; it was removed after comparison. Subsequent end-to-end
  comparison used a pipe and left no additional CSV artifact.
