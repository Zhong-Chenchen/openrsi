"""Build the small offline table used to compare city sets in #16125."""
import csv
from pathlib import Path

import openpyxl

from fetch import digest
from sources import CACHE, RESULTS, ibge


def build():
    needed = {"byarea.xlsx", "a2019.json", "n2010.json", "est.json", "n2022.json"}
    with Path("inputs.tsv").open(newline="") as source:
        ledger = {row["filename"]: row["sha256"] for row in csv.DictReader(source, delimiter="\t")}
    for name in needed:
        assert digest(CACHE / name) == ledger[name], name

    areas, _ = ibge("a2019", 12749, 2019)
    n10, _ = ibge("n2010", 93, 2010)
    n13, _ = ibge("est", 9324, 2013)
    n19, _ = ibge("est", 9324, 2019)
    n22, _ = ibge("n2022", 93, 2022)
    selected = sorted(code for code, count in n22.items() if count > 100000)
    assert len(selected) == 319
    book = openpyxl.load_workbook(CACHE / "byarea.xlsx", read_only=True, data_only=True)
    sheet = book["MUNICIPIOS_2021"]
    detailed = {}
    for code, _, _, _, total in sheet.iter_rows(min_row=4, max_col=5, values_only=True):
        if code in n22:
            assert code not in detailed
            detailed[code] = total
    book.close()
    with (RESULTS / "level_inputs.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["ibge_code", "n2010", "n2013", "n2019", "n2022",
                         "area_api_2019", "area_workbook_2019"])
        for code in selected:
            assert abs(detailed[code] - areas[code]) <= 0.005000001
            counts = [n10[code], n13[code], n19[code], n22[code]]
            assert all(value > 0 and value.is_integer() for value in counts)
            writer.writerow([code, *map(int, counts), areas[code], detailed[code]])
    print("Exported", len(selected), "municipalities with N2022 > 100000")


if __name__ == "__main__":
    build()
