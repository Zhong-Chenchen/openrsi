"""Read the fixed Akaho et al. v2 vector figures, without executing PDF code."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import urllib.request
import zlib

DIGEST = "a432b6d493127ee11b9e14cd3838781d77cec5ae0576db290e7dee59a9e07e12"
URL = "https://arxiv.org/pdf/2304.11150v2"
PANELS = {
    802: ("1.98", "normal", "1200_SK_norm", 7., 1.),
    804: ("1.98", "inverted", "1200_SK_inv", 2., .2),
    806: ("1.41", "normal", "0850_SK_norm", 4., 1.),
    808: ("1.41", "inverted", "0850_SK_inv", 1.5, .2),
}
COLORS = ["0.300049", "0.5", "0.699219", "0.800781"]
ROOT = Path(__file__).resolve().parents[1]


def stream(pdf, number, name):
    header = re.search(fr"\b{number} 0 obj\s*(.{{0,950}}?)stream\r?\n".encode(), pdf, re.S)
    assert f"/PTEX.FileName (./{name}.pdf)".encode() in header[1]
    end = pdf.index(b"endstream", header.end())
    return zlib.decompress(pdf[header.end():end]).decode("latin-1")


def total_rates(pdf):
    # Fig. 9 top. The lowest *tick* is 20, the bottom frame is not zero.
    b = stream(pdf, 727, "event_SK")
    ticks = re.findall(r"(?m)^441 ([\d.]+) m\n472.5 [\d.]+ l", b)
    assert len(ticks) == 10
    scale = 180/(float(ticks[-1])-float(ticks[0]))

    def rate(y):
        return 20 + (float(y)-float(ticks[0]))*scale

    assert max(abs(rate(y)-20*(i+1)) for i,y in enumerate(ticks)) < .05
    lines = re.findall(r"(?m)^3230 ([\d.]+) m\n1835\.5 ([\d.]+) l\n999 ([\d.]+) l\n"
                       r"(?:720 ([\d.]+) l\n)?S$", b)
    assert len(lines) == 4
    return {num: [rate(y) for y in line if y] for num, line in zip(PANELS, lines)}


def spectra(pdf):
    totals = total_rates(pdf)
    for number, (mass, order, name, height, step) in PANELS.items():
        b = stream(pdf, number, "event_perbin_"+name)
        pattern = (r"(?m)^([\d.]+) ([\d.]+) m\n\1 ([\d.]+) l\n([\d.]+) \3 l\n"
                   r"\4 \2 l\n\1 \2 l\nh\nS$")
        frame, repeated = re.findall(pattern, b)
        assert frame == repeated  # the outline is stroked again after the data
        x0, yt, y0, x1 = map(float, frame)
        scale = height/(yt-y0)
        ticks = re.findall(r"(?m)^(?:309|441) ([\d.]+) m\n(?:340.5|472.5) [\d.]+ l", b)
        assert len(ticks) == int(height/step+.001)+1
        assert all(abs((float(y)-y0)*scale/step-i) < .003 for i,y in enumerate(ticks))
        groups = re.findall(r"(?ms)^([\d.]+) \1 \1 rg\n(.*?)(?=^[\d.]+ [\d.]+ [\d.]+ rg\n)", b)
        assert len(groups) == len(totals[number]) == (4 if mass == "1.98" else 3)
        for j, (gray, group) in enumerate(groups):
            assert gray == COLORS[j]
            raw = re.findall(r"(?m)^([\d.]+) ([\d.]+) 31\.5 31\.5 re\nf$", group)
            if number == 802:
                assert len(raw) == 71 and raw[-1][0] == "3073.75"
                raw = raw[:-1]  # legend sample after the points
            assert len(raw) == 70
            rates = []
            for i, (x, y) in enumerate(raw):
                assert abs(70*(float(x)+15.75-x0)/(x1-x0) - (i+.5)) < .01
                value = (float(y)+15.75-y0)*scale
                assert -.001 < value < height
                rates.append(max(0., value))
            yield number, mass, order, (10, 5, 2, 1)[j], scale, totals[number][j], rates


def extract(pdf):
    assert hashlib.sha256(pdf).hexdigest() == DIGEST
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["pdf_object", "mass_solar", "ordering", "mdot_milli_solar_per_s",
                     "per_plot_unit", "total_per_s", "bin_low_MeV", "bin_per_s"])
    count = 0
    for number, mass, order, mdot, unit, total, rates in spectra(pdf):
        print(number, mass, order, mdot, "sum", round(sum(rates), 6), "Fig9", round(total, 6),
              "relative shortfall", round(1-sum(rates)/total, 6))
        for i, rate in enumerate(rates):
            writer.writerow([number, mass, order, mdot, f"{unit:.12f}", f"{total:.9f}", i, f"{rate:.9f}"])
            count += 1
    assert count == 980
    return output.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, help="Use a local copy of arXiv:2304.11150v2")
    parser.add_argument("--write", action="store_true", help="Regenerate the table")
    parser.add_argument("--save-pdf", type=Path,
                        help="Save the verified source PDF for the independent figure check")
    options = parser.parse_args()
    assert __debug__
    if options.pdf:
        data = options.pdf.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read(3_000_000)
    table = extract(data)
    if options.save_pdf:
        options.save_pdf.write_bytes(data)
    target = ROOT/"data/akaho_rates.csv"
    if options.write:
        target.write_bytes(table)
    assert table == target.read_bytes()
    print("PASS 980 spectral points and 14 figure totals", hashlib.sha256(table).hexdigest())
