# Preserved failed intermediate runs

## 2027-01-01 22:43 +08:00: x-only panel classifier (discarded)

Command: `python3 fig_extract/extract_fig3.py fig_extract/fig3.svg --outcsv fig_extract/fig3_lines.csv --outbands fig_extract/fig3_bands.csv --summary fig_extract/fig3_slopes.csv` before the y-range guard was added. Because panel c/d paths share the same x range, the parser mixed temporal/phase paths into Fig.3. It reported velocity paper-window slopes roughly -5.88 to -10.23 and stress slopes including +9.90 and +27.97. These rows were overwritten by the corrected run and are not used. The correction requires raw y in [169,266.5] for top panels and records this failure in `notes_vector_crosscheck.md` and `log.md`.

## 2027-01-01 22:51 +08:00: QDF parser regex (discarded)

The first patch-expanded parser turned `\d` into literal `d` in the regex (`num=r'-?(?:d+.d+|d+|.d+)'`), so it found no segments and failed writing `out[0]` with `IndexError: list index out of range`. The script was fixed to use `[0-9]` character classes; the corrected parser found 42 long segments and retained 14 mean traces after filtering filled polygons.

## 2027-01-01 22:48 +08:00: supplemental panel loop (discarded)

The first `extract_supplement.py` loop assigned every path to both panels and therefore duplicated lines; S1 output had 3530 rows and S2 summary omitted black curves because summary labels differed. The corrected script assigns panel by path x coordinate and reports S1 1765 rows and S2 750 rows with all three series.
