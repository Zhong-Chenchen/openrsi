# Opened source ledger

Opened 2026-12-30 UTC, recorded by 06:32:47 UTC. The web-tool trajectory
contains the individual tool responses. `cache/official_rows.psv` transcribes
only the two requested place rows and prefixes each with year, table and
source line. All other raw-source files remain in the ignored cache.

- 2019 B28002, https://www2.census.gov/programs-surveys/acs/summary_file/2019/prototype/1YRData/acsdt1y2019-b28002.dat
- 2021 B28002, https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/1YRData/acsdt1y2021-b28002.dat
- 2022 B28002, https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/1YRData/acsdt1y2022-b28002.dat
- 2023 B28002, https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b28002.dat
- 2024 B28002, https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b28002.dat
- 2024 B28001, https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b28001.dat
- 2022 B08301, https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/1YRData/acsdt1y2022-b08301.dat
- 2023 B08301, https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b08301.dat
- 2024 B08301, https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b08301.dat

The 2024 Census Reporter API requests and version-specific 404 failures are
logged in `cache/mirror_requests.jsonl`. The 2024 ACS 1-year mirror is
https://api.censusreporter.org/1.0/data/show/acs2024_1yr?table_ids=B28001%2CB28002%2CB08301&geo_ids=16000US3651000%2C16000US1714000

The metadata, product, weighting, interpretation and geography sources
actually opened are linked at the relevant passages in `README.md`.

## 2026-12-30 follow-up, through 07:03 UTC

The Census 2019, 2021, 2022 and 2023 B28002 files and 2022/2023 B08301
files above were reopened and their 12 city rows manually transcribed again
into the minimal four-field inputs. These selected values match the prior
full-row transcription. This remains a same-researcher, same-source check.

The following files could not be opened by the web tool. This indicates an
access failure, not a finding that the data do not exist.

- https://www2.census.gov/programs-surveys/acs/summary_file/2019/prototype/1YRData/acsdt1y2019-b08301.dat
- https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/1YRData/acsdt1y2021-b08301.dat
- https://www2.census.gov/programs-surveys/acs/summary_file/2019/prototype/1YRData/acsdt1y2019-b28001.dat
- https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/1YRData/acsdt1y2021-b28001.dat
- https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/1YRData/acsdt1y2022-b28001.dat
- https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b28001.dat

The official [2018 directory](https://www2.census.gov/programs-surveys/acs/summary_file/2018/prototype/1YRData/)
lists B08301, B28001 and B28002, but the web tool failed to open each data
file. Additional 2013, 2014, 2017 and 2018 metadata attempts failed similarly.

SparkyData's [version 1.12](https://www.sparkydata.dev/articles/who-still-goes-to-the-office)
was opened. It states 2019 NYC B08301 numerator/denominator estimates and
MOEs, and reports the 2021 share rounded to 24.1%. NYC Planning's [2022 ACS
highlights](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/census/acs/dcp-nyc-highlights-from-the-2022-acs.pdf)
independently reports the two years' shares at rounded whole-percent
precision. The SparkyData companion reproduction CSV was not accessible
through the web tool, and the command-line DNS lookup timed out. The NYC
Planning data-directory command-line GET returned 403 after sandbox DNS
failure. No credentials were used.
